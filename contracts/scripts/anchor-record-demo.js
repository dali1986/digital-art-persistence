// Anchor a persistence record's head on a local test chain and read it back.
// Usage: RECORD=path/to/work.record.json npx hardhat run scripts/anchor-record-demo.js
const fs = require("fs");
const { ethers } = require("hardhat");
async function main() {
  const rec = JSON.parse(fs.readFileSync(process.env.RECORD, "utf8"));
  const [custodian] = await ethers.getSigners();
  const c = await (await ethers.getContractFactory("PersistenceAnchor")).deploy();
  const rc = await (await c.anchor("0x" + rec.genesis.digest, "0x" + rec.head)).wait();
  const [head] = await c.latest("0x" + rec.genesis.digest, custodian.address);
  console.log("work:", rec.title);
  console.log("anchored head:", head);
  console.log("gas used for one anchor:", rc.gasUsed.toString());
}
main().catch((e) => { console.error(e); process.exit(1); });
