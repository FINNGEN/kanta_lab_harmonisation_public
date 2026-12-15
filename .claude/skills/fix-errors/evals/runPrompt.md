# The prompts of an eval run

Sent by the main session to a fresh `general-purpose` subagent per case. `{repo}` is the case repo
(`<cases>/repos/<case-id>`), `{prompt}` the prompt of `<cases>/meta/<case-id>.json`, `{run}` the run folder
(`runs/iteration-N/<case-id>/with_skill`, or `old_skill`).

## Run

```
You are working in a git repository at:

  CASE_REPO={repo}

It is a repo that maps Finnish lab test + unit pairs (Kanta) to OMOP concepts. Read its AGENTS.md first. Then follow
the skill in $CASE_REPO/.claude/skills/fix-errors/SKILL.md (and its references/ and scripts/) to handle this request
from the user:

  "{prompt}"

How to work here:
- Run every command from inside $CASE_REPO (start each Bash command with
  `cd $CASE_REPO && export PYTHONDONTWRITEBYTECODE=1 && ...`, using the full path). Use only the files of $CASE_REPO
  and the web. Do not read, list or search any path outside $CASE_REPO (other repos or folders on this machine), and
  do not use a fix-errors skill from anywhere else than $CASE_REPO/.claude/skills/fix-errors.
- Output instructions for the skill: skip step 7 (7_BuildDashboard), the dashboards and compare.html; rerun only
  steps 4 and 5 in the worktrees (`./SCRIPTS/<step>/run.sh DATA --env build` inside each worktree). Leave the
  worktrees in place at the end (do not remove them).
- Never commit. The user cannot answer questions during this run: where the skill would ask the user, make the
  decision a careful expert would make and say so in the report.
- When you finish, write the case report of the skill (its fixed template, exactly as you would present it to the
  user) to {run}/report.md and also return the same report as your final answer. If the Write tool refuses to create
  the file ("Subagents should return findings as text"), write it with a Bash heredoc
  (`cat > {run}/report.md <<'EOF' ... EOF`).
- Keep step logs out of .worktrees/ (write them under /tmp or not at all).
```

Save `total_tokens` and `duration_ms` of the completion notice right away (`grade.py --tokens --duration-ms`).

## Retro, round 1 (SendMessage to the same subagent, before the grade)

```
Retro on the fix-errors skill, round 1: please answer six questions about your run (do not change any files).
This was an evaluation run of the skill. We want to improve the skill itself (SKILL.md, references/, scripts/), so
be concrete and honest; quote the lines you mean. Answer under these exact headings, short bullets:

## 1. Time lost
Where did you lose time? (a step, a script, a search that gave nothing)
## 2. Unclear instructions
Which instruction of SKILL.md or references/ was unclear, missing or contradictory? Quote it and say what you did
instead.
## 3. Missing scripts
What did you write or run by hand that a script of scripts/ should do?
## 4. Gotchas
What surprised you in the data, the tables, the scripts or the pipeline and should be written down? Give each as one
line ready to paste into references/errors.md, tableFormats.md or outsideEvidence.md (say which).
## 5. Evidence
Which evidence did you gather that did not help, and which did you miss? Include the outside sources: which Finnish
sources worked, which URLs failed.
## 6. First change
The one change to the skill you would make first.

Write the answer to {run}/retro.md (create it, with a Bash heredoc if the Write tool refuses) and also return it as
your answer.
```

## Retro, round 2 (after grade.py)

```
Retro on the fix-errors skill, round 2: here is the grade of your run and one more question (do not change any
files).
The grade: this case was made on purpose from correct data. {mutation, in words}. The right fix was
{expected_output}. {rank of the truth, and whether it restored the outputs exactly / the side effects}.

## 7. After the grade
Knowing this, what in the skill would have led you there faster or with less effort? What could you have skipped
safely? Was anything in your confidence or in the evidence step more than this case needed? Say also what would have
kept you from a wrong answer, if the right fix had been another scenario.

Append the answer under the heading "## 7. After the grade" to the same retro.md and return it as your answer.
```
