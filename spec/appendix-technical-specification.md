# Appendix: technical specification

Source code, schemas and layouts for implementers. Nothing here is needed to follow the rest of the document.

## Package layout

A BagIt bag for the genesis package and a plain directory for the ledger. File names are illustrative.

```text
work-0042/
├── genesis/                    immutable; addressed by content hash
│   ├── bagit.txt
│   ├── bag-info.txt
│   ├── manifest-sha256.txt     every payload file and its hash
│   ├── tagmanifest-sha256.txt
│   ├── signature.txt           artist's signature over the manifests
│   └── data/
│       ├── source/             readable source and build steps
│       ├── release/            the build as released
│       ├── deps/               every library, font, shader, model
│       ├── environment/        versions verified on; container or image
│       ├── score/
│       │   ├── score.md        what must stay, what may change
│       │   └── display.md      display specification
│       ├── captures/           frames, video, audio at fixed seeds
│       ├── tests/
│       │   ├── procedure.json  launch, seeds, times, metric, threshold
│       │   └── replay/         recorded clock and data inputs, if used
│       ├── dormancy/
│       │   ├── README.txt      start here; assumes no network
│       │   ├── algorithm.md    prose and pseudocode
│       │   ├── formats/        specifications of the formats used
│       │   └── minimal/        smallest runnable build
│       ├── provenance/         contracts, tokens, transactions, metadata
│       └── rights/             licence, waivers, third-party licences
├── versions/                   later versions, each a bag of its own
├── addenda/                    documents finished after sealing
└── ledger/                     append-only; refers to the genesis hash
    ├── ledger.jsonl            hash-chained, signed entries
    └── incidents/              reports and diff images for every failure
```

## Anchor contract

```solidity
contract PersistenceAnchor {
    event Anchored(bytes32 indexed subject, bytes32 head, address indexed by, uint64 at);

    struct Anchor { bytes32 head; uint64 at; }
    mapping(bytes32 subject => mapping(address by => Anchor)) private _latest;

    error ZeroValue();
    error LengthMismatch();

    /// subject: the work's genesis digest.  head: the hash of its record's newest entry.
    function anchor(bytes32 subject, bytes32 head) public {
        if (subject == bytes32(0) || head == bytes32(0)) revert ZeroValue();
        _latest[subject][msg.sender] = Anchor(head, uint64(block.timestamp));
        emit Anchored(subject, head, msg.sender, uint64(block.timestamp));
    }

    function anchorBatch(bytes32[] calldata subjects, bytes32[] calldata heads) external {
        if (subjects.length != heads.length) revert LengthMismatch();
        for (uint256 i = 0; i < subjects.length; i++) anchor(subjects[i], heads[i]);
    }

    function latest(bytes32 subject, address by) external view returns (bytes32 head, uint64 at) {
        Anchor storage a = _latest[subject][by];
        return (a.head, a.at);
    }
}
```

## Token interface

Draft 0.1, ERC-165 identifier `0x81f81e41`.

