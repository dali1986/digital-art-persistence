# Part 6: Practice, proof and roadmap

## Verification checklists

Each row says what to do and what evidence shows it was done. Where the evidence is "in the record", the same fact sits on the token when the token standard is used.

### Making and packaging

| Part | Best practice | What proves it |
| --- | --- | --- |
| Authoring | Make the work self-contained and repeatable from a seed. Use no network calls and only long-established platform features. Keep a path that runs with no graphics card. | Intake reports no outside requests and a repeatable render |
| Genesis package | One BagIt bag holding the release, readable source, every dependency, captures, test procedure, replay harness, score, dormancy kit, rights and provenance. Finish every document before sealing. | The genesis digest in the record equals the manifest hash |
| Score | Write it with the artist while they are available. State what must stay, what may change, the ranked strategies, the tolerance, and the role of randomness and time. | The score is inside the sealed package or added as a signed addendum |
| Reference captures | Fixed seed, virtual clock, network blocked. Capture after loading has finished and across enough frames to show the work moving. Look at the frames before sealing. | Two renders at intake match |
| Dormancy kit | A plain-language account of the algorithm and formats, a minimal build, high-resolution captures, and instructions that assume no network. | The kit's files are listed in the manifest |

### Keeping

| Part | Best practice | What proves it |
| --- | --- | --- |
| Storage | Three routes with different operators and technologies. Offline copies in cleartext on two kinds of media. Content addresses, never gateway links. | Three kinds of route in the record |
| Checks | Fixity monthly. Render test on each browser release and each quarter, with a named metric and threshold. | A passing check in the record within the last year |
| Drills | A restore drill per route each year, and a fire drill that injects a failure to prove the monitor sees it. | Drill entries in the record |
| Record | Append-only, hash-chained, signed and public. One entry per action. | The chain and signatures verify |
| Anchors | Publish the head hash after each grade and each approval, and at least yearly, in two unrelated places. | The record contains every anchored head |

### People and agents

| Part | Best practice | What proves it |
| --- | --- | --- |
| Conservator agent | Works from a written mandate and runbook, with scoped keys. Treats everything inside a work as data. Never approves its own proposal. Can be replaced. | Proposer and approver differ on every version |
| Verifiers | At least two, on different model providers and operators, re-running checks independently. | Verifier keys differ from the custodian's and their checks appear in the record |
| Trustees | Named people on a multi-signature account. They approve alterations, replace custodians and commission a yearly audit. | Tier 3 approvals are signed only by the trustees |
| Succession | A successor holding copies and ready to act. Step-in after 180 silent days, dormancy release after three years. | A successor is declared in the record |
| Platforms | Mint only sealed works. Never host the only copy. Put the metadata pointer in at mint. Publish a closure plan and hand the custodian role on before closing. | Routes include a host the platform does not run |
| Collectors | Keep a copy of the package and the record. Read the grade's expiry date before buying. Plan who inherits the keys. | The grade and its expiry are readable from the record |
| Institutions | Accept packages and records as deposits, act as trustees or as the archive route, and lead any salvage. | A deposit date for the record file |

### Money and law

| Part | Best practice | What proves it |
| --- | --- | --- |
| Funding | A two-part charge at release, ring-fenced and held in stable assets. Pay custodians only against passing checks. Keep a reserve for handover. | Payments follow check entries |
| Rights | A signed conservation licence and moral-rights paperwork before release. Every third-party licence listed. The dormancy clause agreed. | A licence digest in the record |
| Salvaged works | Copy first and show nothing. Seek the artist. Honour removal requests. Work with a library, archive or museum. | No licence on record, and the S mark, until the artist opts in |

### Harder classes of work

| Part | Best practice | What proves it |
| --- | --- | --- |
| AI-dependent works | Open weights stored with the work, pinned settings, behaviour tests in place of frame matching, and scheduled state snapshots. The artist decides whether the model is fixed or replaceable. | Weights and tests are listed in the package |
| Server-dependent works | Put the server's code and data in the package and prove it can be re-hosted. Record any service that cannot be. | A restore drill that brings the server up elsewhere |
| Spatial works | Engine source and installer, assets in open formats, real-world coordinates, spare devices, and a record of the experience. | A device inventory and experience record in the package |
| Hardware | Depend on published specifications, not on one device. Run a move drill to a second machine each year, including one run with no graphics card. | Move-drill entries in the record |

