# Part 1: The framework

## Where the field stands

The methods exist; the coverage does not. Museums preserve their collections one work at a time, by hand, while millions of works sit on platforms with no conservation plan.

### What works today

| Practice | Who does it | What it gives |
| --- | --- | --- |
| Recording the artist's intent | [Variable Media Questionnaire](https://variablemediaquestionnaire.net/), [DPC guidance note](https://www.dpconline.org/docs/dpc-technology-watch-publications/technology-watch-guidance-notes/3167-preserving-digital-art/file) | A record of what may change and what may not, and which strategy the artist accepts |
| Disk imaging and emulation | [Tate](https://www.tate.org.uk/about-us/projects/software-based-art-preservation), [Rhizome](https://almanac.rhizome.org/pages/artifacts-infrastructure) | The original software running in a recreated environment |
| Web archiving | [Rhizome](https://almanac.rhizome.org/pages/artifacts-infrastructure) (Conifer, Webrecorder) | Replayable captures of networked work |
| Code and libraries fully on-chain | [Art Blocks](https://artblocks.io/onchain) | Works that rebuild from the chain with no company involved |
| Public source-code archive | Software Heritage, used for the [fxhash salvage](https://arxiv.org/abs/2611.29604) | A neutral home for generative source code |
| Cooperative stewardship | [TRANSFER Data Trust](https://grayarea.org/initiative/transfer-data-trust/) | An artist-owned archive on a peer-to-peer network, with a conservation care team |
| Dependency tracking | [ZKM Net Art Extinction Timeline](https://extinction.zkm.de/events/foundation-app-shutdown) | A public record of which shutdowns break which works, with fixes |
| Immersive media research | [Tate Preserving Immersive Media](https://www.tate.org.uk/about-us/projects/preserving-immersive-media) | A VR preservation report and an acquisition template |

Two caveats come from the practitioners themselves. Art Blocks says about 90% of its projects can be built from chain data alone, and also says browsers will change, so this is one step and not the whole job. Rhizome rates its emulation and web-archiving tools as most at risk from limited developer capacity, not from technical failure.

### What 2026 showed

- **Nifty Gateway** announced its closure in January. It was custodial, so collectors had to withdraw works by hand, and it promised to move media hosting to Arweave. [source](https://decrypt.co/355934/influential-nft-platform-nifty-gateway-shut-down-february)
- **Foundation** went offline in April. Its tokens remain on Ethereum, but its media gateway runs only until 27 April 2027. [source](https://extinction.zkm.de/events/foundation-app-shutdown)
- **fxhash** shut down on 17 August after bankruptcy. Researchers salvaged 28,193 generative programs by 5,532 artists into Software Heritage, because ownership was on-chain and the code was not. [source](https://arxiv.org/abs/2611.29604)
- **Shipyard**, the main maintainer of IPFS software and public gateways, stopped work on 30 September when its funding ended. The protocol continues under lighter stewardship. [source](https://cointelegraph.com/news/shipyard-winds-down-ipfs-protocol-labs-funding)

The pattern is the same each time. The ownership record survived, and the artwork turned out to depend on one organisation's budget.

### Gaps this framework fills

These are the gaps this survey found; a specialist review may find partial answers to some.

1. **No common package.** Each institution documents works its own way, and most platform works have no documentation at all.
2. **Monitoring is manual.** Breakage is usually found when someone tries to show the work.
3. **No funding model outside museums.** Platform works have no conservation money attached.
4. **AI-dependent work has no playbook.** Model retirement is a new failure, and lab policies on retired models vary.
5. **Spatial work guidance is early.** Tate's published outputs focus on VR, with augmented and geolocated work less covered.
6. **No public grading.** A buyer cannot tell a fully preserved work from a token pointing at one server.
7. **No portable record of care.** Ownership has a standard, the NFT. The history of a work's conservation has none.

## Principles

Ten rules govern every later section. Where a design choice is unclear, the earlier rule wins.

1. **The work is a score, not a file.** What persists is the work's identity: the behaviour the artist says must not change. Any one implementation is replaceable.
2. **Persistence is maintenance, not storage.** A work with no funded custodian is not preserved, however many copies exist.
3. **No single point of failure.** No one company, chain, storage network, model, format or person may be essential.
4. **Additive only.** Originals are never overwritten. Every intervention is a new version that is logged and can be rolled back.
5. **Verify, don't trust.** Each claim (the bits exist, the work runs, the output matches) is checked by an independent party against hashes and reference captures.
6. **Open and inspectable.** Open formats, readable source where rights allow, and a public conservation log.
7. **Humans hold accountability; agents do the labour.** Title, money and irreversible decisions sit with people who can be held to account.
8. **Design for succession.** Every role (storage host, agent, trustee, platform) has a named successor and a handover procedure.
9. **Proportionate effort.** The cost of care scales with the work. A framework only blue-chip works can afford has failed.
10. **Survive neglect.** A work must be recoverable after decades with no custodian, from one offline copy and plain-language instructions.

## The five layers

Every work is assessed on five layers, and it is only as persistent as its weakest one.

| Layer | What must survive | Typical failure | Control |
| --- | --- | --- | --- |
| 1. Bits | Every file, byte for byte | Unpinned storage, platform closure, lost keys | Three independent routes, scheduled hash checks |
| 2. Runtime | An environment that executes the bits | Browser change, removed API, retired model, dead hardware | Bundled dependencies, environment snapshots, emulation |
| 3. Score | The artist's statement of the work's identity | Artist unavailable, intent never written down | Artist interview, work-defining properties, reference captures |
| 4. Provenance and rights | Proof of authorship and ownership, and permission to conserve | Chain fork, lost contract context, no licence to modify | Signed manifest, conservation licence, off-chain copy of records |
| 5. Stewardship | A funded party responsible for layers 1 to 4 | Company closes, money stops, nobody notices | Trustees, ring-fenced fund, named successor, public record |

Layer 5 is the one whose failure lets the others fail unnoticed, which is why it gets the most design attention here.

An NFT covers part of layer 4 only: it proves ownership. Everything else in the table has to be supplied beside it.

For installations, the playback equipment, physical components and display specification described in the [DPC guidance note](https://www.dpconline.org/docs/dpc-technology-watch-publications/technology-watch-guidance-notes/3167-preserving-digital-art/file) sit inside layers 2 and 3.

## Work classes and risk

Works fall into seven classes by what they depend on at run time, and the class sets the highest grade a work can reach today. Grades P0 to P4 are defined under Persistence grades.

| Class | Example | Main dependency | Risk | Realistic ceiling today |
| --- | --- | --- | --- | --- |
| A. Static media | Image, video or audio file | File format and storage | Low | P4 |
| B. Self-contained code | Deterministic generative script with no network calls | Browser or language runtime | Low to medium | P4 |
| C. Code with external parts | Script that loads a library or media from another host | Third-party hosts | Medium | P4 once every dependency is bundled |
| D. Server-dependent | Work needing a backend, a database or a live feed | An operator and its APIs | High | P4 if the server can be re-hosted from the package; P1 for parts that rely on someone else's live service |
| E. AI-model-dependent | Work that calls a model while it runs | Model weights and inference hardware | High with open weights, very high with a hosted model | P3 to P4 with stored open weights; P1 for the live work on a hosted model |
| F. Spatial and XR | Headset, augmented or geolocated work | Engine, device, platform anchors | Very high | P3 |
| G. Hardware installation | Custom electronics, displays, sensors | Physical equipment | High | P3 to P4 with spares and a display specification |

A work with parts in several classes takes the ceiling of its weakest essential part. An artist can raise a work's class at the design stage far more cheaply than a conservator can later.

## The strategy ladder

When a work stops running, the conservator climbs a fixed ladder and stops at the first rung that works. Each rung changes more than the one before, so each needs more authority.

1. **Run as is.** The work still runs on current platforms. Nothing is changed.
2. **Pin the environment.** The work runs in an archived browser build or container. The work's own files are untouched.
3. **Emulate.** The original system is recreated in full, as Tate does from disk images and Rhizome does with layered images and emulation as a service.
4. **Migrate.** The code is patched as little as possible. The patch is a new version and the original stays.
5. **Reinterpret.** The work is rebuilt from the score. This happens only if the artist allowed it or the trustees decide it, and the result is labelled as a reinterpretation.

### The shared environment library

One library of archived browsers, operating-system images, emulators and graphics-driver notes serves every work in a collection. Tate plans a similar software library for reinstalling works part by part, and Rhizome keeps base images adapted for classes of artwork.

This library is where pooling pays off. Fixing one retired browser feature once restores every work that used it.

### The tools need care too

Emulators and archiving tools are themselves software with few maintainers. The fund should pay toward the upkeep of the open tools it relies on, and the environment library should hold working copies of them.

## Persistence grades

Each work carries a public grade from P0 to P4, earned by evidence in its record. The grade tells a buyer, lender or insurer what care the work actually has.

| Grade | Name | Requirement | Evidence a reader can check |
| --- | --- | --- | --- |
| P0 | Unprotected | One host or one copy; no documentation | None |
| P1 | Stored | Complete bits in two independent places with hashes; ownership record readable without the platform | Two recorded storage routes |
| P2 | Packaged | Full genesis package, with dependencies, score, captures and rights, on three routes | All three kinds of route, a licence, finished documents |
| P3 | Monitored | Scheduled automated checks of bits and execution, a public record, and a named custodian | A passing check within the last 366 days |
| P4 | Stewarded | Funded mandate, independent verification, human trustees, a named successor, a dormancy kit, and a passed restore drill | An attestation signed by the trustees |

### Rules

- **A grade is a signed attestation.** The custodian signs grades up to P3 and the trustees sign P4. Each carries an expiry date no more than 366 days ahead.
- **Grades lapse unaided.** Once a grade's date has passed, or the work is dormant, a reader treats it as P2 at most. Nobody has to withdraw anything.
- **Grades are per work**, not per platform or per collection.
- **Unrunnable runtimes cap the grade.** A live work that needs a service nobody else can run stays at P1. Its recordings are graded separately.
- **Salvaged works carry an S**, such as P1-S, and cannot rise above P1 until the artist grants the conservation licence.
- **The grade names its custodian** and sits in the record, so the claim can be checked.

Tiered levels are an established idea in archives: the [NDSA Levels of Digital Preservation](https://www.ndsa.org/publications/levels-of-digital-preservation/) grade an organisation's programme. These grades apply the same idea to a single artwork.
