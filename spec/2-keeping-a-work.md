# Part 2: Keeping a work

## The genesis package and the ledger

Every work has two linked objects. The **genesis package** is made at release, addressed by its content hash, and never changes. The **ledger** sits beside it, points at that hash, and only grows.

A competent stranger with both, and no other help, should be able to run the work and judge whether it is running correctly.

| Part of the genesis package | Contents | Why it is there |
| --- | --- | --- |
| Manifest | Every file with its hash, size and format, signed by the artist | Proves completeness and detects damage |
| Source and build | Readable source, not only minified output, with build steps and exact versions | Lets a future conservator understand and port the work |
| Dependencies | Every library, font, shader, asset and model, bundled | Removes reliance on other hosts at run time |
| Environment record | Browser, operating system, graphics hardware and driver versions it was verified on, plus a container or disk image where needed | Tells an emulator what to recreate |
| Score | The artist's statement of what must stay, what may change, and which strategies are acceptable | Defines the work's identity when the technology changes |
| Display specification | Aspect, resolution, frame rate, colour, sound, duration, interaction, room conditions | Defines a correct showing |
| Reference captures | Frames, video and audio at fixed seeds and times, with the capture environment | Gives checks something to compare against |
| Test procedure | Machine-runnable steps: how to launch, which seeds, when to capture, and the comparison metric with its pass threshold | Makes monitoring automatic and settles borderline results in advance |
| Replay harness | For works that use the clock or live data: a recording of those inputs | Lets a test replay a fixed slice of a work that never repeats |
| Dormancy kit | A plain-language account of the algorithm and formats, a minimal build, and high-resolution captures | Lets someone recover the work after decades with no custodian |
| Provenance | Contract addresses, token identifiers, transaction hashes and a copy of the metadata | Keeps the ownership record readable if a chain or site goes |
| Rights | Conservation licence, moral-rights paperwork, third-party licences, estate contacts | Makes future intervention lawful |

### The ledger

The ledger holds everything that happens after release: check results, incidents, custody changes, grade attestations and version records. Each entry carries the hash of the entry before it, so the history cannot be quietly rewritten.

A new version of the work is its own content-addressed package. The ledger records its hash, what changed, who approved it, and the genesis hash it descends from.

The ledger has to live outside the genesis package. A log inside the package would change the package's hash at every check and break every link that addresses it by content.

When every entry is signed and the ledger is exported as one file, it is the **persistence record** that Part 4 specifies.

### Rules for the score

The score follows the Variable Media approach: the artist ranks storage, emulation, migration and reinterpretation, and says which are refused. It is taken by interview while the artist is available, and the DPC guidance advises doing this early.

For deterministic work the reference is exact: the same seed must give the same frame. For work that varies by graphics hardware, the test procedure names the metric and the threshold. Structural similarity and a pixel-difference histogram serve for images, and a spectral difference for audio.

Metrics defined by a formula are preferred. A learned metric such as LPIPS depends on a model that would itself need preserving. The score also gives passing and failing examples, so a borderline result has a precedent.

### Works that use time or outside data

A work that reads the clock, a block hash, the weather or any live feed cannot be tested against a fixed capture. Its package carries a replay harness: a recording of those inputs over chosen periods, and a switch that feeds the recording to the work in place of the live source.

The score says whether a replayed showing counts as the work or only as a test of it.

### The dormancy kit

Continuous monitoring will stop at some point, through neglect, conflict or a change of technology. The dormancy kit is what a conservator finds when they open one offline copy decades later with nothing else to go on.

- **A plain-language account of the work**: what it does, the algorithm in prose and pseudocode, and every file format used.
- **A minimal build**: the work reduced to the smallest well-specified target available, such as WebAssembly, with that target's specification included.
- **High-resolution captures**, as the last-resort record if nothing can be made to run.
- **Instructions that assume no network** and no knowledge of this framework.

The kit is required for P4 and recommended below it. A complete re-implementation with no dependencies would be a reinterpretation, and it is not required. For shader-heavy work the prose account and the captures carry the load.

### Authoring for persistence

A work built this way starts in class B and costs little to keep:

- Deterministic from a seed, with no dependence on the clock unless the score says so.
- No network calls at run time.
- Standard, long-established platform features only; nothing experimental.
- Resolution-independent drawing.
- Unminified source kept beside any compressed release.
- A path that still runs with no graphics card.

### Package layout

One workable layout uses a BagIt bag for the genesis package and a plain directory for the ledger, so libraries and museums can ingest it without conversion. File names are illustrative.

The full directory tree is in the appendix.