## Reference implementation

Three things were built and run: a conservator tool, a minimal anchor contract and a reference token contract. Every result below was run, not assumed. None of it is audited or deployed.

### The conservator tool, version 0.3

One Python file plus a replay harness, for browser-based works. It needs no graphics card.

| Step | Command | What happens |
| --- | --- | --- |
| Take in a work | `intake` | Copies the work, lists outside dependencies, renders it twice offline with a fixed seed and virtual clock, saves reference frames |
| Freeze it | `seal` | Writes a BagIt bag, the genesis package, and starts the ledger |
| Finish documents later | `document-add` | Adds a finished score or rights document as an addendum, with a ledger entry |
| Record a copy | `route` | Notes that a copy exists on a storage route |
| Check it | `check` | Re-hashes every file, re-renders, compares with the reference frames; writes an incident report on failure |
| Prove recovery | `drill` | Rebuilds from a copy of the package alone and checks it |
| Test the monitor | `check --inject` | Simulates a browser dropping a feature, to prove a failure is caught |
| Propose and approve a fix | `version-new`, `version-test`, `version-seal`, `version-approve` | Builds a new version beside the original, never over it; a different party approves |
| Sign | `keygen`, `--key`, `--as` | Makes a key per role; every entry a command writes is signed |
| Declare roles | `parties` | Records which key holds which role, and the licence's hash |
| Link a token | `link-token` | Points the record at a standard NFT, or states there is none |
| Grade | `attest` | Writes a signed grade with an expiry date, at the level the ledger supports |
| Export and verify | `record`, `record-verify` | Writes the portable record; verifies one with no store and no network |
| Note an anchor | `anchored` | Records where the head hash was published |
| Write token metadata | `anchor` | Writes the `persistence` manifest and the values a token stores |
| Report | `status`, `ledger-verify` | Grade evidence per work, and a check that the ledger is intact |

It comes with a mandate, a runbook and a prompt, so any agent, human or AI, can take the conservator role from the documents alone.

### Trial on real works

Version 0.1 was run on 3 December 2026 against works from the ralgo.art site repository, on a two-core Linux machine with Chrome 158 and software graphics.

| Work | Files | Outside dependencies | Seconds per frame | Repeatable | Check |
| --- | --- | --- | --- | --- | --- |
| The Dreaming Fire | 25 | 0 | 0.15 | Yes | Pass |
| What the Water Kept | 35 | 0 | 0.38 | Yes | Pass |
| Illuminations | 13 | 0 | 0.12 | Yes | Pass |
| The Machine Tapestry | 14 | 3, Google Fonts | 0.01 | Yes | Pass |
| Temper | 16 | 0 | 0.72 | Yes, after its loading screen | Pass |
| Sage | 15 | 5: a library from a CDN, Google Fonts, its own API | 0.01 | Not applicable | Not sealed |

Repeatable means two offline renders with the same seed and virtual clock matched pixel for pixel at every captured frame.

- **Fire drill, no WebGL 2:** The Dreaming Fire still passed. It falls back cleanly.
- **Fire drill, no WebGL:** The Dreaming Fire failed and the monitor caught it, naming the console error.
- **Damaged file:** one byte appended to a script in a scratch copy was reported as damaged bits.
- **Edited ledger:** changing one word in a scratch ledger was reported as a broken chain.
- **Restore drill:** Illuminations rebuilt and passed from a copy of its package alone.
- **Version flow:** a Machine Tapestry version with the font links removed was tested, sealed as a Tier 3 proposal, approved by a named person, and became the version that checks test. The genesis package was untouched.

The trial also said things about the works. The Machine Tapestry needs its fonts bundled to be self-contained. Sage is server-dependent and only its page shell rendered offline. Chromatic Turbulence cost about 6 seconds a frame on software graphics and was left out.