```solidity
interface IPersistentArtwork is IERC165 {
    enum RouteKind { PublicNetwork, Archive, Offline }
    enum Tier { Routine, AccessWithoutAlteration, Alteration }

    struct Route { RouteKind kind; uint64 recordedAt; string uri; }
    struct Version {
        bytes32 digest; Tier tier;
        address proposedBy; address approvedBy;   // approvedBy is zero until approved
        uint64 proposedAt; uint64 approvedAt; string uri;
    }

    event GenesisAnchored(uint256 indexed tokenId, bytes32 genesisDigest, address indexed artist, address indexed custodian, bool salvaged);
    event RouteRecorded(uint256 indexed tokenId, RouteKind kind, string uri);
    event CheckRecorded(uint256 indexed tokenId, bool passed, bytes32 reportDigest, address indexed attester);
    event GradeAttested(uint256 indexed tokenId, uint8 grade, uint64 validUntil, bytes32 evidenceDigest, address indexed attester);
    event VersionProposed(uint256 indexed tokenId, uint256 indexed versionId, bytes32 digest, Tier tier, address indexed proposedBy);
    event VersionApproved(uint256 indexed tokenId, uint256 indexed versionId, address indexed approvedBy);
    event CustodianChanged(uint256 indexed tokenId, address indexed previous, address indexed next, bool steppedIn);
    event SuccessorChanged(uint256 indexed tokenId, address indexed successor);
    event VerifierChanged(uint256 indexed tokenId, address indexed verifier, bool allowed);
    event ArtistOptedIn(uint256 indexed tokenId, bytes32 licenceDigest, string licenceUri);

    // identity, fixed at mint
    function genesisDigest(uint256 tokenId) external view returns (bytes32);
    function digestAlgorithm() external view returns (string memory);
    function artistOf(uint256 tokenId) external view returns (address);
    function licenceOf(uint256 tokenId) external view returns (bytes32 digest, string memory uri);
    function isSalvaged(uint256 tokenId) external view returns (bool);

    // custody
    function custodianOf(uint256 tokenId) external view returns (address);
    function successorOf(uint256 tokenId) external view returns (address);
    function trusteesOf(uint256 tokenId) external view returns (address);
    function isVerifier(uint256 tokenId, address who) external view returns (bool);

    // the record
    function routesOf(uint256 tokenId) external view returns (Route[] memory);
    function versionCount(uint256 tokenId) external view returns (uint256);
    function versionOf(uint256 tokenId, uint256 versionId) external view returns (Version memory);
    function currentVersion(uint256 tokenId) external view returns (uint256 versionId, bytes32 digest);
    function lastHeartbeat(uint256 tokenId) external view returns (uint64);
    function lastPassedCheck(uint256 tokenId) external view returns (uint64);
    function gradeOf(uint256 tokenId) external view returns (uint8 grade, uint64 validUntil);
    function isDormant(uint256 tokenId) external view returns (bool);
    function mayConserve(uint256 tokenId, address who) external view returns (bool);

    // actions                                                                        caller
    function recordRoute(uint256 tokenId, RouteKind kind, string calldata uri) external;            // custodian
    function recordCheck(uint256 tokenId, bool passed, bytes32 reportDigest) external;              // custodian, successor, verifier
    function attestGrade(uint256 tokenId, uint8 grade, uint64 validUntil, bytes32 evidenceDigest) external; // custodian to 3; trustees for 4
    function proposeVersion(uint256 tokenId, bytes32 digest, Tier tier, string calldata uri) external returns (uint256 versionId); // custodian
    function approveVersion(uint256 tokenId, uint256 versionId) external;                           // trustees; artist for tier 2
    function stepIn(uint256 tokenId) external;                                                      // successor
    function setCustodian(uint256 tokenId, address custodian) external;                             // trustees
    function setSuccessor(uint256 tokenId, address successor) external;                             // trustees
    function setVerifier(uint256 tokenId, address verifier, bool allowed) external;                 // trustees
    function optIn(uint256 tokenId, bytes32 licenceDigest, string calldata licenceUri) external;    // artist
}
```

## Fund interface

Specified, not built.

```solidity
interface IPersistenceFund {
    event Deposited(uint256 indexed tokenId, address indexed from, uint256 amount);
    event Paid(uint256 indexed tokenId, address indexed custodian, uint256 amount, uint64 periodEnd);

    function asset() external view returns (address);                 // the currency held
    function balanceOf(uint256 tokenId) external view returns (uint256);
    function ratePerPeriod(uint256 tokenId) external view returns (uint256);
    function deposit(uint256 tokenId, uint256 amount) external;       // anyone
    function setRate(uint256 tokenId, uint256 amount) external;       // trustees, under a cap
    function claim(uint256 tokenId) external;                         // custodian of record
}
```

## Persistence manifest example

Trimmed from the real output for The Dreaming Fire in the trial store. It is honest about the trial: the work has no routes recorded and an unfinished score, so its grade is P0.

```json
{
  "name": "The Dreaming Fire",
  "persistence": {
    "standard": "PAT-0.1",
    "genesis": {
      "algorithm": "sha2-256",
      "digest": "0xdf6c8b465d76ad3ae50dc1d70ed3dd5e76ad7ba7d9546f018cb8136e9087a9b5",
      "packaging": "BagIt 1.0",
      "files": 25,
      "bytes": 696205
    },
    "current_version": { "id": 0, "digest": "0xdf6c8b46...9087a9b5" },
    "entry": "genesis/data/release/index.html",
    "work_class": "B",
    "outside_dependencies": [],
    "routes": [],
    "documents": {
      "score": { "path": "genesis/data/score/score.md", "sha256": "...", "finished": false }
    },
    "test": {
      "procedure": "genesis/data/tests/procedure.json",
      "harness": "genesis/data/tests/harness.js",
      "metric": { "ssim_min": 0.98, "changed_fraction_max": 0.02 }
    },
    "ledger": { "entries": 5, "head": "0xe0a9fdfb...10d82688" },
    "grade_evidence": { "grade": "P0", "missing": ["two recorded storage routes"] }
  }
}
```
