# Digital Art Persistence: Framework, Record and Token Standard

Draft 0.1 · 7 December 2026 · Ralgo

## Summary

In 2026 four organisations that digital art relied on closed, went offline or stopped work: Nifty Gateway, Foundation, fxhash and Shipyard. Each time the tokens survived, and the art turned out to depend on one organisation's budget. An NFT records who owns a work. Nothing records who is keeping it alive.

This document supplies the missing half: a way to keep a digital work running for decades, and a public grade that shows whether anyone is doing it.

### The grade

Every work carries a grade from P0 to P4, in the way an appliance carries an energy rating. To grade any work, read down the table and stop at the first line that is not true.

| Grade | Name | The work has earned it when |
| --- | --- | --- |
| P0 | Unprotected | Nothing below is true |
| P1 | Stored | Complete copies sit in two independent places |
| P2 | Packaged | It is sealed with its dependencies, the artist's rules and reference captures, in three independent places |
| P3 | Monitored | A named custodian has checked it within the last year, in a public record |
| P4 | Stewarded | Its care is funded, independently verified, and backed by trustees and a successor |

A grade carries an expiry date at most a year ahead. A neglected work loses its grade without anyone having to act.

### How it works

A digital artwork persists when five things survive together: its bits, a way to run them, a description of what it must do, proof of what it is and who may care for it, and a funded custodian. Most losses so far come from the last one failing, not the first.

Four pieces keep all five:

- **A genesis package.** The work, its dependencies, the artist's score (the artist's rules for what must never change), reference captures and rights, sealed once at release and identified by its hash.
- **A persistence record.** One signed, append-only file holding everything that happens to the work after sealing. It sits beside any standard NFT, or beside no token at all.
- **Three independent storage routes**, so no company, chain or network is essential.
- **A conservator stack and a fund.** AI agents monitor and repair, independent agents check them, and human trustees hold title, money and the final say.

Putting any of this on a chain is optional and comes in three levels: nothing, an anchor of the record's latest hash, or a full Persistent Artwork Token that enforces the rules by contract. The default recommended here is a standard NFT plus the record, anchored at least once a year.

### What it asks of an artist

Three things per work: make it self-contained, write one page about what must never change, and run a tool. For a catalogue of code works the cash cost is tens of pounds a year. The Start here section below is the whole of it.

### What exists today

- **A working tool**, conservator 0.3, that packages, checks, signs and verifies browser-based works. It was trialled on five real works, each rendering identically twice with no network and no graphics card.
- **Two contracts**, a minimal anchor and a reference token, passing 20 tests on a local test chain.
- **Nothing audited or deployed.** The five trial works sit at P0 because their documents and storage routes are unfinished. The trustees, the fund and the legal paperwork are designs, not things that exist.

### Words used here

| Term | Meaning |
| --- | --- |
| Score | The artist's rules for what must never change in a work, and what may |
| Genesis package | The work and everything needed to run and judge it, sealed once |
| Persistence record | The signed, running history of a work's care |
| Route | One independent place where a copy is kept |
| Custodian | Whoever runs the checks: an agent or a person |
| Anchor | A copy of the record's latest hash, published where it cannot be edited |
| Dormancy | Three years of silence, after which public archives may step in |

### How the document is organised

| Part | Answers | Most useful to |
| --- | --- | --- |
| [Start here](#start-here-the-short-path-for-one-artist) | What one artist or collector actually does | Artists and collectors |
| [1. The framework](1-framework.md) | Why works are lost and what must survive | Anyone deciding what good care is |
| [2. Keeping a work](2-keeping-a-work.md) | What goes in the package, where copies live, how checks and changes work | Artists and conservators |
| [3. Who looks after it](3-who-looks-after-it.md) | Agents, trustees, rights, succession, money | Platforms, institutions, estates |
| [4. The persistence record](4-persistence-record.md) | The signed file that carries a work's history | Anyone building or reading records |
| [5. On-chain options](5-on-chain-options.md) | Anchors and the token standard | Platforms and contract developers |
| [6. Practice, proof and roadmap](6-practice-proof-roadmap.md) | Checklists, what was built and tested, what is open | Everyone |
| [Appendix](appendix-technical-specification.md) | Source code, schemas and layouts | Implementers |

## At a glance

The work is sealed into a package once, and everything that happens afterwards is written to a signed record beside it.

![One sealed package and one signed record; everything on-chain is optional](img/at-a-glance.png)

Read the top row left to right: the work becomes a package, and the package gains a record. The bottom row is where each of them goes. Only the middle box of the bottom row, the three storage routes, is required; the token and the anchors are optional.

## Start here: the short path for one artist

An artist does three things per work, a tool does the rest, and the institutional layer stays out of sight. Everything else in this document is the reasoning behind the tool's defaults.

### What the artist does

1. **Make the work self-contained.** One folder that runs offline, with every library and font inside it.
2. **Write one page.** What the work is, what must never change, and what may.
3. **Run the tool**, look at the frames it captured, and seal.

### What the tool does

```bash
python3 conservator.py intake path/to/work --id my-work --title "My Work"
# look at the captured frames, then fill in the five documents
python3 conservator.py seal my-work
python3 conservator.py route my-work offline "Drive A, studio; Drive B, off site" --by "name"
python3 conservator.py check --all
python3 conservator.py record my-work --out my-work.record.json
```

- **At intake** it copies the work, lists anything fetched from outside, renders it twice offline and saves reference frames.
- **At sealing** it hashes every file, writes the package and starts the ledger.
- **On each check** it re-hashes, re-renders and compares, and writes an incident report only when something fails.
- **On export** it writes the record, which goes wherever the package goes.

The tool records storage routes; it does not upload. Copies to a public network, an archive and two offline drives are made by hand or by a script, and recorded once they exist.

### Once a year

- Publish the record's head hash somewhere outside your control, and note where.
- Rebuild one work from one copy alone.
- Renew each grade, which otherwise lapses by itself.

### Signing, when you are ready

Make a key for yourself as artist and one for whoever runs the checks. Name a different person or organisation as trustees, even informally. One person holding every key defeats the separation the rules depend on.

### What can wait

Trustees with legal standing, a fund, a P4 grade and the token standard matter to platforms and museums. A lone artist can reach P3 without any of them. A platform can run the same tool at release, so the artist only answers the one-page questions.

### What it costs

For a catalogue of about a hundred browser-based code works: roughly £100 to £150 in the first year and £20 to £50 a year after that, plus the time to write each work's page. The estimate and its assumptions are under Funding and cost.

### If you collect rather than make

Three questions tell a collector most of what a grade would:

1. Where are the copies, and who runs each place?
2. What is the grade, and when does it expire?
3. Who is the custodian, and who takes over if they stop?

Keep your own copy of the package and the record, and plan who inherits your keys.
