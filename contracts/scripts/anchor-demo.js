// Mint a token on a local test chain from a conservator `anchor` file, then record its last check.
// Usage: ANCHOR=path/to/anchor.json npx hardhat run scripts/anchor-demo.js
const fs = require("fs");
const { ethers } = require("hardhat");

async function main() {
  const anchor = JSON.parse(fs.readFileSync(process.env.ANCHOR, "utf8"));
  const [minter, owner, artist, custodian, successor, trustees] = await ethers.getSigners();
  const c = await (await ethers.getContractFactory("PersistentArtwork")).deploy("Persistent Artwork", "PAT");
  const licence = ethers.sha256(ethers.toUtf8Bytes("placeholder licence text"));
  await c.mint(owner.address, anchor.onchain.mint.genesisDigest, artist.address, custodian.address,
    successor.address, trustees.address, licence, "ar://licence", "ar://metadata");
  const check = anchor.onchain.recordCheck;
  await c.connect(custodian).recordCheck(1, check.passed, check.reportDigest);
  const onchain = await c.genesisDigest(1);
  console.log("work:", anchor.name);
  console.log("genesis digest on chain matches the package:", onchain === anchor.persistence.genesis.digest);
  console.log("last passed check recorded:", (await c.lastPassedCheck(1)) > 0n);
  console.log("grade in force:", (await c.gradeOf(1))[0].toString(), "(no routes recorded, so no grade can be attested)");
}
main().catch((e) => { console.error(e); process.exit(1); });
