---
name: accept-fix
description: Use when the user accepts or rejects a fix suggested by the fix-errors skill (e.g. "accept S1", "go with S2", "reject all", "clean up the worktrees"). Accept copies the table changes of .worktrees/S<n> to the main tree, reruns the pipeline there, checks the result is the one of the worktree, and removes all the worktrees of the case; reject only removes them. It does not commit.
---

# Accept fix

Finishes a case of the `fix-errors` skill: **accept** one scenario (`S1`, `S2`, ...) into the main tree, or
**reject** all. Either way, every worktree under `.worktrees/` is removed at the end, so the next case starts
clean. Accepting is the user's decision: run this only when the user picks a scenario or rejects.

## Accept S<n>

1. **Check.** The main tree has `git status -- DATA` clean, and the worktree is at the same commit
   (`git -C .worktrees/S<n> rev-parse HEAD` = `git rev-parse HEAD`). Otherwise stop and say why.
2. **Copy the hand-edited changes** (the tables of `2_Harmonisation` and the `ignore` flags of the warning tables):
   ```
   git -C .worktrees/S<n> diff HEAD --binary -- DATA/2_Harmonisation \
     'DATA/4_BuildHarmonisationTable/*_warning.tsv' 'DATA/5_EvaluateHarmonisedData/*_warning.tsv' | git apply
   ```
   Read `git diff --stat` in the main tree: only those files may have changed.
3. **Rerun** in the main tree, from step 4 (or from step 5 when only the `ignore` flags of step 5 changed), then
   5 and 7, each as `./SCRIPTS/<step>/run.sh DATA --env build`; check each exits with 0.
4. **Verify** the result is the one the user reviewed: the step outputs are the same as in the worktree.
   ```
   for f in DATA/4_BuildHarmonisationTable/harmonisationTable.tsv \
            DATA/5_EvaluateHarmonisedData/evaluatedHarmonisedKantaAgregatedTable.tsv; do
     cmp -s "$f" ".worktrees/S<n>/$f" && echo "same: $f" || echo "DIFFERS: $f"; done
   ```
   A difference means the main tree is not at the commit of the worktree or the code changed: stop and report it,
   keep the worktrees.
5. **Remove the worktrees** (below).
6. **Report:** the scenario accepted, the files changed, the reruns, and that the case report of `fix-errors` is
   the body of the commit. Do not commit: when the user asks, use the `commit` skill (give the GitHub issue, if
   any).

## Reject

Remove the worktrees (below). The main tree never changed.

## Remove the worktrees

Every worktree under `.worktrees/`, also those left from an earlier case (e.g. `.worktrees/A`, `.worktrees/B`):

1. List what each holds before removing it, so the report says what was discarded:
   `git -C .worktrees/<X> status --short -- DATA/2_Harmonisation` and its `HEAD`.
2. `git worktree remove --force .worktrees/<X>` for each, then `git worktree prune`, and delete
   `.worktrees/compare.html`.
3. Check `git worktree list` shows only the main tree.