Every trial work shows grade P0. No storage routes are recorded and the five documents are still templates; the packages were sealed that way on purpose, to test the tool. Frames were captured at low resolution on software graphics, so a pass shows the work runs and is stable, not how it looks on a real display.

### The record, end to end

The record was tested on a scratch copy of Illuminations with freshly made test keys, a placeholder token and placeholder storage locations.

| Scenario | Result |
| --- | --- |
| Full signed lifecycle: parties, token link, five documents, three routes, check, drill, grade, anchor | Record valid; grade P3 in force; package matches the genesis digest |
| One storage location edited in the file | Invalid: hash chain broken at that entry |
| Last three entries withheld | Valid when read alone; invalid against the anchored head |
| Judged at 1 January 2028 | Grade lapsed to P2; warning that the successor may step in |
| Judged at 1 June 2030 | Dormant; open to public archives because a licence is on record |
| Custodian key attests P4 | Entry rejected; grade stays P3 |
| Custodian key approves its own Tier 3 version | Entry rejected; current version stays the genesis package |
| Trustees then approve the same version | Accepted; current version becomes v001 |
| The documented commands run on a second work, What the Water Kept | Record valid; package matches the genesis digest |

### The contracts

Both were compiled with Solidity 0.8.28 and tested with Hardhat on a local chain: 20 tests, all passing.

| Contract | Size | Tests | What the tests cover |
| --- | --- | --- | --- |
| `PersistenceAnchor` | 861 bytes | 4 | Anchoring, batches, separate senders, refusal of zero values |
| `PersistentArtwork`, on OpenZeppelin's ERC-721 version 5 | 12,989 bytes, against a limit of 24,576 | 16 | Every token rule except 3 and 6, which hold by construction |

The token tests cover: mint and interface declaration; refusal of a zero digest or overlapping roles; a sale leaving the record untouched; only the custodian recording routes; each grade refused until supported; expiry limits and lapse to grade 2; the proposer unable to approve; the artist approving Tier 2; step-in only after 180 days; dormancy after 1,095 days; a verifier's check not counting as a heartbeat; a salvaged work held at grade 1; and trustees replacing the custodian.

Two scripts joined the contracts to real output. One minted a test token from the genesis digest the tool produced for The Dreaming Fire, and the digest read back matched. The other anchored the Illuminations record's head and read it back; that used 68,972 gas.

### Not built

- Uploading to storage routes, and publishing anchors. The tool records both and performs neither.
- Verification of wallet signatures on a token link.
- A role check on `document-added` entries.
- Key rotation for the artist, and replacement of trustees in the token.
- A second, independent verifier. Until one exists, the rules are whatever this one program says they are.
- Control of Web Workers, audio time, CSS animations and video in the replay harness.
- The on-chain fund, a registry for existing tokens, bindings for ERC-1155 or non-EVM chains, and re-anchoring under a new hash function.
- A tested scheduled run. A workflow file for monthly checks exists and has not been run.

## Adoption path

The framework starts with one catalogue and earns its way to a standard through three gates. Timings are proposals to be tested, not commitments.

![Four phases take the framework from one catalogue to a shared standard](img/roadmap.png)

Each phase widens who depends on the framework, and each gate is evidence that the previous phase worked. The token standard belongs to the Platform phase at the earliest; the record is enough for the pilot.

In words, for copies of this document that drop the drawing: Pilot, months 0 to 3, one catalogue, gated on 20 works at P3 and one restore drill. Platform, months 3 to 12, packaging at release with a sale share to the fund, gated on the fund covering ten years of running cost. Network, years 2 to 3, a second custodian and independent verifiers, gated on a restore passing from each route alone. Standard, from year 3, grades in use by museums and insurers.

### The pilot in detail

1. Choose about twenty browser-based generative works in classes B and C.
2. Build a genesis package for each, including the artist's score and reference captures.
3. Place each package on three routes, and record them.
4. Run a monthly fixity check and a render check on each new browser release, and publish the record.
5. Break something on purpose, such as a pinned dependency, and confirm the monitor catches it.
6. Rebuild three works from one route alone.
7. Anchor each record's head once, in two unrelated places.
8. Record the real cost per work per year, by size and class.

