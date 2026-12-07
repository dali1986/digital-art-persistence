// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/// @title Persistence Anchor, draft 0.1
/// @notice Publishes the head hash of an artwork's persistence record, so the
///         record's history up to that point cannot be rewritten unnoticed.
/// @dev    Holds no roles, no money and no judgement. Anyone may anchor anything;
///         what an anchor means depends on who sent it. Unaudited.
contract PersistenceAnchor {
    event Anchored(bytes32 indexed subject, bytes32 head, address indexed by, uint64 at);

    struct Anchor {
        bytes32 head;
        uint64 at;
    }

    mapping(bytes32 subject => mapping(address by => Anchor)) private _latest;

    error ZeroValue();
    error LengthMismatch();

    /// @param subject the work's genesis digest (sha2-256 of its package manifest)
    /// @param head    the hash of the newest entry in its record
    function anchor(bytes32 subject, bytes32 head) public {
        if (subject == bytes32(0) || head == bytes32(0)) revert ZeroValue();
        _latest[subject][msg.sender] = Anchor(head, uint64(block.timestamp));
        emit Anchored(subject, head, msg.sender, uint64(block.timestamp));
    }

    /// Anchor many works in one transaction.
    function anchorBatch(bytes32[] calldata subjects, bytes32[] calldata heads) external {
        if (subjects.length != heads.length) revert LengthMismatch();
        for (uint256 i = 0; i < subjects.length; i++) anchor(subjects[i], heads[i]);
    }

    /// The newest head a given sender has anchored for a work.
    function latest(bytes32 subject, address by) external view returns (bytes32 head, uint64 at) {
        Anchor storage a = _latest[subject][by];
        return (a.head, a.at);
    }
}
