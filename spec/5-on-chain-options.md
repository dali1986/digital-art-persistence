# Part 5: On-chain options

## Three levels of on-chain commitment

A chain is useful for two things here: fixing a moment in time, and refusing actions that break the rules. Neither is needed to keep a work alive, so both are optional.

| Concern | Record only | Record plus anchors | Persistent Artwork Token |
| --- | --- | --- | --- |
| The NFT | Any standard NFT, or none | Any standard NFT, or none | A new ERC-721 extension |
| Works already minted | Covered | Covered | Not covered; new mints only |
| Where the record lives | A signed file on the three routes | The same, with its head hash published | In the contract, with the full ledger off-chain |
| Who enforces the rules | A reader's verifier | A reader's verifier | The contract refuses bad actions |
| Withheld entries | Undetectable | Detectable against the anchor | Not possible |
| Time | The signer's claim | Bounded by each anchor | Block time |
| Cost per work | None | One small transaction now and then, or free through a timestamping service | Gas for every route, check and grade |
| Chain dependence | None | None; any chain, or several | One chain holds the record |
| Tested here | End to end in the tool | Anchor contract, 4 tests | Reference contract, 16 tests |

### How to choose

- **A work that already has a token, or has none:** the record plus anchors. It is the only level open to it.
- **A new work minted by an artist on an existing platform:** a standard NFT, the record, a pointer in the metadata at mint, and anchors.
- **A platform minting new works that wants the rules enforced and the grade visible on-chain:** the Persistent Artwork Token. The off-chain record and package are still kept.

### Moving up later

Nothing chosen at a lower level closes a door. A record's entries map one for one onto the token's fields: the genesis digest, the parties, the routes, the versions, the checks and the grades. A work can run on a record for years and be loaded into a token or a registry when there is a reason to.

## The anchor contract

For anyone who wants an on-chain anchor without a new token, this contract is the whole of it. It has no roles, holds no money and makes no judgement.

It has three functions. `anchor` publishes one head for one work, `anchorBatch` does the same for many works in one transaction, and `latest` reads back the newest head a given sender published. Its source is in the appendix.

### How it is meant to be read

- **Anyone may anchor anything.** An anchor means only what its sender's identity makes it mean. A reader looks up the anchor sent by the custodian's or the artist's known address and ignores the rest.
- **Each sender's anchors are kept apart**, so a stranger cannot overwrite the custodian's.
- **The subject is the genesis digest**, which works whether or not the work has a token.
- **History is in the events.** The contract stores only the newest head per sender; every earlier anchor remains in the chain's event log.

The deployed code is 861 bytes. One contract can serve every work and every custodian on a chain.

## The Persistent Artwork Token

A Persistent Artwork Token is an ordinary ownership token with the persistence record held inside it. The contract fixes the work's identity at mint and refuses any action that breaks the rules. This is draft 0.1.

The token cannot run, check or repair a work. Those stay with the conservator, and the token records what was done.

### Design goals

1. **Anchor, don't store.** The token holds hashes, pointers and decisions. The work's files live on ordinary storage and are verified against the token.
2. **Immutable identity.** The hash of the genesis package is fixed at mint and can never be changed by anyone.
3. **Additive history.** Versions, checks and custody changes are appended. Nothing is overwritten or removed.
4. **Grades that expire.** A grade is a signed claim with an end date, so a neglected work loses its badge without anyone acting.
5. **Separation of powers.** The party that proposes a change can never be the party that approves it.
6. **Succession built in.** A successor can step in after missed checks, and a dormancy release opens the work to public archives if everyone fails.
7. **Ownership untouched.** Selling or transferring the token changes none of this, and the owner cannot alter the record.
8. **Chain-neutral core.** The required fields and rules are defined in plain terms. The Solidity interface is one binding of them.

It does not judge artistic questions, replace off-chain copies, or define a marketplace, a royalty scheme or a sale mechanism.

### What goes on-chain and what stays off

The chain holds only what must be public, permanent and small. Everything else stays off-chain and is checked against it.

| Item | On-chain | Off-chain |
| --- | --- | --- |
| The work's files | The hash of the package manifest | The files, on three storage routes |
| Score and other documents | Covered by the genesis digest | Inside the package, or as signed addenda |
| Conservation licence | Digest and location | The signed document |
| Storage routes | Kind and location of each copy | The copies |
| Versions | Digest, tier, proposer, approver, times | The version packages |
| Checks | Pass or fail, report digest, who, when | The full report, rendered frames and diff images |
| Ledger | The digest of each reported entry | The whole ledger |
| Grade | Grade, expiry, who attested | The evidence behind it |
| Roles | Account addresses | The legal identity behind each account |
| Personal data | Never | Held by the custodian |

Small code-based works may also store their files on-chain. That is a storage route, recorded like any other.

### Fields

