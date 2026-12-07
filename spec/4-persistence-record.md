# Part 4: The persistence record

## The record

The persistence record is the work's ledger made portable: one JSON file holding every signed entry about the work since its package was sealed. It names the token it belongs to, if there is one, and anyone can verify it with nothing but the file.

![The NFT stays standard; one signed record carries the rest](img/record.png)

The record names the token. The token's side of the link is optional and shown dashed: the minting wallet can sign it. The record's head hash is all that ever needs to be published elsewhere.

Three properties follow from this shape:

- **Standard NFTs are untouched.** Works already minted are covered, and so are works with no token.
- **The rules are checked by the reader.** Grades expire, a proposer cannot approve, and silence leads to step-in and release. A reader's software checks all of it from signatures and dates.
- **Anchoring is optional and plural.** Each anchor adds evidence and none is required.

### Parts of the file

The authority lies in the list of entries. The other fields are conveniences a reader can recompute.

| Part | Holds | Role |
| --- | --- | --- |
| `format` | The format name and version, `artwork-persistence-record/0.1` | Tells a reader how to parse the file |
| `title` | The work's title | Convenience |
| `genesis` | The hash function and the digest of the genesis package's manifest | The work's identity; every entry repeats it |
| `token` | The linked NFT's identifier, or nothing | Convenience copy of the latest link entry |
| `entries` | Every entry, in order | The authoritative history |
| `head` | The hash of the last entry | The one value that gets anchored |

### An entry

Each entry carries its sequence number, a timestamp, its type, the genesis digest, its data, the hash of the entry before it, its own hash, the signer's name and public key, and a signature over the hash.

This is a real entry from a test run on Illuminations, with the signature shortened:

```json
{
  "seq": 17,
  "ts": "2026-12-06T22:28:29Z",
  "type": "grade-attested",
  "genesis": "9283230a5cf62e15db79c648dc582709e21b962a10164b349205a6e8af81c62e",
  "data": { "grade": "P3", "valid_until": "2027-12-06T22:28:29Z" },
  "prev": "cb8fe1930c8304fdef7b001b32de4cb5ddcf1b3f2ca33d5779556efe2c506f5a",
  "hash": "0c7ba05140cf53ca090205ad19402cb274e78b69bdcb1b8c02f4e1330dc30dba",
  "signer": { "name": "Custodian-agent", "key": "ed25519:dfcd8a15...cebd4d83" },
  "sig": "1e07a8ea607b8d74...0fce14b80f"
}
```

### Entry types

| Type | Records |
| --- | --- |
| `sealed` | The genesis package was frozen; always the first entry |
| `parties-declared` | Which key holds which role, and the licence's hash |
| `token-linked` | The NFT this work belongs to, or a statement that there is none |
| `document-added` | A score, rights or other document finished after sealing |
| `route-recorded` | A copy exists on a storage route |
| `check` | A fixity and render check, with its result |
| `restore-drill`, `fire-drill` | A recovery test, or a deliberately injected failure |
| `grade-attested` | A grade and the date it stops being valid |
| `version-proposed`, `version-approved` | A change offered, and a change accepted |
| `anchored` | The head hash was published somewhere outside the record |

## Signatures and roles

Every entry is signed by the party that made it, and a reader accepts an entry only if that party had the right to make it. This does the job a contract's permission checks would do.

### Keys

Each role holds its own signing key. The reference tool uses Ed25519 keys. The signer's public key is part of what is hashed, and the signature is made over the entry's hash.

The first `parties-declared` entry must be signed by the artist's key and names the keys for custodian, successor, trustees and verifiers. Later declarations must be signed by the trustees.

### Who must sign what

| Entry | Must be signed by |
| --- | --- |
| `parties-declared` | The artist for the first; the trustees after that |
| `token-linked` | The artist |
| `route-recorded`, `version-proposed`, `restore-drill`, `anchored` | The custodian |
| `check` | The custodian or successor, which counts as a heartbeat; or a verifier, which does not |
| `grade-attested` | The custodian up to P3; the trustees for P4. Validity of 366 days at most |
| `version-approved` | The trustees; the artist for a Tier 2 change; never the proposer |

`document-added` entries are not yet checked against a role in this draft.

### Rejected entries

An entry signed by a key with no right to make it is rejected and ignored, and the rest of the record stays valid. One rogue entry must not be able to destroy a work's history.

This matters because the writing tool cannot be trusted to police itself. In testing, a custodian key wrote a P4 grade and approved its own Tier 3 version. The tool wrote both entries, and the verifier rejected both.

A broken hash chain, a bad signature or a different genesis digest is another matter. Any of those makes the whole record invalid.

### Record keys are not wallets

The keys here sign records and hold no money. That keeps a conservator agent's key away from anything valuable. A wallet signature can be attached where a link to a token needs proving.

## Linking a record to a standard NFT

The record points at the token, and the token does not have to change. That is what lets this cover works minted years ago on any platform.

### Naming the token

