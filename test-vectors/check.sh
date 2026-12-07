#!/usr/bin/env bash
# Runs the reference verifier on every test vector and compares the outcome
# with what test-vectors/README.md says it must be.
set -u
cd "$(dirname "$0")/.."
V="python3 conservator/conservator.py record-verify"
AT="2026-12-07T00:00:00Z"
HEAD="97725b464a3884647131f38f02d72a51572d3e537e46be0556e60affe413d0bf"
fail=0

# check <label> <expected ok: true|false> <expected rejected count> <expected version> <args...>
check() {
  local label="$1" want_ok="$2" want_rej="$3" want_ver="$4"; shift 4
  local got
  got=$($V "$@" --at "$AT" --json 2>/dev/null | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(str(d["ok"]).lower(), len(d["rejected"]), d["state"].get("current_version"))')
  if [ "$got" = "$want_ok $want_rej $want_ver" ]; then
    echo "ok    $label"
  else
    echo "FAIL  $label: expected '$want_ok $want_rej $want_ver', got '$got'"
    fail=1
  fi
}

check "valid"                          true  0 genesis test-vectors/valid.record.json
check "tampered"                       false 0 genesis test-vectors/tampered.record.json
check "truncated, read alone"          true  0 genesis test-vectors/truncated.record.json
check "truncated, against the anchor"  false 0 genesis test-vectors/truncated.record.json --anchored-head "$HEAD"
check "rogue custodian"                true  2 genesis test-vectors/rogue-custodian.record.json
check "rogue, then trustees approve"   true  2 v001    test-vectors/rogue-then-approved.record.json

exit $fail
