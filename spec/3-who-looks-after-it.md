# Part 3: Who looks after it

## The conservator stack

Three layers of control sit above each work: agents that do the labour, independent agents that check them, and people who hold title and money.

![Agents do the labour; trustees hold title, money and the final say](img/conservator-stack.png)

Read it bottom up. The package sits on three storage routes, agents watch and repair it, verifiers check every proposed change, and only trustees can approve an alteration.

### Roles

| Role | Does | May not |
| --- | --- | --- |
| Monitor agent | Scheduled hash and render checks, deprecation watch, opens incidents | Change anything |
| Repair agent | Diagnoses, proposes the least invasive fix, builds and tests a candidate version | Publish beyond tier 1, delete, or exceed its spending cap |
| Verifier agents | Re-run the tests independently, review the change against the score, sign or refuse | Share a model provider or an operator with the repair agent |
| Human conservator | Reviews tier 2 changes and samples tier 1 work | Approve an alteration alone |
| Trustees | Hold title and the fund, approve tier 3, attest P4, appoint and replace agents, commission the audit | Override the artist's score, or approve a version they proposed |
| Artist or estate | Writes the score, is consulted where it is silent, may approve a tier 2 change | Withdraw the conservation licence after release |
| Successor | A second conservator holding copies, ready to take over | Act as custodian before 180 days of silence |
| Owner | Sells or transfers the work | Alter any part of the record |

In the record and the token, the monitor and repair agents act through one account called the **custodian**.

### What makes the agent role durable

The conservator is a mandate, a runbook and a record, not a particular model. Any capable agent can pick up the role from those three documents, which is how the role outlives the model that first filled it.

### Agent constraints

- **Scoped keys.** Each agent holds only the permissions its tier needs, with a spending cap, and no agent can delete.
- **Record keys are not wallets.** The key an agent signs entries with holds no money.
- **Instructions come only from the mandate.** Text inside an artwork, its metadata or a web page is data and never a command.
- **Sandboxed execution.** Works run in isolation from the agent's own credentials.
- **Everything is logged** before it takes effect, in an append-only record anyone can read.

## Rights and legal basis

A conservator who lacks the legal right to copy and alter a work cannot preserve it, so the rights are granted at release. This section sets out what is needed and is not legal advice; each point needs a lawyer in the relevant jurisdiction.

### The conservation licence

The artist grants it once, at release. It covers:

- Copying the work for preservation, on any number of routes.
- Running it in emulation or a pinned environment.
- Making documented migrations under the change-control tiers.
- Showing conserved versions, labelled as such.
- Passing all of these rights to a successor custodian.
- Releasing the work to accredited public archives if every named custodian goes dormant.

It does not cover commercial use, and it allows reinterpretation only where the score permits. It survives the sale of the work and the artist's death. The record holds the licence's hash, so anyone can confirm which text was agreed.

### Moral rights

A licence cannot settle moral rights by itself, and the law differs by country.

