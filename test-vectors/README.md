# Test vectors

Records with the result a verifier must give for each. They let a second implementation prove it agrees with the reference verifier in `conservator/conservator.py`.

All five come from one test run on a scratch copy of a work, with throwaway keys, a placeholder token id and placeholder storage locations. They are not records of real works.

Every result below is judged at a fixed time, `2026-12-07T00:00:00Z`, so that grades and heartbeats do not drift with the clock.

| File | What was done to it | Expected result |
| --- | --- | --- |
| `valid.record.json` | Nothing. A full signed lifecycle: parties, token link, documents, three routes, check, drill, grade, anchor | Valid. Grade P3 in force. Current version is the genesis package |
| `tampered.record.json` | One storage location edited after signing | Invalid: hash chain broken at entry 12 |
| `truncated.record.json` | The last three entries withheld | Valid when read alone, with no grade in force. Invalid when checked against the anchored head `97725b46...13d0bf` |
| `rogue-custodian.record.json` | The custodian's key attests P4 and approves its own Tier 3 version | Valid, with entries 19 and 21 rejected. Grade stays P3. Current version stays the genesis package |
| `rogue-then-approved.record.json` | The same, then the trustees approve that version | Valid, with entries 19 and 21 still rejected. Current version becomes `v001` |

The exact output of the reference verifier for each is in `expected/`, as JSON.

## Run

```bash
bash test-vectors/check.sh
```

The script runs the reference verifier on each file and compares the outcome with the table above. It needs Python 3 and the `cryptography` package.

## The three outcomes

- **Invalid**: the hash chain, a signature or the genesis digest fails. The whole record is refused.
- **Rejected entry**: an entry is signed by a key with no right to make it. That entry is ignored and the rest of the record stands.
- **Valid**: neither of the above. Warnings may still be listed.

A verifier that treats a rejected entry as making the record invalid is wrong: one rogue entry must not be able to destroy a work's history.