The pilot needs no fund, no trustees and no new legal entity. It needs one artist's catalogue and a few weeks of engineering, and it produces the cost figures every later phase depends on.

### Where the pilot stands

The tool exists and five works are packaged, at P0. A fire drill and one restore drill, from a copy of a package, have been run on trial copies. What remains is the work only the artist can do, the scores and documents, followed by real storage routes, signing keys, anchors and the other fifteen works.

## Open questions

### Cost and funding

- What does a work in each class actually cost to keep for a year?
- What spending rate can a conservation fund sustain, and should the 2.5% proposed here be lower still?
- Is an on-chain fund worth its risk compared with an off-chain trust that pays custodians directly?

### Law

- Which legal form suits a conservation trust for digital work in the UK and elsewhere?
- Which statutory exceptions, if any, cover salvage copying in each country?
- Does a trustees' signature in a record, or an approval on a chain, count as their decision in law, and where?
- Who decides which archives may rely on a dormancy release?

Four further legal questions, on non-commercial terms, licence scope and copyright in generated outputs, are listed under Unsettled in the section on public licences in Part 3.

### The record and its verifier

- **Who keeps the verifier?** The rules live in software. Who maintains the reference verifier, and who writes the second one?
- **Exact byte format.** An entry's hash depends on exactly how its JSON is written out. The draft uses sorted keys and compact separators; a published canonical form should replace that.
- **The artist's key.** If it is lost, who can link a token or make a first declaration? If it is stolen, how is it revoked?
- **Which anchors count.** Should a grade of P3 or above require an anchor, and of what kind?
- **Wallet proofs.** Which signature schemes should be accepted for each chain, and should the verifier check them or leave that to chain tools?
- **Names in the record.** Signer names are public and permanent. Should the record carry roles only?

### The token

- **Existing tokens.** Is a registry form of the token still worth defining, now that a record with anchors covers works already minted?
- **Trustees.** How are trustees replaced without giving anyone the power to capture a work?
- **Hash ageing.** How can a second digest be added decades later without weakening the promise that the first never changes?
- **Periods.** Should 180, 366 and 1,095 days be fixed by the standard or chosen per work?
- **Where claims live.** Should checks and grades sit in the token or in a shared attestation service?
- **Other chains.** Which non-EVM platforms matter enough to write a binding for?

### The field

- Will model providers license retired models for conservation?
- Who audits the auditors once several custodians exist?
- How does a buyer of a standard NFT learn that a record exists, and how should a signed grade be shown on a marketplace listing so buyers notice it?

## Sources

Pages opened while the three source documents were written, between 2 and 6 December 2026. They were not re-opened for this document.

### Practice and events

