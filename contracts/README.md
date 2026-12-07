# Persistent Artwork Token, draft 0.1: reference implementation

Unaudited. Written to test the rules of the standard, not for production use.

- `contracts/IPersistentArtwork.sol`: the interface (ERC-165 id `0x81f81e41`).
- `contracts/PersistentArtwork.sol`: an implementation on OpenZeppelin ERC-721 v5.
- `test/PersistentArtwork.test.js`: 16 tests covering the standard's rules.
- `scripts/anchor-demo.js`: mints a test token from a conservator `anchor` file.
- `contracts/PersistenceAnchor.sol`: the halfway house. A permissionless anchor for a
  persistence record's head hash, keyed by genesis digest and sender. Works beside any
  standard NFT, or none. No roles, no funds.
- `test/PersistenceAnchor.test.js`: 4 tests.
- `scripts/anchor-record-demo.js`: anchors a conservator record file and reads it back.

## Run

```bash
npm install --legacy-peer-deps
npx hardhat test
python3 ../conservator/conservator.py anchor my-work --out anchor.json   # from the conservator tool
ANCHOR=anchor.json npx hardhat run scripts/anchor-demo.js
python3 ../conservator/conservator.py record my-work --out my-work.record.json
RECORD=my-work.record.json npx hardhat run scripts/anchor-record-demo.js
```

`hardhat.config.js` compiles with the `solc` npm package, so no native compiler download is needed.

## Not included

The conservation fund extension, a registry for existing tokens, ERC-1155 and non-EVM
bindings, signed off-chain attestations, trustee replacement, and re-anchoring under a
new hash function. See the standard's "Open questions".