The record identifies a token with a CAIP-19 asset identifier, a chain-neutral format that carries the chain, the token standard, the contract and the token id in one string. [source](https://standards.chainagnostic.org/CAIPs/caip-19)

```text
eip155:1/erc721:0xCONTRACT/TOKENID
```

Leaving off the token id names a whole collection, which suits a generative project where one work has many tokens.

### From record to token

A `token-linked` entry signed by the artist's record key states the link. On its own, that proves only that whoever holds the record key claims the token.

### From token to record

Four ways to prove the link from the token's side, strongest practical option first:

| Method | How | Works for existing tokens? |
| --- | --- | --- |
| Wallet signature | The wallet that minted the token signs a fixed sentence naming the genesis digest and the token. The signature is stored in the link entry. | Yes, at no cost |
| On-chain anchor from the minter | The minting address publishes the genesis digest and head through the anchor contract. | Yes, for one small transaction |
| Metadata pointer | The token's metadata gains a `persistence` key with the genesis digest and where the record is kept. | Only where metadata can still be changed |
| Platform statement | The platform that issued the token publishes the link. | Yes, if the platform still exists |

The tool prints the exact sentence for the wallet to sign and stores the signature. It does not yet verify wallet signatures itself.

### No token

A work with no token records that fact in the same entry type, with a reason. Its genesis digest is its identifier, and everything else works unchanged.

### What a sale changes

Nothing. The record names the token, not the owner. If the token is burned or its chain is abandoned, the record and the work still stand.

## Where the record lives and is anchored

Storing and anchoring are different acts. The whole record is stored with the package on the three storage routes. Anchoring publishes only the head hash, somewhere the custodian cannot later edit.

| Place | What is published | What it proves | Cost and limits |
| --- | --- | --- | --- |
| Nowhere | Nothing | Internal consistency and signatures | Free. A holder could show an older copy and nobody would know |
| An EVM chain, through the anchor contract | Genesis digest and head | That address published that head at that block time | One small transaction; 68,972 gas in a local test |
| An attestation service | The same, as an attestation | The same, in a shared registry on many chains | [Ethereum Attestation Service](https://cdn.jsdelivr.net/npm/@ethereum-attestation-service/eas-contracts@1.9.0/README.md) is one |
| Bitcoin, through OpenTimestamps | A hash of the head | The head existed before a given time | Free through public calendar servers. It proves time, not who sent it. [source](https://opentimestamps.org/) |
| The token's metadata | Genesis digest and record location | The link from token to record | Only where metadata can be set |
| The full token standard | The whole record | Everything, enforced by contract | The highest cost; new mints only |
| A library, archive or museum | The record file | An independent copy with a deposit date | Depends on the institution |
| A printed or offline copy | The head hash and date | Evidence for the dormancy kit | Manual |

### Separately or together

- **Per work or in batches.** The anchor contract takes one work or many in a single transaction. A whole collection could also be reduced to one combined hash and anchored once; that is not built.
- **In several places at once.** Anchors are independent, so a record can be on a chain, timestamped on Bitcoin and deposited in an archive. Two unrelated anchors are better than one strong one.
- **Now or later.** A record with no anchors can gain them at any time. Each anchor protects the history up to the moment it was made.

### When to anchor

Anchor after each grade attestation and each version approval, and at least once a year. Record each anchor in the ledger, so a reader knows where to look.

## Verifying a record

A reader needs only the record file. The package and any anchors add further checks if they are to hand.

1. **Recompute the chain.** Hash every entry, confirm each one names the hash of the entry before it, and confirm the head is the last hash.
2. **Verify each signature** against the public key in the entry.
3. **Check the identity.** Every entry must cite the same genesis digest. With a copy of the package, hash its manifest and compare.
4. **Apply the roles.** Read the declared parties, then reject any entry not signed by a key entitled to make it.
5. **Work out what is in force.** Take the newest accepted grade and drop it to P2 at most if its date has passed. Find the current version. Count the days since the last heartbeat: over 180 the successor may step in, and over 1,095 the work is dormant.
6. **Compare with anchors.** Fetch the head hash from each anchor and confirm the record contains it. A record that lacks an anchored head is an older copy or a different history.
7. **Check the token link**, by the wallet signature or the token's metadata, if the work has a token.

```bash
python3 conservator.py record-verify work.record.json
python3 conservator.py record-verify work.record.json --bag path/to/genesis
python3 conservator.py record-verify work.record.json --anchored-head 0x9772...d0bf
python3 conservator.py record-verify work.record.json --at 2028-01-01T00:00:00Z
```

There are two outcomes. A record is **invalid** if its chain, a signature or its genesis digest fails. Otherwise it is **valid**, possibly with rejected entries and warnings listed.

## What a record cannot do alone

A record keeps every rule of this framework and gives up automatic enforcement. Whether that trade is acceptable depends on how much the readers of a record can be relied on to check it.

| Limit | What it means | Mitigation |
| --- | --- | --- |
| No automatic enforcement | A bad entry is written and only rejected when someone verifies | A shared, open verifier; anchors |
| No single canonical copy | A holder can withhold the latest entries. In testing, a record with its last three entries removed still verified alone | Anchors: the same record failed once checked against its anchored head |
| No trusted time | Timestamps between anchors are the signer's own claim | Frequent anchors bound each entry in time |
| No visibility on marketplaces | A marketplace shows a standard NFT with no sign of its record | A metadata pointer where possible; platform support |
| Keys held by people | People must keep signing keys safe for decades | Trustees can redeclare parties; the artist's key remains a weak point |
| Succession is a conclusion, not an event | Step-in and release are things a reader works out, not state changes | The licence text gives them legal effect |

The second row matters most. Without at least one anchor, a record proves what was signed but cannot prove that nothing later was left out.
