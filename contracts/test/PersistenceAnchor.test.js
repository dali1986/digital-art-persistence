const { expect } = require("chai");
const { ethers } = require("hardhat");
const h = (s) => ethers.sha256(ethers.toUtf8Bytes(s));

describe("PersistenceAnchor", () => {
  let c, custodian, stranger;
  beforeEach(async () => {
    [custodian, stranger] = await ethers.getSigners();
    c = await (await ethers.getContractFactory("PersistenceAnchor")).deploy();
  });

  it("stores and announces the newest head per sender", async () => {
    const rc = await (await c.anchor(h("work"), h("head 1"))).wait();
    expect(rc.logs[0].fragment.name).to.equal("Anchored");
    await c.anchor(h("work"), h("head 2"));
    const [head, at] = await c.latest(h("work"), custodian.address);
    expect(head).to.equal(h("head 2"));
    expect(at > 0n).to.equal(true);
  });

  it("keeps each sender's anchors apart, so a stranger cannot overwrite the custodian's", async () => {
    await c.anchor(h("work"), h("true head"));
    await c.connect(stranger).anchor(h("work"), h("false head"));
    expect((await c.latest(h("work"), custodian.address))[0]).to.equal(h("true head"));
    expect((await c.latest(h("work"), stranger.address))[0]).to.equal(h("false head"));
  });

  it("anchors many works in one transaction", async () => {
    await c.anchorBatch([h("a"), h("b"), h("c")], [h("ha"), h("hb"), h("hc")]);
    expect((await c.latest(h("b"), custodian.address))[0]).to.equal(h("hb"));
  });

  it("refuses zero values and mismatched batches", async () => {
    let failed = 0;
    for (const call of [() => c.anchor(ethers.ZeroHash, h("x")), () => c.anchor(h("x"), ethers.ZeroHash),
                        () => c.anchorBatch([h("a")], [])]) {
      try { await call(); } catch (e) { failed++; }
    }
    expect(failed).to.equal(3);
  });
});
