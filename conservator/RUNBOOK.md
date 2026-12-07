# Conservator runbook

Commands assume the working directory holds `conservator.py` and that
`CONSERVATOR_STORE` points at the store. Needs Python 3.10+, `playwright`, `pillow`,
`numpy`, and a Chromium or Chrome browser.

## 1. Taking in a new work

```bash
python3 conservator.py intake path/to/work --id my-work --title "My Work"
```

- A folder is copied whole; a single HTML file is copied alone (add `--include other.js` for files beside it).
- The tool lists every outside host the work loads from. Best fix: bundle those files into the work and run intake again.
- It renders the work twice with a fixed seed and a virtual clock, with the network blocked, and reports whether the two renders match.
- Open `store/my-work/genesis/data/captures/` and look at the frames. If they show a loading screen or a blank page, raise `--budget`, set `--frames`, or enlarge `--viewport`, and run intake again.

Before sealing, the artist fills in the five documents under `genesis/data/`:
`score/score.md`, `score/display.md`, `dormancy/algorithm.md`, `rights/rights.md`, `provenance/provenance.md`.

```bash
python3 conservator.py seal my-work                    # refuses if outside dependencies remain
python3 conservator.py seal my-work --accept-external  # records them as a known weakness
```

Sealing is permanent. A document finished later is added without touching the package:

```bash
python3 conservator.py document-add my-work score finished-score.md --by "Artist name"
```

## 2. Storage routes

Copy the work to three independent places, then record each one.

```bash
python3 conservator.py export my-work --out my-work.zip
python3 conservator.py route my-work archive "https://github.com/OWNER/REPO/tree/main/store/my-work" --by "name"
python3 conservator.py route my-work public-network "ar://TRANSACTION_ID" --by "name"
python3 conservator.py route my-work offline "Drive A, studio; Drive B, off site" --by "name"
```

The tool records routes; it does not upload. Only record a route after the copy exists.

## 2b. Anchoring to a token

If the work has, or will have, a Persistent Artwork Token, write the manifest and the
values the contract needs:

```bash
python3 conservator.py anchor my-work
```