- [Tate, Software-based Art Preservation project](https://www.tate.org.uk/about-us/projects/software-based-art-preservation)
- [Tate, Preserving Immersive Media project](https://www.tate.org.uk/about-us/projects/preserving-immersive-media)
- [Digital Preservation Coalition, Preserving Digital Art guidance note, Patrícia Falcão, 2024](https://www.dpconline.org/docs/dpc-technology-watch-publications/technology-watch-guidance-notes/3167-preserving-digital-art/file)
- [Rhizome, Artifacts and Infrastructure](https://almanac.rhizome.org/pages/artifacts-infrastructure)
- [Variable Media Questionnaire](https://variablemediaquestionnaire.net/)
- [Art Blocks, Preserving Generative Art On-Chain](https://artblocks.io/onchain)
- [Regina Harsanyi, Blockchain Storage is Not Preservation (WAC Lab write-up)](https://medium.com/@wac-lab/blockchain-storage-is-not-preservation-how-to-conserve-on-chain-art-for-the-long-term-b3074458c4a8)
- [TRANSFER Data Trust at Gray Area](https://grayarea.org/initiative/transfer-data-trust/)
- [ZKM Net Art Extinction Timeline, Foundation shutdown entry](https://extinction.zkm.de/events/foundation-app-shutdown)
- [Baudry, Bezklynska and Monperrus, fx(hash): Salvaging The Source Code of 28k Generative Artworks, 2026](https://arxiv.org/abs/2611.29604)
- [Decrypt, Nifty Gateway shutdown](https://decrypt.co/355934/influential-nft-platform-nifty-gateway-shut-down-february)
- [Cointelegraph, Shipyard winds down IPFS work](https://cointelegraph.com/news/shipyard-winds-down-ipfs-protocol-labs-funding)
- [COPTR registry entry for Arweave](https://coptr.digipres.org/Arweave)
- [Anthropic, Commitments on model deprecation and preservation](https://www.anthropic.com/research/deprecation-commitments)
- [NDSA Levels of Digital Preservation](https://www.ndsa.org/publications/levels-of-digital-preservation/)

### Law

- [Copyright, Designs and Patents Act 1988, s.87, consent and waiver of rights](https://www.legislation.gov.uk/ukpga/1988/48/section/87)
- [Copyright, Designs and Patents Act 1988, ss.94 and 95, moral rights](https://legislation.gov.uk/ukpga/1988/48/part/I/chapter/V/crossheading/moral-rights)
- [Copyright, Designs and Patents Act 1988, s.42, replacement copies of works](https://legislation.gov.uk/ukpga/1988/48/section/42/2023-10-01)
- [Code de la propriété intellectuelle, Article L121-1](https://www.legifrance.gouv.fr/codes/id/LEGIARTI000006278900/2006-08-03)

### Standards and services

- [ERC-4906: EIP-721 Metadata Update Extension](https://eips.ethereum.org/EIPS/eip-4906)
- [ERC-5218: NFT Rights Management](https://eips.ethereum.org/EIPS/eip-5218)
- [ERC-7160: ERC-721 Multi-Metadata Extension](https://eips.ethereum.org/EIPS/eip-7160)
- [ERC-8495: Token Metadata JSON Schema and Processing](https://eips.ethereum.org/EIPS/eip-8495)
- [CAIP-19: Asset Type and Asset ID Specification](https://standards.chainagnostic.org/CAIPs/caip-19)
- [OpenTimestamps](https://opentimestamps.org/)
- [Ethereum Attestation Service contracts, README](https://cdn.jsdelivr.net/npm/@ethereum-attestation-service/eas-contracts@1.9.0/README.md)

### Licences

Opened on 7 December 2026 for the section on public licences.

- [Creative Commons Attribution-NonCommercial 4.0, legal code](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en)
- [CC0 1.0 Universal, legal code](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en)
- [NFT License 2.0](https://www.nftlicense.org/)
- [Art Blocks, project details form](https://help.artblocks.io/Details-568e56c643634b9bae5634b03eb36bd2), from its search listing
- [Art Blocks, Licensing Cheat Sheet](https://medium.com/the-link-art-blocks/licensing-cheat-sheet-54223616ea50), undated
- [fxhash, Licensing your Project](https://fxhash.notion.site/Licensing-your-Project-733bb08d246349d790a139accdafe58e), from its search listing; the page would not open

### What is not sourced

- **This document's own proposals.** The grades, tiers, conservator stack, funding rules, record format, roles, periods, rejection rule and token standard are proposals made here, not existing standards. The dormancy kit, cleartext offline copies, two-part charge, 2.5% spending rate, three-year dormancy period, salvage lane and signed grade followed an outside review and are untested.
- **From general knowledge.** BagIt, the archival information-package model, OpenXR, WebAssembly, the SSIM and LPIPS metrics, W3C Verifiable Credentials, and the statuses of ERC-721, ERC-165, ERC-1155 and ERC-2981 were not checked. ERC-8432's draft status comes from a search listing.
- **Cost figures.** The prices under "What it costs one artist" are list prices looked up in early December 2026, without links kept. The hours are guesses.
- **From running the software.** The test results, the gas figure, the example entry and the Dreaming Fire manifest come from the conservator tool and the two contracts on a local test chain.
