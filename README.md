# Digital Art Persistence

**Draft 0.1. A framework, a record format and an optional token standard for keeping digital artworks alive.**

In 2026 four organisations that digital art relied on closed, went offline or stopped work: Nifty Gateway, Foundation, fxhash and Shipyard. Each time the tokens survived, and the art turned out to depend on one organisation's budget. An NFT records who owns a work. Nothing records who is keeping it alive.

This repository supplies the missing half: a way to keep a digital work running for decades, and a public grade that shows whether anyone is doing it.

![One sealed package and one signed record; everything on-chain is optional](spec/img/at-a-glance.png)

## The grade

Every work carries a grade from P0 to P4. To grade any work, read down the table and stop at the first line that is not true.

| Grade | Name | The work has earned it when |
| --- | --- | --- |
| P0 | Unprotected | Nothing below is true |
| P1 | Stored | Complete copies sit in two independent places |
| P2 | Packaged | It is sealed with its dependencies, the artist's rules and reference captures, in three independent places |
| P3 | Monitored | A named custodian has checked it within the last year, in a public record |
| P4 | Stewarded | Its care is funded, independently verified, and backed by trustees and a successor |

A grade carries an expiry date at most a year ahead, so a neglected work loses it without anyone having to act.

## What is here

| Folder | Contents |
| --- | --- |
| [`spec/`](spec/README.md) | The specification, in eight files. Start with [the summary and the short path for one artist](spec/0-summary-and-start-here.md). |
| [`conservator/`](conservator/README.md) | A working tool that packages, checks, signs and verifies browser-based works, with the mandate and runbook an agent or a person follows. |
| [`contracts/`](contracts/README.md) | Two Solidity contracts: a minimal anchor for a record's latest hash, and a reference Persistent Artwork Token. |
| [`test-vectors/`](test-vectors/README.md) | Example records, valid and broken, with the result a verifier must give for each. |

## Status

- **Draft, for comment.** Nothing here is a finished standard.
- **Tested locally, not audited, not deployed.** The contracts pass 20 tests on a local test chain. Do not put anything of value behind them.
- **Trialled on five real works**, which still sit at P0 because their documents and storage routes are unfinished.
- **Not legal advice.** The sections on rights, licences and salvage describe what needs settling. Anyone relying on them needs a lawyer in their own jurisdiction.
- **Many proposals are untested.** The spec says which, in its Sources section.

## Try it

```bash
pip install cryptography
python3 conservator/conservator.py record-verify test-vectors/valid.record.json
python3 conservator/conservator.py record-verify test-vectors/rogue-custodian.record.json
bash test-vectors/check.sh
```

Packaging and checking a work also needs `playwright`, `pillow`, `numpy` and a Chromium browser. See [`conservator/README.md`](conservator/README.md).

## Contributing

This is meant to be built on. See [CONTRIBUTING.md](https://github.com/dali1986/digital-art-persistence/blob/main/CONTRIBUTING.md) for how to propose a change, and the Open questions section of [Part 6](spec/6-practice-proof-roadmap.md) for where help is most needed: a second, independent verifier, legal review, and profiles for AI-dependent and spatial work.

## Licence

- Text and diagrams: [Creative Commons Attribution 4.0 International](https://github.com/dali1986/digital-art-persistence/blob/main/LICENSE-docs.md).
- Code: [MIT](https://github.com/dali1986/digital-art-persistence/blob/main/LICENSE).