This writes `ledger/anchor.json`. Use its `genesisDigest` when minting, put its
`persistence` object in the token's metadata, and after each check send the
`reportDigest` (the hash of that check's ledger entry) to the contract's `recordCheck`.
The tool does not send transactions.

## 2c. The persistence record (standard NFT, or no token)

Use this when the token is an ordinary NFT, or there is none. The record is the ledger
with every entry signed, exported as one file.

**Keys.** Make one key per role and keep each private key with the party it belongs to.
Never keep the trustees' key beside the custodian's.

```bash
python3 conservator.py keygen artist --out keys/
python3 conservator.py keygen custodian --out keys/
python3 conservator.py keygen trustees --out keys/
```

**Declare the parties.** The first declaration is signed with the artist's key.

```bash
python3 conservator.py --key keys/artist.key --as "Artist name" parties my-work \
    --artist keys/artist.pub --custodian keys/custodian.pub --trustees keys/trustees.pub \
    --successor keys/successor.pub --verifier keys/verifier.pub --licence licence.pdf
```

**Link the token.** Signed with the artist's key. The command prints a sentence for the
minting wallet to sign; add the result with `--wallet-address` and `--wallet-signature`.
The tool stores that signature and does not verify it.

```bash
python3 conservator.py --key keys/artist.key --as "Artist name" link-token my-work \
    --asset eip155:1/erc721:0xCONTRACT/TOKENID
python3 conservator.py --key keys/artist.key --as "Artist name" link-token my-work \
    --none "never minted"
```

**Work as the custodian.** Pass the custodian's key to `route`, `check`, `drill`,
`attest` and `version-seal`. A signed `check` by the custodian or successor is the
heartbeat. Trustees sign `version-approve` and `attest --p4`.

```bash
export CONSERVATOR_KEY=keys/custodian.key CONSERVATOR_SIGNER="Custodian"
python3 conservator.py check my-work
python3 conservator.py attest my-work            # valid 366 days at most
```

**Export and verify.**

```bash
python3 conservator.py record my-work --out my-work.record.json
python3 conservator.py record-verify my-work.record.json
python3 conservator.py record-verify my-work.record.json --bag conservation-store/my-work/genesis
python3 conservator.py record-verify my-work.record.json --anchored-head 0xHEAD
python3 conservator.py record-verify my-work.record.json --at 2028-01-01T00:00:00Z
```

**Anchor.** Publish the record's `head` somewhere the custodian cannot edit: the
`PersistenceAnchor` contract, an attestation service, OpenTimestamps, an archive. Then
note it, so a reader knows where to look. The tool does not send transactions.

```bash
python3 conservator.py anchored my-work --where "eip155:1 PersistenceAnchor 0xADDRESS" --ref 0xTXHASH
```

Anchor after each grade and each approval, and at least yearly. Without an anchor a
record cannot show that its newest entries have not been withheld.

**What the verifier enforces.** The writing commands do not refuse a wrong-role key; the
verifier does. It rejects a grade above P3 not signed by the trustees, an approval signed
by the proposer, and any role entry from a key with no right to make it. Unsigned entries
written after the parties are declared are ignored.

## 3. Routine checks

| When | Command |
| --- | --- |
| Monthly, and on each new browser release | `python3 conservator.py check --all` |
| Monthly | `python3 conservator.py ledger-verify --all` |
| Yearly, per storage route | `python3 conservator.py drill my-work --route "offline drive A"` |
| Any time | `python3 conservator.py status` |

`check` exits non-zero if anything fails and writes an incident folder under
`ledger/incidents/` with `report.md`, the frames that rendered, and diff images.

## 4. Fire drills

Prove the monitor can see a failure. The result is logged as a fire drill, not a real check.

```bash
python3 conservator.py check my-work --inject drills/no-webgl.js
```

## 5. When a check fails

1. Read `report.md` in the incident folder. Look at the `actual-` and `diff-` images.
2. Classify it:

| What you see | Meaning | Next step | Tier |
| --- | --- | --- | --- |
| Fixity fail | Files damaged or changed | Restore from another route, re-run check | 1 |
| New outside requests | Work reached a host not recorded at sealing | Find what changed; report | 1 to report, 3 to fix |
| Render aborted, or page errors | The platform no longer runs the work | Try the browser recorded in `environment.json`; if that passes, propose pinning | 2 |
| Frames differ, no errors | Graphics-stack variation, or drift | Compare with the score's tolerance; propose a tolerance change or treat as drift | 2 |
| Pinned environment also fails | The work needs changing | Propose a migration | 3 |

3. Write up what you found for the people who decide. Include the incident path.

## 6. Proposing a change

```bash
python3 conservator.py version-new my-work          # working copy under versions/v001/
# edit versions/v001/data/release/ and write versions/v001/data/CHANGES.md
python3 conservator.py version-test my-work v001    # must match the genesis captures
python3 conservator.py version-seal my-work v001 --tier 3
```

`CHANGES.md` states what changed, why, which rung of the ladder it is, and what the
score says about it. Make the smallest change that works. Then stop and ask for approval.

A person approves:

```bash
python3 conservator.py version-approve my-work v001 --by "Name" --role trustee
```

From then on `check` tests the approved version. The genesis package is unchanged and
stays the reference.

## 7. What the grades mean here

`status` reports the highest grade the ledger supports, and what is missing for the next.

- P1: sealed, fixity passing, two routes recorded.
- P2: three routes, no outside dependencies, all five documents finished, repeatable render.
- P3: P2 plus a passing check in the last twelve months.
- P4: never granted by the tool. It needs trustees, a fund, independent verifiers and a restore drill.

## 8. Known limits of version 0.3

- Browser-based works only.
- The replay harness does not control Web Workers, audio time, CSS animations or video.
- Checks run on software graphics. Shader-heavy works can cost seconds per frame, so they get few frames.
- Signed, expiring grades exist only where keys are used. An unsigned store, like the trial store, has none.
- Wallet signatures on a token link are stored, not verified.
- `document-added` entries are not checked against a role.
- No key rotation for the artist, and no second, independent verifier.
- The tool does not publish anchors; it records where one was made.
- The tool records storage routes but does not upload to them.
- No independent verifier agent yet: one agent proposes and people approve.
