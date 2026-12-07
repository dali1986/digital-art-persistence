const { expect } = require("chai");
const { ethers, network } = require("hardhat");

const DAY = 24 * 60 * 60;
const h = (s) => ethers.sha256(ethers.toUtf8Bytes(s));
const later = async (days) => { await network.provider.send("evm_increaseTime", [days * DAY]); await network.provider.send("evm_mine"); };
const now = async () => (await ethers.provider.getBlock("latest")).timestamp;

async function reverts(promise, name) {
  try { await promise; } catch (e) {
    if (name && !String(e.message).includes(name)) throw new Error(`expected ${name}, got: ${e.message}`);
    return;
  }
  throw new Error(`expected revert ${name || ""}`);
}

describe("PersistentArtwork", () => {
  let c, minter, owner, artist, custodian, successor, trustees, verifier, stranger, buyer;
  const GENESIS = h("genesis manifest");
  const LICENCE = h("conservation licence");

  async function mint(licence = LICENCE) {
    await c.mint(owner.address, GENESIS, artist.address, custodian.address, successor.address, trustees.address,
      licence, "ar://licence", "ar://metadata");
    return await c.totalMinted();
  }
  async function threeRoutes(id) {
    await c.connect(custodian).recordRoute(id, 0, "ar://tx");
    await c.connect(custodian).recordRoute(id, 1, "https://archive.example/work");
    await c.connect(custodian).recordRoute(id, 2, "vault A; vault B");
  }

  beforeEach(async () => {
    [minter, owner, artist, custodian, successor, trustees, verifier, stranger, buyer] = await ethers.getSigners();
    c = await (await ethers.getContractFactory("PersistentArtwork")).deploy("Persistent Artwork", "PAT");
  });

  it("anchors the genesis digest at mint and exposes the record", async () => {
    const id = await mint();
    expect(await c.genesisDigest(id)).to.equal(GENESIS);
    expect(await c.artistOf(id)).to.equal(artist.address);
    expect(await c.custodianOf(id)).to.equal(custodian.address);
    expect(await c.successorOf(id)).to.equal(successor.address);
    expect(await c.trusteesOf(id)).to.equal(trustees.address);
    expect(await c.digestAlgorithm()).to.equal("sha2-256");
    expect(await c.isSalvaged(id)).to.equal(false);
    const [v, d] = await c.currentVersion(id);
    expect(v).to.equal(0n); expect(d).to.equal(GENESIS);
    expect(await c.tokenURI(id)).to.equal("ar://metadata");
  });

  it("declares its interfaces through ERC-165", async () => {
    expect(await c.supportsInterface("0x80ac58cd")).to.equal(true);  // ERC-721
    expect(await c.supportsInterface("0x49064906")).to.equal(true);  // ERC-4906
    expect(await c.supportsInterface("0xffffffff")).to.equal(false);
    const abi = require("../artifacts/contracts/IPersistentArtwork.sol/IPersistentArtwork.json").abi;
    const iface = new ethers.Interface(abi);
    let id = 0n;
    iface.forEachFunction((f) => { if (f.name !== "supportsInterface") id ^= BigInt(f.selector); });
    const hex = "0x" + id.toString(16).padStart(8, "0");
    console.log("      IPersistentArtwork interface id:", hex);
    expect(await c.supportsInterface(hex)).to.equal(true);
  });

  it("rejects a mint with a zero digest or overlapping roles", async () => {
    await reverts(c.mint(owner.address, ethers.ZeroHash, artist.address, custodian.address, successor.address, trustees.address, LICENCE, "", ""), "ZeroValue");
    await reverts(c.mint(owner.address, GENESIS, artist.address, custodian.address, successor.address, custodian.address, LICENCE, "", ""), "RolesMustDiffer");
    await reverts(c.connect(stranger).mint(owner.address, GENESIS, artist.address, custodian.address, successor.address, trustees.address, LICENCE, "", ""), "NotAllowed");
  });

  it("leaves the record untouched when the token is sold", async () => {
    const id = await mint();
    await c.connect(owner).transferFrom(owner.address, buyer.address, id);
    expect(await c.ownerOf(id)).to.equal(buyer.address);
    expect(await c.custodianOf(id)).to.equal(custodian.address);
    expect(await c.genesisDigest(id)).to.equal(GENESIS);
    await reverts(c.connect(buyer).recordRoute(id, 0, "ar://x"), "NotAllowed");
    await reverts(c.connect(buyer).proposeVersion(id, h("v"), 2, "ar://v"), "NotAllowed");
  });

  it("lets only the custodian record routes", async () => {
    const id = await mint();
    await reverts(c.connect(stranger).recordRoute(id, 0, "ar://x"), "NotAllowed");
    await threeRoutes(id);
    expect((await c.routesOf(id)).length).to.equal(3);
  });

  it("grants grades only when the record supports them", async () => {
    const id = await mint();
    const until = (await now()) + 300 * DAY;
    await reverts(c.connect(custodian).attestGrade(id, 1, until, h("e")), "two routes");
    await c.connect(custodian).recordRoute(id, 0, "ar://tx");
    await c.connect(custodian).recordRoute(id, 1, "https://archive.example/work");
    await c.connect(custodian).attestGrade(id, 1, until, h("e"));
    await reverts(c.connect(custodian).attestGrade(id, 2, until, h("e")), "three route kinds");
    await c.connect(custodian).recordRoute(id, 2, "vault A");
    await c.connect(custodian).attestGrade(id, 2, until, h("e"));
    await reverts(c.connect(custodian).attestGrade(id, 3, until, h("e")), "passing check");
    await c.connect(custodian).recordCheck(id, true, h("report"));
    await c.connect(custodian).attestGrade(id, 3, until, h("e"));
    expect((await c.gradeOf(id))[0]).to.equal(3n);
    await reverts(c.connect(custodian).attestGrade(id, 4, until, h("e")), "NotAllowed");
    await reverts(c.connect(stranger).attestGrade(id, 1, until, h("e")), "NotAllowed");
    await c.connect(trustees).attestGrade(id, 4, until, h("e"));
    expect((await c.gradeOf(id))[0]).to.equal(4n);
  });

  it("refuses a grade valid for more than a year or already expired", async () => {
    const id = await mint();
    await threeRoutes(id);
    await reverts(c.connect(custodian).attestGrade(id, 2, (await now()) + 400 * DAY, h("e")), "BadValidity");
    await reverts(c.connect(custodian).attestGrade(id, 2, (await now()) - 1, h("e")), "BadValidity");
  });

  it("lets a grade lapse to 2 when it expires, with nobody acting", async () => {
    const id = await mint();
    await threeRoutes(id);
    await c.connect(custodian).recordCheck(id, true, h("report"));
    await c.connect(custodian).attestGrade(id, 3, (await now()) + 30 * DAY, h("e"));
    expect((await c.gradeOf(id))[0]).to.equal(3n);
    await later(31);
    expect((await c.gradeOf(id))[0]).to.equal(2n);
  });

  it("refuses grade 3 when the last passing check is over a year old", async () => {
    const id = await mint();
    await threeRoutes(id);
    await c.connect(custodian).recordCheck(id, true, h("report"));
    await later(367);
    await reverts(c.connect(custodian).attestGrade(id, 3, (await now()) + 30 * DAY, h("e")), "passing check");
  });

  it("separates proposing a version from approving it", async () => {
    const id = await mint();
    await reverts(c.connect(stranger).proposeVersion(id, h("v1"), 2, "ar://v1"), "NotAllowed");
    await reverts(c.connect(custodian).proposeVersion(id, h("v1"), 0, "ar://v1"), "NotAllowed");   // tier 1 makes no version
    await c.connect(custodian).proposeVersion(id, h("v1"), 2, "ar://v1");                          // tier 3: alteration
    await reverts(c.connect(custodian).approveVersion(id, 1), "NotAllowed");
    await reverts(c.connect(artist).approveVersion(id, 1), "NotAllowed");                          // artist cannot approve tier 3 alone
    await reverts(c.connect(owner).approveVersion(id, 1), "NotAllowed");                           // nor can the collector
    const tx = await c.connect(trustees).approveVersion(id, 1);
    const rc = await tx.wait();
    expect(rc.logs.map((l) => l.fragment && l.fragment.name)).to.include.members(["VersionApproved", "MetadataUpdate"]);
    const [v, d] = await c.currentVersion(id);
    expect(v).to.equal(1n); expect(d).to.equal(h("v1"));
    expect(await c.genesisDigest(id)).to.equal(GENESIS);                                           // original untouched
    await reverts(c.connect(trustees).approveVersion(id, 1), "AlreadyApproved");
    await reverts(c.connect(trustees).approveVersion(id, 9), "UnknownVersion");
  });

  it("lets the artist approve a tier 2 change", async () => {
    const id = await mint();
    await c.connect(custodian).proposeVersion(id, h("env"), 1, "ar://env");
    await c.connect(artist).approveVersion(id, 1);
    expect((await c.versionOf(id, 1)).approvedBy).to.equal(artist.address);
  });

  it("lets the successor step in only after missed heartbeats", async () => {
    const id = await mint();
    await reverts(c.connect(successor).stepIn(id), "TooEarly");
    await later(100);
    await c.connect(custodian).recordCheck(id, true, h("r"));    // heartbeat resets the clock
    await later(100);
    await reverts(c.connect(successor).stepIn(id), "TooEarly");
    await later(81);
    await reverts(c.connect(stranger).stepIn(id), "NotAllowed");
    await c.connect(successor).stepIn(id);
    expect(await c.custodianOf(id)).to.equal(successor.address);
    expect(await c.successorOf(id)).to.equal(ethers.ZeroAddress);
    await reverts(c.connect(custodian).recordRoute(id, 0, "ar://x"), "NotAllowed");   // old custodian has lost the role
  });

  it("opens the work to anyone after the dormancy period, and caps the grade", async () => {
    const id = await mint();
    await threeRoutes(id);
    await c.connect(custodian).recordCheck(id, true, h("r"));
    await c.connect(custodian).attestGrade(id, 3, (await now()) + 360 * DAY, h("e"));
    expect(await c.mayConserve(id, stranger.address)).to.equal(false);
    expect(await c.mayConserve(id, custodian.address)).to.equal(true);
    await later(1096);
    expect(await c.isDormant(id)).to.equal(true);
    expect(await c.mayConserve(id, stranger.address)).to.equal(true);
    expect((await c.gradeOf(id))[0]).to.equal(2n);
  });

  it("does not count a verifier's check as a heartbeat", async () => {
    const id = await mint();
    await reverts(c.connect(verifier).recordCheck(id, true, h("r")), "NotAllowed");
    await reverts(c.connect(trustees).setVerifier(id, custodian.address, true), "RolesMustDiffer");
    await reverts(c.connect(custodian).setVerifier(id, verifier.address, true), "NotAllowed");
    await c.connect(trustees).setVerifier(id, verifier.address, true);
    const before = await c.lastHeartbeat(id);
    await later(10);
    await c.connect(verifier).recordCheck(id, true, h("r"));
    expect(await c.lastHeartbeat(id)).to.equal(before);
    expect((await c.lastPassedCheck(id)) > before).to.equal(true);
  });

  it("keeps a salvaged work at grade 1 until the artist opts in", async () => {
    const id = await mint(ethers.ZeroHash);
    expect(await c.isSalvaged(id)).to.equal(true);
    await threeRoutes(id);
    const until = (await now()) + 300 * DAY;
    await c.connect(custodian).attestGrade(id, 1, until, h("e"));
    await reverts(c.connect(custodian).attestGrade(id, 2, until, h("e")), "salvaged");
    await later(1096);
    expect(await c.mayConserve(id, stranger.address)).to.equal(false);   // no licence, so no dormancy release
    await reverts(c.connect(stranger).optIn(id, LICENCE, "ar://l"), "NotAllowed");
    await c.connect(artist).optIn(id, LICENCE, "ar://l");
    expect(await c.isSalvaged(id)).to.equal(false);
    await reverts(c.connect(artist).optIn(id, LICENCE, "ar://l"), "NotSalvaged");
    await c.connect(custodian).attestGrade(id, 2, (await now()) + 300 * DAY, h("e"));
  });

  it("lets trustees replace the custodian and name a successor", async () => {
    const id = await mint();
    await reverts(c.connect(custodian).setCustodian(id, stranger.address), "NotAllowed");
    await reverts(c.connect(trustees).setCustodian(id, trustees.address), "RolesMustDiffer");
    await c.connect(trustees).setCustodian(id, stranger.address);
    expect(await c.custodianOf(id)).to.equal(stranger.address);
    await reverts(c.connect(trustees).setSuccessor(id, stranger.address), "RolesMustDiffer");
    await c.connect(trustees).setSuccessor(id, buyer.address);
    expect(await c.successorOf(id)).to.equal(buyer.address);
  });
});