Each later version is a bag of its own with the same layout, stored beside the genesis bag and never inside it.

## Storage and redundancy

Every package lives on three routes that share no operator, technology, jurisdiction or funding source. Any one route alone must be enough to rebuild the work. The record travels with the package on each route.

| Route | Options | Fails when |
| --- | --- | --- |
| 1. Public network | On-chain for small code; a pay-once network; a content-addressed network with pinning the custodian controls | The network loses its maintainers or its economics |
| 2. Institutional or cooperative archive | Museum or library repository, a public source-code archive, an artist cooperative | The institution closes or changes policy |
| 3. Custodian offline copies | Cleartext cold copies on durable media at two sites, plus the collector's own copy | The custodian fails with no successor |

### Rules

- **Address by content, not location.** Tokens, manifests and records hold the content hash. A link to one gateway is a single point of failure. The ERC-8495 draft reports that 113 of 204 surveyed token addresses written as gateway links failed to load. [source](https://eips.ethereum.org/EIPS/eip-8495)
- **Check fixity on a schedule.** Each route is hashed against the manifest, and a damaged copy is repaired from another route.
- **Run a restore drill yearly.** A sample of works is rebuilt from each route alone, and the result is logged.
- **Keep ownership records off-chain as well.** A signed copy of provenance travels in the package.
- **Record a route only after the copy exists.**

### Offline copies

Offline copies are kept unencrypted wherever the conservation licence allows the content to be shown. Over decades a lost key is a likelier failure than a breached vault, so these copies rely on physical custody and need no key to read.

- **Encrypt only what must stay private**, such as collector details or embargoed material. Split those keys among several trustees so that no single loss locks the content.
- **Use two kinds of media.** One copy sits on write-once archival media and one on ordinary drives that are refreshed on a schedule.
- **Include the dormancy kit and a copy of the record** on every offline copy.
- **Label each copy in plain language** on the outside: what it is, how to read it, and whom to contact.

### What each technology is good for

**On-chain storage** is the strongest route for code small enough to fit. Contract size is tight, about 24 KB on Ethereum according to [Regina Harsanyi's talk](https://medium.com/@wac-lab/blockchain-storage-is-not-preservation-how-to-conserve-on-chain-art-for-the-long-term-b3074458c4a8), and a chain can fork or come to rely on a few node operators. It also keeps only the bits, and the runtime problem remains.

**Pay-once networks** such as Arweave fund storage from an endowment built on upload fees. That endowment assumes storage keeps getting cheaper, and the [COPTR registry](https://coptr.digipres.org/Arweave) describes its permanence as theoretical. It is a good route 1 and should not be the only route.

**Content-addressed networks** such as IPFS verify content well and guarantee availability not at all. A file stays reachable only while someone pins it, which the Foundation and Shipyard events of 2026 made plain.

## Checks and drills

A check answers two questions: are the bits intact, and does the work still run as it did. Drills answer a third: would anyone notice if it did not.

### Routine checks

- **Fixity check, monthly.** Every route is hashed against the manifest.
- **Render test, when the platform changes.** The work is launched at fixed seeds on each new browser or driver release, including pre-release channels, and compared with the reference captures. A full pass also runs each quarter.
- **Comparison by the named metric.** Shader-based work is judged by the metric and threshold in its test procedure, not bit for bit, because graphics hardware differs in floating-point behaviour.
- **Deprecation watch.** Browser release notes, platform notices and public trackers such as the ZKM timeline are read for changes that will break a known dependency before they land.

Rendering an unchanged work in an unchanged environment every night yields no information. Checks follow change, not the calendar.

### How a check stays repeatable

A render test only means something if two runs of an unchanged work give the same frames. The reference tool gets there in four ways:

- A replay harness is loaded before the work's own code. It seeds the random source and replaces the clock with a virtual one.
- Timers and animation frames advance only when the harness steps them, so frame 80 is always the same moment.
- The network is blocked, so a work that reaches for an outside host is caught at intake.
- Rendering uses software graphics on the processor, so no graphics card is involved.

Captures are taken after loading has finished, and across enough frames to show the work moving.

### Drills

| Drill | What it does | How often |
| --- | --- | --- |
| Restore drill | Rebuilds the work from a copy of the package alone, on one route, and checks it | Yearly, per route |
| Fire drill | Injects a failure, such as a browser feature switched off, and confirms the monitor reports it | Yearly, and after any change to the monitor |
| Move drill | Brings a living or server-based work up on a second machine from the package and the latest snapshot | Yearly, with one run on a processor only |

### When a check fails

A failed check writes an incident report with the rendered frames and a difference image. The conservator then climbs the strategy ladder from the lowest rung, and any fix beyond routine repair goes through change control.

## Change control

Every action falls into one of three tiers, and the tier decides who may take it. The more an action touches the work itself, the more people must agree.

| Tier | Examples | Who may act | Notice |
| --- | --- | --- | --- |
| 1. Routine | Re-pin a file, repair a damaged copy from another route, renew storage, re-run checks | An agent alone, inside its spending cap | Logged; no version created |
| 2. Access without alteration | New environment snapshot, emulator configuration, a wrapper that leaves the work's files untouched | Repair agent proposes; two verifier sign-offs and a human conservator's review; approved by the trustees or the artist | Logged as a new version |
| 3. Alteration | Editing the work's code, replacing a dependency or model, reinterpretation, changing custodian, spending above the cap, anything irreversible | A trustees' vote, with the artist or estate consulted | Public notice period, then logged as a new version |

### Standing rules

- **The proposer never approves.** Whoever proposes a version cannot be the one who approves it, at any tier.
- **Nothing is deleted.** The pointer to the current version can move. The original always stays reachable.
- **Every version is reproducible.** A version that cannot be rebuilt from the record is not accepted.
- **Every showing is labelled.** A viewer is told whether they see the original running natively, the original in emulation, a migrated version, or a reinterpretation.
- **Emergency power is copy-only.** When a host announces closure, an agent may copy and preserve at once. It may not modify anything under emergency power.
- **The artist's score outranks the trustees** on what the work is. The trustees decide only where the score is silent.

### Replacing an agent

Trustees can change the model or the operator behind any agent role at any time. A new agent passes a handover test: working only from the mandate and the record, it must reproduce the last set of checks and reach the same results.

### Disputes and audit

Anyone may file an objection to a tier 3 proposal during the notice period, and the trustees must answer it in the record. An outside auditor reviews the record, the fund and a sample of works each year.

## AI-dependent and living works

What matters is whether the model is needed while the work runs, and whether anyone but its maker can run it.

| Case | Treatment | Ceiling |
| --- | --- | --- |
| Model used only in making the work | The output is ordinary code or media. Record the model and prompts as provenance, not as a dependency. | As class A to C |
| Open-weights model called at run time | Store weights, tokenizer, inference code, settings and seeds in the package. Record the hardware needed. | P3 to P4 |
| Hosted proprietary model called at run time | The live work cannot be preserved by the custodian. Choose one of the four routes below. | P1 for the live work |

### Routes for hosted-model work

1. **Declare the model variable.** The score treats the model as a performer. Any successor that passes stated behaviour tests may play the part.
2. **Preserve recordings.** A large, representative set of sessions is captured, and the recordings are the preserved work, graded as class A.
3. **Negotiate retention.** The custodian seeks a licence or escrow for the model version. This is rarely available today.
4. **Build a stand-in.** An open model is tuned to behave like the original. This is a reinterpretation and is labelled as one.

The artist should pick the route at release, because it is a statement about what the work is.

### Do not count on lab retention

Lab policies on retired models vary. Anthropic has committed to keep the weights of its released models for at least the life of the company, and describes public access to retired models as something it is only exploring. [source](https://www.anthropic.com/research/deprecation-commitments) Retained weights keep a door open, but they do not keep an artwork running.

### A living work on open weights

A work that runs continuously and accumulates memory needs a pinned open model, a portable package and backed-up state, with something always running it.

- **Pin everything.** The exact weights file, quantisation, sampling settings, system prompt and inference software version go in the package.
- **Define correct behaviour, not exact output.** Model output can differ across hardware even with fixed seeds, so the score sets behaviour tests in place of frame matching: does it recall its history, does it answer in character.
- **Treat the state as the work.** Accumulated memory cannot be regenerated. It is snapshotted on a schedule the score sets, to the same three routes as everything else. Losing the machine is then an outage; losing the state would end the work.
- **Choose a model smaller than needed.** One that runs on ordinary hardware, even slowly on a processor alone, is far easier to keep alive in twenty years than one that needs a particular graphics card.
- **Decide whether the model is fixed.** Fixed is easier to preserve. If growing with new models is the point, the score defines the character and the model becomes replaceable too.

### Generated worlds

If the generator is deterministic, keep the generator and seed. If not, keep world-state snapshots and recordings.

## Hardware and emulation

Most digital works need no particular hardware kept. The rule is to depend on specifications, not objects: a work written to a published standard can outlive every machine that ever ran it.

| Group | Works | What has to be kept |
| --- | --- | --- |
| No hardware to keep | Images, video and audio in standard formats; self-contained code that runs in a browser or on a standard processor | Nothing physical. Software can imitate published standards indefinitely |
| A computer must be running, but any will do | Living AI works; anything with a server | A host, backed-up state, and proof the work can leave that host |
| Specific hardware is part of the work | Headset and spatial pieces; custom electronics, sensors and unusual displays; code written for one vendor's chip with no fallback | Spare devices and a record of the experience |

Which group a work lands in is mostly decided when it is made. A fallback path added at the start is cheap, and one added later is expensive.

### Processors and graphics cards

Processors are the safe dependency and graphics cards are the risky one. Mainstream processor families are publicly documented and routinely emulated. A graphics card's internals and drivers are proprietary, and nobody emulates a particular card faithfully.

So the aim is to make the graphics card optional:

- **Keep a processor-only path and test it now.** Model inference and rendering are arithmetic that any processor can do, only more slowly.
- **Write to a standard graphics interface, not a card.** The published standards have software implementations that draw everything on the processor.
- **Avoid vendor-only features.** Code tied to one maker's toolkit or driver extensions is what gets stranded.
- **Keep source as well as binaries.** Source can be rebuilt for processors that do not exist yet.
- **Do not rely on exact floating-point results.** Different chips round differently, so correctness is defined by tolerance or behaviour tests.
- **Archive the environment with the work**: the operating-system image, an emulator that runs it today, and the specifications of the standards used.

The practical test is one run on a plain processor with software rendering and no graphics card. The reference tool's checks run exactly that way, so a work that passes a check has passed this test.

### Making a host replaceable

Nothing about a living or server-based work should exist only in the machine that runs it.

- **Use a portable runtime** that runs on a plain processor and on more than one make of graphics card.
- **Store weights in an open, documented format** with a checksum, and keep the runtime's source.
- **Package the whole software stack.** A container or disk image holds the pinned versions, and a plain-text install guide sits beside it for the day the image will not start.
- **Keep state off the machine**, on a volume that is snapshotted to the three storage routes.
- **Specify capabilities, not models.** The documents say how much memory and what response speed the work needs, never which graphics card.
- **Bind nothing to the hardware.** Identity keys, domains, wallets and licences are held separately.

A host with vendor-specific acceleration, such as a current Apple-silicon machine, is a sound place to run a work and a poor thing to depend on. Use a runtime that takes the acceleration when it is present and falls back to the plain processor when it is not. Turn off automatic system updates on the host and record the exact version.

### The move drill

Once a year the work is brought up on a different machine, from the package and the latest snapshot, and its behaviour tests are run. One run uses the processor only, and one uses a machine from a different vendor. The first drill is best done in the week the work is set up, while its hidden dependencies are still remembered.

The risk cannot be removed for work that depends on novel hardware such as a particular headset, sensor or AI accelerator. For those the fallback is spare devices and a thorough record of the experience.

## Spatial and XR work

Spatial work is the hardest class because it depends on an engine, a device and often a platform's map of the world, all proprietary and all short-lived. Tate's [Preserving Immersive Media](https://www.tate.org.uk/about-us/projects/preserving-immersive-media) project names the same risks: specialist hardware, closed interlinked software, and reliance on continued industry support.

### Measures

| Risk | Measure |
| --- | --- |
| Engine version lock | Keep the full project source, the exact engine installer, and a built binary for each target device. Check the engine licence allows archiving. |
| Proprietary asset formats | Export every asset to an open interchange format as well as the native one. |
| Device runtime | Build against open standards such as OpenXR where possible, as Tate's project notes. |
| Hardware obsolescence | Keep at least two working devices per target for any work graded P3. Plan for a later port. |
| Platform anchors and cloud maps | Store real-world coordinates, orientation and scale, with survey photos or a scan of the site. Never rely on a platform's anchor identifiers alone. |
| Store-only distribution | Keep installable builds outside any app store. |
| Shared persistent worlds | Snapshot server state and document the protocol. The class D rules apply as well. |

### Document the experience

A spatial work cannot be judged from its files. The package holds fixed-camera and first-person video, a recording of typical interaction, a floor plan, and a written account of what a visitor does and feels. Tate's project treats this experiential record as part of preservation.

### What the score must say

The score states which of these are essential: scale, sense of presence, movement method, spatial sound, the presence of other people, and the specific site. A geolocated work says whether it may ever be shown elsewhere.

The ceiling for this class is P3 today. P4 needs a restore drill on replacement hardware, which nobody can yet promise.
