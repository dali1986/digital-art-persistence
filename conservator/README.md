# Conservator agent, version 0.3

A working first version of the conservator described in the Digital Art Persistence
Framework. It has two halves:

- **A tool** (`conservator.py`) that packages a browser-based work, captures reference
  frames, checks the work still matches them, and keeps a tamper-evident ledger.
- **A role** (`MANDATE.md`, `RUNBOOK.md`, `AGENT_PROMPT.md`) that tells any agent, human
  or AI, what it may do with that tool and what needs a person.

## What it does

| Step | Command | What happens |
| --- | --- | --- |
| Take in a work | `intake` | Copies the work, lists outside dependencies, renders it twice offline with a fixed seed and virtual clock, saves reference frames |
| Freeze it | `seal` | Writes a BagIt bag (the genesis package) and starts the ledger |
| Check it | `check` | Re-hashes every file, re-renders, compares with the reference frames; writes an incident report on failure |
| Prove recovery | `drill` | Rebuilds from a copy of the package alone and checks it |
| Test the monitor | `check --inject` | Simulates a browser dropping a feature, to prove a failure is caught |
| Propose a fix | `version-new`, `version-test`, `version-seal` | Builds a new version beside the original, never over it |
| Approve a fix | `version-approve` | A named person signs off; the ledger records who |
| Anchor to a token | `anchor` | Writes the manifest and digests a Persistent Artwork Token stores |
| Sign the ledger | `keygen`, `--key`, `--as` | Makes a key per role; every entry a command writes is signed |
| Declare roles | `parties` | Records which key is artist, custodian, successor, trustees, verifier, and the licence's hash |
| Link a standard NFT | `link-token` | Points the record at an existing or new token, or states there is none |
| Grade | `attest` | Writes a signed grade with an expiry date, at the level the ledger supports |
| Export the record | `record` | Writes the whole signed ledger as one portable file |
| Verify a record | `record-verify` | Checks a record file alone: chain, signatures, roles, grade in force, dormancy |
| Note an anchor | `anchored` | Records where the record's head hash was published |
| Report | `status`, `ledger-verify` | Grade evidence per work, and a check that the ledger is intact |

## Quick start

```bash
pip install playwright pillow numpy cryptography
python -m playwright install chromium        # or set CONSERVATOR_BROWSER to a Chrome path
export CONSERVATOR_STORE=./conservation-store

python3 conservator.py intake path/to/work --id my-work --title "My Work"
# look at the frames in conservation-store/my-work/genesis/data/captures/
# fill in the five documents under genesis/data/ (score, display, algorithm, rights, provenance)
python3 conservator.py seal my-work
python3 conservator.py check --all
python3 conservator.py status
```

## The persistence record

The halfway house between a plain NFT and the full token standard: the token stays
standard, and one signed file carries everything else. See `RUNBOOK.md` section 2c.

```bash
python3 conservator.py keygen artist --out keys/          # one key per role
python3 conservator.py --key keys/artist.key --as "Artist" parties my-work \
    --artist keys/artist.pub --custodian keys/custodian.pub --trustees keys/trustees.pub
python3 conservator.py --key keys/artist.key --as "Artist" link-token my-work \
    --asset eip155:1/erc721:0xCONTRACT/TOKENID
python3 conservator.py --key keys/custodian.key --as "Custodian" check my-work
python3 conservator.py --key keys/custodian.key --as "Custodian" attest my-work
python3 conservator.py record my-work --out my-work.record.json
python3 conservator.py record-verify my-work.record.json
```

`record-verify` needs only the file. It reports the record as invalid if the hash chain,
a signature or the genesis digest fails. An entry signed by a key with no right to make
it is rejected and ignored, and the rest of the record stands.

## How a work is stored

```text
conservation-store/my-work/
├── genesis/            immutable BagIt bag; its manifest hash is the work's identifier
│   └── data/
│       ├── release/    the work as released
│       ├── captures/   reference frames
│       ├── tests/      procedure.json and the replay harness
│       ├── score/      the artist's definition of the work
│       ├── dormancy/   plain-language instructions for a reader with no tools
│       ├── environment/ rights/ provenance/
├── versions/           later versions, each its own bag
├── addenda/            documents finished after sealing
└── ledger/
    ├── ledger.jsonl    append-only; each line carries the hash of the line before
    └── incidents/      reports, rendered frames and diff images for every failure
```

## How a check stays repeatable

`harness.js` is injected before the work's own code. It seeds `Math.random`, replaces the
clock with a virtual one, and advances timers and animation frames only when told to.
The network is blocked, so a work that reaches for an outside host is caught. Rendering
uses software graphics, so no graphics card is needed.

## Files

- `conservator.py`: the tool, one file.
- `harness.js`: the replay harness; a copy goes into every package.
- `drills/`: scripts that simulate platform drift.
- `templates/`: the five documents the artist fills in.
- `MANDATE.md`: the agent's standing instructions and limits.
- `RUNBOOK.md`: procedures and commands.
- `AGENT_PROMPT.md`: prompt for a scheduled AI run.
- `ci/conservator.yml.example`: a monthly check for GitHub Actions. Untested template; copy it to `.github/workflows/` and adjust its paths to use it.

See section 8 of the runbook for what this version does not do.

Records to try `record-verify` on are in `../test-vectors/`. They come from a test run with throwaway keys, a placeholder token id and placeholder storage locations, and are not records of real works.
