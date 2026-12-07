// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {ERC721} from "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import {IERC165} from "@openzeppelin/contracts/utils/introspection/IERC165.sol";
import {IPersistentArtwork} from "./IPersistentArtwork.sol";

/// @title Reference implementation of the Persistent Artwork Token, draft 0.1
/// @notice Unaudited. Written to test the rules of the standard, not for production use.
contract PersistentArtwork is ERC721, IPersistentArtwork {
    uint64 public constant STEP_IN_PERIOD = 180 days;
    uint64 public constant DORMANCY_PERIOD = 1095 days;
    uint64 public constant MAX_GRADE_VALIDITY = 366 days;
    bytes4 private constant ERC4906_ID = 0x49064906;

    /// ERC-4906: asks marketplaces to re-read a token's metadata.
    event MetadataUpdate(uint256 _tokenId);

    error NotAllowed();
    error UnknownToken();
    error ZeroValue();
    error RolesMustDiffer();
    error GradeNotEarned(string reason);
    error BadValidity();
    error UnknownVersion();
    error AlreadyApproved();
    error TooEarly();
    error NotSalvaged();

    struct Record {
        bytes32 genesis;
        address artist;
        address custodian;
        address successor;
        address trustees;
        bytes32 licenceDigest;
        string licenceUri;
        string metadataUri;
        uint64 heartbeat;
        uint64 passedCheck;
        uint8 grade;
        uint64 gradeValidUntil;
        uint256 current;
    }

    address public immutable minter;
    uint256 public totalMinted;

    mapping(uint256 => Record) private _records;
    mapping(uint256 => Route[]) private _routes;
    mapping(uint256 => Version[]) private _versions;
    mapping(uint256 => mapping(address => bool)) private _verifiers;

    constructor(string memory name_, string memory symbol_) ERC721(name_, symbol_) {
        minter = msg.sender;
    }

    // ------------------------------------------------------------- minting

    /// @param licenceDigest zero for a salvaged work with no licence yet
    function mint(
        address to,
        bytes32 genesis,
        address artist,
        address custodian,
        address successor,
        address trustees,
        bytes32 licenceDigest,
        string calldata licenceUri,
        string calldata metadataUri
    ) external returns (uint256 tokenId) {
        if (msg.sender != minter) revert NotAllowed();
        if (genesis == bytes32(0) || artist == address(0) || custodian == address(0) || trustees == address(0)) revert ZeroValue();
        if (custodian == trustees || successor == trustees || successor == custodian) revert RolesMustDiffer();
        tokenId = ++totalMinted;
        Record storage r = _records[tokenId];
        r.genesis = genesis;
        r.artist = artist;
        r.custodian = custodian;
        r.successor = successor;
        r.trustees = trustees;
        r.licenceDigest = licenceDigest;
        r.licenceUri = licenceUri;
        r.metadataUri = metadataUri;
        r.heartbeat = uint64(block.timestamp);
        _safeMint(to, tokenId);
        emit GenesisAnchored(tokenId, genesis, artist, custodian, licenceDigest == bytes32(0));
    }

    // --------------------------------------------------------------- views

    function _rec(uint256 tokenId) private view returns (Record storage r) {
        r = _records[tokenId];
        if (r.genesis == bytes32(0)) revert UnknownToken();
    }

    function digestAlgorithm() external pure returns (string memory) { return "sha2-256"; }
    function genesisDigest(uint256 tokenId) external view returns (bytes32) { return _rec(tokenId).genesis; }
    function artistOf(uint256 tokenId) external view returns (address) { return _rec(tokenId).artist; }
    function custodianOf(uint256 tokenId) external view returns (address) { return _rec(tokenId).custodian; }
    function successorOf(uint256 tokenId) external view returns (address) { return _rec(tokenId).successor; }
    function trusteesOf(uint256 tokenId) external view returns (address) { return _rec(tokenId).trustees; }
    function isVerifier(uint256 tokenId, address who) external view returns (bool) { return _verifiers[tokenId][who]; }
    function isSalvaged(uint256 tokenId) public view returns (bool) { return _rec(tokenId).licenceDigest == bytes32(0); }
    function lastHeartbeat(uint256 tokenId) external view returns (uint64) { return _rec(tokenId).heartbeat; }
    function lastPassedCheck(uint256 tokenId) external view returns (uint64) { return _rec(tokenId).passedCheck; }
    function routesOf(uint256 tokenId) external view returns (Route[] memory) { _rec(tokenId); return _routes[tokenId]; }
    function versionCount(uint256 tokenId) external view returns (uint256) { _rec(tokenId); return _versions[tokenId].length; }

    function licenceOf(uint256 tokenId) external view returns (bytes32 digest, string memory uri) {
        Record storage r = _rec(tokenId);
        return (r.licenceDigest, r.licenceUri);
    }

    function versionOf(uint256 tokenId, uint256 versionId) external view returns (Version memory) {
        _rec(tokenId);
        if (versionId == 0 || versionId > _versions[tokenId].length) revert UnknownVersion();
        return _versions[tokenId][versionId - 1];
    }

    function currentVersion(uint256 tokenId) external view returns (uint256 versionId, bytes32 digest) {
        Record storage r = _rec(tokenId);
        if (r.current == 0) return (0, r.genesis);
        return (r.current, _versions[tokenId][r.current - 1].digest);
    }

    function isDormant(uint256 tokenId) public view returns (bool) {
        return block.timestamp > uint256(_rec(tokenId).heartbeat) + DORMANCY_PERIOD;
    }

    function gradeOf(uint256 tokenId) external view returns (uint8 grade, uint64 validUntil) {
        Record storage r = _rec(tokenId);
        grade = r.grade;
        validUntil = r.gradeValidUntil;
        if ((block.timestamp > validUntil || isDormant(tokenId)) && grade > 2) grade = 2;
    }

    function mayConserve(uint256 tokenId, address who) external view returns (bool) {
        Record storage r = _rec(tokenId);
        if (who == r.custodian || who == r.successor) return true;
        return r.licenceDigest != bytes32(0) && isDormant(tokenId);
    }

    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        return _rec(tokenId).metadataUri;
    }

    function supportsInterface(bytes4 id) public view override(ERC721, IERC165) returns (bool) {
        return id == type(IPersistentArtwork).interfaceId || id == ERC4906_ID || super.supportsInterface(id);
    }

    // ------------------------------------------------------------- actions

    function recordRoute(uint256 tokenId, RouteKind kind, string calldata uri) external {
        Record storage r = _rec(tokenId);
        if (msg.sender != r.custodian) revert NotAllowed();
        if (bytes(uri).length == 0) revert ZeroValue();
        _routes[tokenId].push(Route(kind, uint64(block.timestamp), uri));
        emit RouteRecorded(tokenId, kind, uri);
    }

    function recordCheck(uint256 tokenId, bool passed, bytes32 reportDigest) external {
        Record storage r = _rec(tokenId);
        bool steward = msg.sender == r.custodian || msg.sender == r.successor;
        if (!steward && !_verifiers[tokenId][msg.sender]) revert NotAllowed();
        if (reportDigest == bytes32(0)) revert ZeroValue();
        if (steward) r.heartbeat = uint64(block.timestamp);
        if (passed) r.passedCheck = uint64(block.timestamp);
        emit CheckRecorded(tokenId, passed, reportDigest, msg.sender);
    }

    function attestGrade(uint256 tokenId, uint8 grade, uint64 validUntil, bytes32 evidenceDigest) external {
        Record storage r = _rec(tokenId);
        if (grade > 4) revert GradeNotEarned("no such grade");
        if (grade == 4 ? msg.sender != r.trustees : msg.sender != r.custodian) revert NotAllowed();
        if (validUntil <= block.timestamp || validUntil > block.timestamp + MAX_GRADE_VALIDITY) revert BadValidity();
        if (grade >= 2 && r.licenceDigest == bytes32(0)) revert GradeNotEarned("salvaged: no licence");
        if (grade >= 1 && _routes[tokenId].length < 2) revert GradeNotEarned("two routes");
        if (grade >= 2 && !_hasAllRouteKinds(tokenId)) revert GradeNotEarned("three route kinds");
        if (grade >= 3 && (r.passedCheck == 0 || block.timestamp > uint256(r.passedCheck) + MAX_GRADE_VALIDITY)) {
            revert GradeNotEarned("passing check in the last year");
        }
        r.grade = grade;
        r.gradeValidUntil = validUntil;
        emit GradeAttested(tokenId, grade, validUntil, evidenceDigest, msg.sender);
    }

    function _hasAllRouteKinds(uint256 tokenId) private view returns (bool) {
        Route[] storage rs = _routes[tokenId];
        bool a; bool b; bool c;
        for (uint256 i = 0; i < rs.length; i++) {
            if (rs[i].kind == RouteKind.PublicNetwork) a = true;
            else if (rs[i].kind == RouteKind.Archive) b = true;
            else c = true;
        }
        return a && b && c;
    }

    function proposeVersion(uint256 tokenId, bytes32 digest, Tier tier, string calldata uri) external returns (uint256 versionId) {
        Record storage r = _rec(tokenId);
        if (msg.sender != r.custodian) revert NotAllowed();
        if (digest == bytes32(0)) revert ZeroValue();
        if (tier == Tier.Routine) revert NotAllowed();
        _versions[tokenId].push(Version(digest, tier, msg.sender, address(0), uint64(block.timestamp), 0, uri));
        versionId = _versions[tokenId].length;
        emit VersionProposed(tokenId, versionId, digest, tier, msg.sender);
    }

    function approveVersion(uint256 tokenId, uint256 versionId) external {
        Record storage r = _rec(tokenId);
        if (versionId == 0 || versionId > _versions[tokenId].length) revert UnknownVersion();
        Version storage v = _versions[tokenId][versionId - 1];
        if (v.approvedBy != address(0)) revert AlreadyApproved();
        bool allowed = msg.sender == r.trustees || (v.tier == Tier.AccessWithoutAlteration && msg.sender == r.artist);
        if (!allowed) revert NotAllowed();
        if (msg.sender == v.proposedBy) revert RolesMustDiffer();
        v.approvedBy = msg.sender;
        v.approvedAt = uint64(block.timestamp);
        r.current = versionId;
        emit VersionApproved(tokenId, versionId, msg.sender);
        emit MetadataUpdate(tokenId);
    }

    function stepIn(uint256 tokenId) external {
        Record storage r = _rec(tokenId);
        if (msg.sender != r.successor) revert NotAllowed();
        if (block.timestamp <= uint256(r.heartbeat) + STEP_IN_PERIOD) revert TooEarly();
        emit CustodianChanged(tokenId, r.custodian, msg.sender, true);
        r.custodian = msg.sender;
        r.successor = address(0);
        r.heartbeat = uint64(block.timestamp);
        _verifiers[tokenId][msg.sender] = false;
    }

    function setCustodian(uint256 tokenId, address custodian) external {
        Record storage r = _rec(tokenId);
        if (msg.sender != r.trustees) revert NotAllowed();
        if (custodian == address(0)) revert ZeroValue();
        if (custodian == r.trustees || _verifiers[tokenId][custodian]) revert RolesMustDiffer();
        emit CustodianChanged(tokenId, r.custodian, custodian, false);
        r.custodian = custodian;
        if (r.successor == custodian) r.successor = address(0);
        r.heartbeat = uint64(block.timestamp);
    }

    function setSuccessor(uint256 tokenId, address successor) external {
        Record storage r = _rec(tokenId);
        if (msg.sender != r.trustees) revert NotAllowed();
        if (successor == r.custodian || successor == r.trustees) revert RolesMustDiffer();
        r.successor = successor;
        emit SuccessorChanged(tokenId, successor);
    }

    function setVerifier(uint256 tokenId, address verifier, bool allowed) external {
        Record storage r = _rec(tokenId);
        if (msg.sender != r.trustees) revert NotAllowed();
        if (allowed && (verifier == r.custodian || verifier == r.trustees)) revert RolesMustDiffer();
        _verifiers[tokenId][verifier] = allowed;
        emit VerifierChanged(tokenId, verifier, allowed);
    }

    function optIn(uint256 tokenId, bytes32 licenceDigest, string calldata licenceUri) external {
        Record storage r = _rec(tokenId);
        if (msg.sender != r.artist) revert NotAllowed();
        if (r.licenceDigest != bytes32(0)) revert NotSalvaged();
        if (licenceDigest == bytes32(0)) revert ZeroValue();
        r.licenceDigest = licenceDigest;
        r.licenceUri = licenceUri;
        emit ArtistOptedIn(tokenId, licenceDigest, licenceUri);
    }
}
