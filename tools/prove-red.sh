#!/usr/bin/env bash
# Prove that regression tests added/modified in a fix PR actually FAIL on the base commit
# before the fix (enforcing "No Test, No Merge" in CI and local `make release-gate`).
set -euo pipefail

BASE_REF="${1:-origin/main}"
shift || true

if ! git rev-parse --verify "${BASE_REF}" >/dev/null 2>&1; then
    echo "ERROR: Base ref '${BASE_REF}' not found." >&2
    exit 2
fi

if [ "$#" -gt 0 ]; then
    TEST_FILES=("$@")
else
    mapfile -t TEST_FILES < <(git diff --name-only "${BASE_REF}...HEAD" -- 'tests/test_*.py' | sort)
fi

if [ "${#TEST_FILES[@]}" -eq 0 ]; then
    echo "ERROR: No modified test files found under tests/test_*.py compared to ${BASE_REF}." >&2
    exit 1
fi

TMP_WT="$(mktemp -d "${TMPDIR:-/tmp}/neoretro-prove-red.XXXXXX")"
cleanup() {
    git worktree remove --force "${TMP_WT}" >/dev/null 2>&1 || rm -rf "${TMP_WT}"
}
trap cleanup EXIT

git worktree add --detach "${TMP_WT}" "${BASE_REF}" >/dev/null 2>&1

REPO_ROOT="$(git rev-parse --show-toplevel)"
for tf in "${TEST_FILES[@]}"; do
    if [ -f "${REPO_ROOT}/${tf}" ]; then
        mkdir -p "${TMP_WT}/$(dirname "${tf}")"
        cp "${REPO_ROOT}/${tf}" "${TMP_WT}/${tf}"
    fi
done

echo "Running ${#TEST_FILES[@]} test file(s) against base ${BASE_REF} (expecting RED)..."
set +e
(
    cd "${TMP_WT}"
    python3 -m unittest "${TEST_FILES[@]}" -v
)
RC=$?
set -e

if [ "${RC}" -eq 0 ]; then
    echo "ERROR: Regression tests PASSED on base ${BASE_REF}! Tests must fail before the fix." >&2
    exit 1
fi

echo "OK: Regression tests failed on base ${BASE_REF} (exit ${RC}), proving they catch the bug."