| Field | Holds | Set by | Can it change? |
| --- | --- | --- | --- |
| Genesis digest | Hash of the genesis package's manifest | Minter, at mint | Never |
| Digest algorithm | Name of the hash function, such as `sha2-256` | The contract | Never |
| Artist | The artist's account | Minter, at mint | Never |
| Licence | Digest and location of the conservation licence | Minter at mint, or the artist when opting in a salvaged work | Set once |
| Custodian | Account of the conservator | Mint, then trustees or step-in | Yes, logged |
| Successor | Account of the stand-by conservator | Mint, then trustees | Yes, logged |
| Trustees | Account of the people who approve alterations | Minter, at mint | Not in draft 0.1 |
| Verifiers | Accounts allowed to record independent checks | Trustees | Yes, logged |
| Routes | Kind, location and time of each copy | Custodian | Append only |
| Versions | Digest, tier, proposer, approver, times, location | Custodian proposes; trustees or artist approve | Append only |
| Current version | Which version a viewer should see | An approval | Only by approval |
| Heartbeat | Time of the last check by custodian or successor | Automatic | Automatic |
| Last passing check | Time of the last passing check by anyone allowed | Automatic | Automatic |
| Grade | 0 to 4, with an expiry time | Custodian up to 3; trustees for 4 | Replaced by a new attestation; lapses unaided |

A work minted with no licence is **salvaged**. The token shows that until the artist opts in.

### Accounts and permissions

| Role | Who it should be | May | May not |
| --- | --- | --- | --- |
| Owner | The collector holding the token | Sell or transfer it | Alter any part of the record |
| Artist | The creator's own account | Approve a Tier 2 change; opt in a salvaged work | Approve a Tier 3 change alone |
| Custodian | The conservator agent's operating account | Record routes and checks, attest grades up to 3, propose versions | Approve a version, attest grade 4, or double as trustees or verifier |
| Successor | A second conservator, ready to take over | Record checks; step in after 180 days of silence | Act as custodian before then |
| Verifier | An independent agent on a different provider | Record checks | Count as a heartbeat, or be the custodian |
| Trustees | A multi-signature account of named people | Approve versions, attest grade 4, replace the custodian, name successor and verifiers | Approve a version they proposed |
| Minter | The platform or the artist | Create tokens | Anything after mint |

## Token interface and rules

This is the binding for EVM chains, as an extension of ERC-721. Its ERC-165 identifier in draft 0.1 is `0x81f81e41`, and it will change whenever the interface does.

The interface has four groups of functions: identity fixed at mint, custody, the record, and the actions each role may take. Every change of state emits an event. The full interface is in the appendix.

Minting is left to each implementation, since platforms differ in how they sell. Whatever the mint function looks like, it must set the genesis digest, artist, custodian and trustees in the same transaction that creates the token.

### Rules

An implementation conforms only if it keeps every rule below. The reference contract implements all sixteen. Its tests exercise every rule except 3 and 6, which hold because the contract has no function that could break them.

**Identity**

1. The genesis digest must be non-zero, must be set at mint, and must never change. No function may alter it.
2. A transfer of ownership must not change any field of the record, and the owner gains no permission over it.
3. The contract must not be upgradeable and must have no administrator who can rewrite records.

**Roles**

4. Custodian, successor and trustees must be three different accounts.
5. A verifier must not be the custodian or the trustees.

**History**

6. Routes and versions are append-only.
7. Only the custodian may propose a version. A Tier 1 action must not create one.
8. A version must be approved by an account other than its proposer. Tier 3 needs the trustees. Tier 2 needs the trustees or the artist.
9. An approval moves the current-version pointer and must emit the ERC-4906 `MetadataUpdate` event. Version 0, the genesis package, stays readable.

**Grades**

10. A grade's expiry must be in the future and no more than 366 days away.
11. A grade is refused unless the record supports it. Grade 1 needs two recorded routes. Grade 2 needs all three kinds of route and a licence. Grade 3 needs a passing check in the last 366 days. Grade 4 can be attested only by the trustees.
12. Once a grade has expired, or the work is dormant, the token must report a grade no higher than 2.

**Custody and dormancy**

13. A check recorded by the custodian or successor is a heartbeat. A verifier's check is not.
14. The successor may step in only after 180 days without a heartbeat.
15. After 1,095 days without a heartbeat the work is dormant, and the token must report that anyone may conserve it, provided a licence exists.
16. A salvaged work cannot exceed grade 1 and is never released by dormancy. Only the artist can opt it in, and only once.

### Recommended

- The trustees' account should be a multi-signature account, so no single key can approve an alteration.
- A check's report digest should be the hash of its ledger entry, so the token and the ledger can be matched line by line.
- Locations should be content addresses.
- No personal data should be written to the token.

## Lifecycle

A work moves up one grade at a time as evidence is recorded, and moves down without anyone acting when the evidence goes stale. The same path holds whether the rules are enforced by a contract or checked by a reader of the record.

![A work climbs by evidence and falls back when care stops](img/lifecycle.png)

The top row is earned by the custodian and trustees. The bottom row happens by the clock alone, which is what makes neglect visible and recoverable.

In words, for copies of this document that drop the drawing: sealed; P1 with two routes; P2 with all three kinds of route and a licence; P3 with a passing check in the last year; P4 when trustees attest. An expired grade or a dormant work reads as P2 at most. After 180 silent days the successor may step in. After 1,095 silent days the work is dormant and open to archives if a licence exists.

