// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {IERC165} from "@openzeppelin/contracts/utils/introspection/IERC165.sol";

/// @title Persistent Artwork Token, draft 0.1
/// @notice Anchors an artwork's persistence record: the hash of its genesis
///         package, where copies are kept, who cares for it, every approved
///         version, every check, and a grade that expires.
/// @dev    The token never stores or runs the work. Off-chain agents do the
///         work and report it here. Ownership transfers change nothing below.
interface IPersistentArtwork is IERC165 {
    /// Storage routes. A work needs one of each kind for grade 2 and above.
    enum RouteKind { PublicNetwork, Archive, Offline }

    /// Change-control tiers. Tier 1 (Routine) never creates a version.
    enum Tier { Routine, AccessWithoutAlteration, Alteration }

    struct Route {
        RouteKind kind;
        uint64 recordedAt;
        string uri;
    }

    struct Version {
        bytes32 digest;       // hash of the version package's manifest
        Tier tier;
        address proposedBy;
        address approvedBy;   // zero until approved
        uint64 proposedAt;
        uint64 approvedAt;
        string uri;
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

    // ---- identity: fixed at mint ----

    /// Hash of the genesis package's manifest. Never changes.
    function genesisDigest(uint256 tokenId) external view returns (bytes32);

    /// Name of the hash function used for every digest in this contract, e.g. "sha2-256".
    function digestAlgorithm() external view returns (string memory);

    function artistOf(uint256 tokenId) external view returns (address);

    /// Hash and location of the signed conservation licence. Zero digest while salvaged.
    function licenceOf(uint256 tokenId) external view returns (bytes32 digest, string memory uri);

    /// True for a work rescued without the artist's licence, until the artist opts in.
    function isSalvaged(uint256 tokenId) external view returns (bool);

    // ---- custody ----

    function custodianOf(uint256 tokenId) external view returns (address);
    function successorOf(uint256 tokenId) external view returns (address);
    function trusteesOf(uint256 tokenId) external view returns (address);
    function isVerifier(uint256 tokenId, address who) external view returns (bool);

    // ---- the record ----

    function routesOf(uint256 tokenId) external view returns (Route[] memory);

    /// Number of proposed versions. Version 0 is the genesis package.
    function versionCount(uint256 tokenId) external view returns (uint256);
    function versionOf(uint256 tokenId, uint256 versionId) external view returns (Version memory);

    /// The version a viewer should be shown: the last approved one, else genesis (0).
    function currentVersion(uint256 tokenId) external view returns (uint256 versionId, bytes32 digest);

    /// Time of the last check recorded by the custodian or successor.
    function lastHeartbeat(uint256 tokenId) external view returns (uint64);

    /// Time of the last passing check recorded by anyone allowed to record one.
    function lastPassedCheck(uint256 tokenId) external view returns (uint64);

    /// The grade in force now. Falls to at most 2 once validUntil has passed or the work is dormant.
    function gradeOf(uint256 tokenId) external view returns (uint8 grade, uint64 validUntil);

    /// True once no custodian or successor has recorded a check for the dormancy period.
    function isDormant(uint256 tokenId) external view returns (bool);

    /// Whether the record permits this address to copy and conserve the work.
    /// After dormancy release this is true for everyone; the licence text says who may rely on it.
    function mayConserve(uint256 tokenId, address who) external view returns (bool);

    // ---- actions ----

    function recordRoute(uint256 tokenId, RouteKind kind, string calldata uri) external;            // custodian
    function recordCheck(uint256 tokenId, bool passed, bytes32 reportDigest) external;              // custodian, successor, verifier
    function attestGrade(uint256 tokenId, uint8 grade, uint64 validUntil, bytes32 evidenceDigest) external; // custodian up to 3; trustees for 4
    function proposeVersion(uint256 tokenId, bytes32 digest, Tier tier, string calldata uri) external returns (uint256 versionId); // custodian
    function approveVersion(uint256 tokenId, uint256 versionId) external;                           // trustees; artist for tier 2
    function stepIn(uint256 tokenId) external;                                                      // successor, after missed heartbeats
    function setCustodian(uint256 tokenId, address custodian) external;                             // trustees
    function setSuccessor(uint256 tokenId, address successor) external;                             // trustees
    function setVerifier(uint256 tokenId, address verifier, bool allowed) external;                 // trustees
    function optIn(uint256 tokenId, bytes32 licenceDigest, string calldata licenceUri) external;    // artist, salvaged works only
}