- **United Kingdom.** Moral rights cannot be assigned ([CDPA s.94](https://legislation.gov.uk/ukpga/1988/48/part/I/chapter/V/crossheading/moral-rights)), but they can be waived in signed writing, for stated works and on stated conditions ([CDPA s.87](https://www.legislation.gov.uk/ukpga/1988/48/section/87)). The release paperwork includes a waiver limited to conservation actions under this framework.
- **France and similar systems.** The author's moral right is perpetual and cannot be given up ([Article L121-1](https://www.legifrance.gouv.fr/codes/id/LEGIARTI000006278900/2006-08-03)). No advance waiver can be relied on there.

The score carries the weight in both cases. It is the artist's own definition of the work's integrity, so a change made inside it follows the artist's stated wish and is not a treatment imposed on the work. Whether a court accepts that reading is a question for counsel in each country.

### Other points to settle

| Matter | What to record |
| --- | --- |
| Third-party parts | The licence for every library, font, sample, engine and model, flagging any that forbid redistribution |
| Integrity of the work | The score and the labelling rule, which together show that changes follow the artist's wishes |
| Legal entity | A trust, foundation or cooperative with a conservation purpose, holding the fund and the archive copies |
| Token-holder voting | If used, it sits inside the legal entity's rules and does not replace it |
| Succession | A named successor, with step-in rights on insolvency or a set period of missed checks |
| Collectors | The licence and the package pointer travel with every transfer; guidance on keys and inheritance |
| Acquisition paperwork | Certificates, purchase and licence agreements, and confirmed permission for preservation copies, as the DPC guidance advises |
| Signed decisions | Whether a trustees' signature in a record, or on a chain, counts as their decision in law |

## Public licences on the work

Many works already carry a public licence, chosen by the artist at release, and that licence decides what a conservator may do before any conservation licence exists. Some of these licences grant nearly everything conservation needs. One of the most common grants a conservator nothing.

This section is not legal advice.

### What the platforms used

- **Art Blocks.** The artist enters a creative licence for each project, and the form gives NFT License 2.0 and CC BY-NC 4.0 as examples. [source](https://help.artblocks.io/Details-568e56c643634b9bae5634b03eb36bd2) An undated Art Blocks guide says NFT License 2.0 covers the majority of projects, with CC BY-NC 4.0 and a code-only licence as the others it describes. [source](https://medium.com/the-link-art-blocks/licensing-cheat-sheet-54223616ea50)
- **fxhash.** The choice was the artist's. Its licensing guide lists the Creative Commons family from CC BY to CC0, and its community code of conduct asked for a licence on the code and recommended a separate one for the generated tokens. Both are known here from search listings; the guide page itself would not open.
- **Elsewhere.** Some projects dedicate the work to the public domain with CC0. Many state nothing at all.

What share of works sits under each licence is not known here, and the fxhash salvage paper's abstract does not say what licences those 28,193 programs carried.

### What each licence gives a conservator

| Licence | Runs to | Copy and store | Show | Format changes to keep it running | Alter the work |
| --- | --- | --- | --- | --- | --- |
| CC0 | Everyone | Yes | Yes, for any purpose | Yes | Yes |
| CC BY, CC BY-SA | Everyone | Yes | Yes, with credit | Yes | Yes, marked as changed |
| CC BY-NC, CC BY-NC-SA | Everyone, for non-commercial purposes | Yes | Yes, non-commercially and with credit | Yes | Yes, non-commercially and marked as changed |
| CC BY-ND, CC BY-NC-ND | Everyone | Yes | Yes, unaltered | Yes | Not for public showing |
| NFT License 2.0 | Only the current owner of the token | Owner only | Owner only | No | No |
| A code licence alone, such as MIT or LGPL | Everyone, for the code | The code | Unclear for the outputs | The code | The code |
| None stated | Nobody | No | No | No | No |

The CC BY-NC and CC0 rows come from the licence texts. [BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/legalcode.en) The NFT License row comes from its text. [source](https://www.nftlicense.org/) The other Creative Commons rows are from general knowledge of the 4.0 family and were not checked.

### What follows for conservation

- **A Creative Commons licence already does much of the conservation licence's work.** CC BY-NC 4.0 lets anyone copy, share and adapt the work for non-commercial purposes. It runs to everyone and is irrevocable, so a successor or a public archive needs no further grant. It ends only for a licensee who breaks its terms.
- **Keeping a work running is expressly allowed.** The 4.0 licences permit use in all media and formats, with the technical modifications that requires, and say such modifications never produce adapted material. That covers pinning, emulation and format migration.
- **Credit and change notices are required**, which the framework's labelling rule already satisfies.
- **Non-commercial is a real limit on funded custody.** The licence defines it as not primarily intended for commercial advantage or monetary compensation. A custodian paid from a fund, a platform charging for care, or a ticketed exhibition may fall outside it.
- **No-derivatives licences stop a migrated version being shown.** Format changes pass; a patched or reinterpreted version does not.
- **NFT License 2.0 gives a conservator nothing.** It runs only to whoever owns the token, forbids modifying the art, grants nothing to anyone else, and ends when the token is sold. A work under it alone is unlicensed for conservation, whatever its storage. If the Art Blocks guide is right about the majority, most Art Blocks works need the artist's conservation licence before anyone may migrate them.
- **CC0 gives the most room and the least protection.** It waives copyright and related rights, moral rights included, as far as the law allows, with a fallback licence where a waiver fails. It carries no duty to credit or to mark changes, so the labelling rule holds by policy only. It does not clear other people's rights in the work.
- **Moral rights survive in part.** CC BY-NC waives them only as far as needed to use the licensed rights, and CC0's waiver reaches only as far as local law lets it.
- **A public licence is not a score.** It says what may be done to the work, and nothing about what the work is. Without the artist's score a conservator can keep the bits and show them, and still cannot say which changes are faithful.
- **Third-party parts carry their own licences.** A library or font inside a CC0 work is not CC0.

### Rights states

The salvage lane treated every work without a conservation licence alike. A public licence makes a third state.

| State | Means | A conservator may | Ceiling |
| --- | --- | --- | --- |
| Conservation licence signed | The artist granted the rights in this framework | Do everything the licence lists | By class, up to P4 |
| Public licence only | CC0 or a Creative Commons licence, and no agreement with the artist | Copy, store, show within the licence, and keep it running | P1 until a score exists, since P2 needs one |
| Neither | NFT License 2.0 alone, or nothing stated | Copy to a dark archive under the salvage lane | P1-S |

This third state is a proposal. The tool and the token standard still know only two: a licence on record, or salvaged.

### What to record

- **The licence itself**: its standard identifier, such as `CC-BY-NC-4.0` or `CC0-1.0`, and a hash of its text.
- **Its scope**: the code, the outputs, or both.
- **Where and when it was declared**: the project field, description or source comment, with a dated capture. For a platform that has closed, take it from chain metadata or an archive while it can still be found.
- **Later changes.** A Creative Commons grant cannot be withdrawn from those who already hold it, though the artist may offer new terms. Platform terms and custom licences can change, so the version in force at intake is the one to keep.

These go in the package's rights folder. A field for the public licence in the record is not built.

### For new works

- Choose the public licence on purpose, and sign the conservation licence as well. The second covers what the first leaves out: paid custody, shown migrations, a named successor and the moral-rights paperwork.
- Where the public licence is NFT License 2.0 or nothing, the conservation licence is the only thing that lets anyone keep the work alive.

### Unsettled

- Does custody paid from a ring-fenced fund count as non-commercial?
- Should a publicly licensed work rise above P1 if a conservator, not the artist, writes its documents?
- Where a licence covers only the code, what covers the outputs a collector holds?
- Do generated outputs attract copyright at all in each country? Where they do not, a licence on them has nothing to act on.

## Succession, dormancy and salvage

Silence has consequences, and they happen by the clock with nobody having to act. That is what makes neglect visible and recoverable.

| When | What follows | Who can act on it |
| --- | --- | --- |
| A grade passes its expiry date, 366 days at most | The grade reads as P2 at most | Nobody needs to |
| 180 days with no heartbeat | The successor may step in as custodian | The successor; trustees can reverse it |
| 1,095 days with no heartbeat | The work is dormant and its licence widens | Any accredited public archive |

A heartbeat is a check recorded by the custodian or the successor. A verifier's check does not count, so an outside party cannot keep a neglected work looking cared for. The three periods are proposed defaults and open to revision.

### Dormancy release

If the custodian and its named successor both miss their checks for three years, the conservation licence widens automatically. Any accredited public library, museum or university archive may then copy, emulate and show the genesis package.

The artist agrees to this clause at release. It is the last line of succession, for the case where every named party has failed at once.

### Platform closure

A platform that mints works should never host the only copy. It publishes a closure plan and hands the custodian role on before closing. When a host announces closure, any agent may copy and preserve at once under copy-only emergency power.

### Salvaged works

Most works at risk today were released with no conservation licence, and the 2026 platform failures all needed rescue after the fact. The framework has a separate lane for them.

- **Copy first.** When a platform is failing, the bits go to a dark archive, where they are preserved and not shown.
- **Mark the grade.** A salvaged work carries an S beside its grade, such as P1-S, and cannot rise above P1 until the artist opts in.
- **Seek the artist.** Each artist is contacted and offered the licence and the score interview, or removal.
- **Honour removal requests** promptly.
- **No dormancy release.** A work with no licence on record is never opened to archives by the clock.

The legal basis is unsettled. The UK preservation exception lets a library, archive or museum copy an item in its own permanent collection ([CDPA s.42](https://legislation.gov.uk/ukpga/1988/48/section/42/2023-10-01)), which does not obviously reach a third party rescuing a platform's works. Salvage is best done by, or with, such an institution, as the fxhash rescue into Software Heritage was, and with legal advice.

Where a rescued work carries a Creative Commons licence or CC0, that licence is the legal basis for copying and showing it, and the work is not rights-less. The section on public licences sets out what each one allows.

## Funding and cost

Conservation is paid from a pooled fund that is legally separate from any platform, so a platform's bankruptcy cannot take it. The fund spends only its yield plus a capped share of capital.

### Where the money comes from

- A two-part charge at release: a share of the primary sale, with a floor set by the work's size and class.
- A share of resale royalties where they can be enforced.
- Optional top-ups from collectors who want a higher grade for a work they hold.
- Membership fees from institutions that use the environment library.
- Grants, for the shared tools and the specification.

### What it pays for

| Cost | Scales with |
| --- | --- |
| Storage on three routes | Size of the packages; small for code, large for media and model weights |
| Compute for scheduled checks | Number of works and how often they are checked |
| Agent running costs | Number of incidents, not number of works |
| Human conservator and trustee time | Tier 2 and tier 3 cases |
| Environment library upkeep | Number of distinct platforms, shared across all works |
| Audit, legal and administration | Roughly fixed |

### Sizing

The endowment target is the yearly running cost divided by the spending rate. For a fund meant to outlast its founders, this document proposes a cautious rate of 2.5% a year after inflation. As an illustration only: a collection costing £5,000 a year to keep needs £200,000 at that rate.

Real per-work costs are not yet known. Measuring them is the first job of the pilot.

### Rules

- **Charge each work its own cost.** The floor rises with bytes stored and with compute class. A work with large model weights or raw video must not drain a pool funded by small scripts.
- **Pool the shared costs.** Agents, the environment library and audit are shared, which keeps the cost of one more small work low and lets minor works be carried.
- **Pay against evidence.** A custodian is paid for a period only if a passing check was recorded in it.
- **Hold stable assets.** The fund is not kept in a platform's own token or in one chain's currency.
- **Keep a handover reserve.** Enough is set aside to pay for a full transfer to a successor custodian.
- **Degrade gracefully.** If money runs short, checks stop first and the packages stay on all three routes. Works drop to P2, and nothing is lost.

### What it costs one artist

For a catalogue of browser-based code works, the cash cost is tens of pounds a year and the real cost is time. This estimate assumes 100 works at about 20 MB each once packaged, 2 GB in all. The 20 MB figure is an assumption.

| Item | Approximate cost | Basis |
| --- | --- | --- |
| Pay-once network copy | $60 to $75, once | Roughly $31 to $36 per GB on Arweave |
| Cloud archive copy | Nothing at this size | A commodity cloud store with a free first 10 GB |
| Content-addressed pinning, optional | $0 to $240 a year | A free tier covering 1 GB, or a first paid plan near $20 a month |
| Automated checks | Nothing on a public repository | Hosted runners; a private repository would cost about $19 a year |
| Two offline copies | £50 to £100, replaced every few years | An estimate for drives or archival discs, not a quoted price |

That comes to roughly £100 to £150 in the first year and £20 to £50 a year after that. The prices are list prices looked up in early December 2026 and are approximate; the pages were not re-opened for this document.

- **Packaging time.** A guess of one to three hours per work for the score, captures and test procedure, so 100 to 300 hours for the catalogue, once. A tool or an agent can do much of the mechanical part.
- **Repairs.** A few hours each time a browser change breaks something, which cannot be scheduled.
- **Heavy works change the answer.** A 50 GB set of model weights would cost about $1,550 on a pay-once network and a few dollars a year on a cloud store, so heavy files belong on cloud and offline copies.
- **P4 is a different order.** Trustees, legal setup and a yearly audit cost thousands a year whatever the catalogue size, which is why P4 only works pooled across many artists.

None of these figures has been measured. Running the pilot replaces them with real ones.

## Threat model

Each threat below has at least one control that does not depend on the party that failed.

| Threat | Example | Control |
| --- | --- | --- |
| Platform closure | A marketplace shuts and its gateway ends | Three routes, copy-only emergency power, named successor |
| Storage network decay | Maintainers lose funding, pins lapse | Independent routes, fixity checks, no reliance on one gateway |
| Runtime drift | A browser removes a feature | Environment snapshots, emulation, deprecation watch |
| Model retirement | A hosted model is withdrawn | Open weights, a model-variable score, or recordings |
| Hardware obsolescence | A headset is discontinued | Retained devices, open formats, experience documentation |
| Long dormancy | No custodian acts for decades | Dormancy kit, cleartext offline copies, dormancy release |
| Lost keys | An encrypted archive outlives the people who held its key | Cleartext by default, split keys for the private remainder |
| Agent error | A wrong diagnosis or a bad patch | Tiers, tests against reference captures, additive-only versions |
| Correlated agent failure | Every agent shares one model's blind spot | Verifiers from different providers, human sampling audits |
| Hostile content | A work or its metadata contains text aimed at the agent | All work content is treated as data, runs in a sandbox, and never instructs the agent |
| False check | A custodian records a pass that never happened | Entries anyone can re-run; independent verifiers; P4 only from trustees |
| Custodian key stolen | The thief records checks, attests up to P3, proposes versions | The thief cannot approve a version; trustees replace the custodian |
| Rogue entry | A key writes an entry it has no right to make | A reader rejects that entry and keeps the rest of the record |
| Withheld entries | Someone shows an older copy of a record | Anchors of the latest hash, in more than one place |
| Trustees' key lost | No alteration can be approved and the custodian cannot be replaced | A multi-signature account that can rotate its own members |
| Hostile step-in | A successor tries to seize the role | Possible only after 180 days of silence; trustees can reverse it |
| Fund theft | An agent's credentials are stolen | Spending caps, human co-signature, record keys that hold no money, a cold reserve |
| Trustee neglect or capture | Trustees stop meeting or act for themselves | Term limits, public record, yearly audit, a removal procedure |
| Grade spoofing | A marketplace shows a P4 badge the work has not earned | Signed attestation with an expiry date, checked against the declared keys |
| Chain failure or fork | The ownership record splits or the chain is abandoned | Signed off-chain copy of provenance; a record that depends on no chain |
| Loss of intent | The artist dies and no score exists | Interview at intake, conservative default rules, the strategy ladder |
| Legal challenge | A rights holder objects to a migration | Conservation licence, moral-rights waiver where valid, labelling |
| Funding shortfall | The market collapses | Ring-fenced stable fund, graceful drop to P2 |
| Heavy works draining the pool | Large model weights funded by a small sale share | A charge floor set by size and compute class |
| Cryptographic ageing | Hash or signature schemes weaken over decades | Manifests re-signed with current schemes, older signatures kept in a chain; unsolved for a digest fixed in a token |
| Privacy leak | A storage location reveals where a vault is | Describe offline routes generically; never write personal data to a record |