## The persistence manifest

A token's metadata can carry a `persistence` object that tells a reader where everything is and how to check it. On a standard NFT the same object serves as the metadata pointer to the record. The conservator tool writes it with its `anchor` command.

An example, trimmed from the real output for The Dreaming Fire in the trial store, is in the appendix.

### Requirements

- `genesis.digest` must equal the digest on the token or in the record. A reader who finds a mismatch should trust the token or the record.
- `routes` should repeat the recorded routes, so the manifest is usable without a chain connection.
- `documents` lists the score, display specification, algorithm account, rights and provenance, each with its own hash.
- `test` names the procedure, the harness and the pass threshold, so anyone can re-run the check.
- The manifest itself is not immutable. It is regenerated when routes or versions change, and a Persistent Artwork Token emits `MetadataUpdate`.

## Optional extension: an on-chain fund

A fund contract can hold conservation money and pay the custodian only against evidence of work. This extension is specified here and has not been built or tested.

Its interface, in the appendix, has a deposit open to anyone, a rate the trustees set under a cap, and a claim for the custodian of record. Five rules govern it:

1. A claim pays only the custodian named on the token at the time of the claim.
2. A claim succeeds only if a passing check was recorded in the period being paid for.
3. One claim per period, at a rate the trustees set under a cap fixed at deployment.
4. Deposits can come from anyone: a share of the primary sale, a royalty receiver, or a collector's top-up.
5. The currency should be a stable asset, not the platform's own token.

An on-chain fund is a payment rail, not an endowment. It can release money on evidence, but it cannot invest the capital to earn the yield the fund's sizing relies on. Trustees may reasonably keep the endowment off-chain and send only each year's budget to the contract.

Holding money in a contract also adds a target for attack and may raise regulatory questions. Both need specialist review before any real use.

## Compatibility with existing standards

The record and the token reuse what already exists. Where an existing standard looked close, the table says why it was not adopted outright.

| Standard | Status | Relationship |
| --- | --- | --- |
| ERC-721 | Final | The base. Ownership and transfer are unchanged at every level. |
| ERC-165 | Final | Used by the token to declare its interface. |
| [ERC-4906](https://eips.ethereum.org/EIPS/eip-4906), metadata update | Final | Emitted by the token when the current version changes, so marketplaces re-read it. |
| [ERC-7160](https://eips.ethereum.org/EIPS/eip-7160), multi-metadata | Final | Lists several metadata locations and pins one. It records no proposer, approver or tier, so versions are kept in the record instead. The two can be offered together. |
| [ERC-5218](https://eips.ethereum.org/EIPS/eip-5218), rights management | Stagnant | Models a licence from creator to token owner, with sublicences. The conservation licence runs from the artist to conservators, so a digest and location are enough here. |
| ERC-8432, licence registry | Draft | A registry for content-addressed licence terms. Worth watching as a later home for the licence. |
| ERC-2981, royalties | Final | The royalty receiver can be the conservation fund. Marketplaces choose whether to honour royalties. |
| [ERC-8495](https://eips.ethereum.org/EIPS/eip-8495), metadata schema | Draft | The `persistence` object is an extra key in ordinary token metadata and should follow this schema's addressing advice. |
| [CAIP-19](https://standards.chainagnostic.org/CAIPs/caip-19), asset identifiers | Review | How a record names the token it belongs to, on any chain. |
| [Ethereum Attestation Service](https://cdn.jsdelivr.net/npm/@ethereum-attestation-service/eas-contracts@1.9.0/README.md) | Deployed protocol | A general home for signed claims on many EVM chains. Anchors, checks and grades could be mirrored there. |
| [OpenTimestamps](https://opentimestamps.org/) | Deployed service | Timestamps a hash on Bitcoin. One way to anchor a record at no cost. |
| ERC-1155 | Final | Editions could carry the same record per token id. No binding is written yet. |

The statuses of ERC-721, 165, 2981 and 1155 are given from general knowledge. ERC-8432's status comes from a search listing. The others were checked on the day of writing.

## Risks specific to the token

A chain can prove who said something and when. It cannot prove the statement was true. The general threat model in Part 3 applies; these points are particular to holding the record in a contract.

| Risk | What can happen | Safeguard |
| --- | --- | --- |
| Upgrade or admin abuse | Someone rewrites a record | Contracts must not be upgradeable and must have no administrator |
| Trustees' key lost | No alteration can be approved and the custodian cannot be replaced | A multi-signature account that can rotate its own members; draft 0.1 has no other remedy |
| Chain failure | The record becomes unreadable | The off-chain record and the package's provenance file hold the same facts |
| Hash ageing | The digest function weakens over decades | Unsolved in draft 0.1 |
| Dormancy misuse | Someone relies on release who should not | The contract reports release for every address; the licence text says who may act on it |
| One chain as a single point | The work's only record of care sits on one chain | Always keep the signed record off-chain as well |

The reference contract has not been audited. It should not hold anything of value until it has been.
