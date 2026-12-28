# Thorough review of a commit

For when someone asks for a thorough, careful or deep review of a commit, a diff or a pull request. It is the normal review done twice, separately, then merged. It takes about three times the tokens of one review. An ordinary request to review a commit gets the normal steps in `SKILL.md`, once. A whole app or a release gets the [deep review](deep-review.md).

1. **Two reviews.** Start two fresh subagents at the same time, with the same request: review the design of this change by following `SKILL.md` in this skill's folder. Give each one the app's folder, the change, the path to this skill, the user's limits (such as report only), and its own file outside the app, or a message, to hand its report back in. Call it a design review, not a thorough one, and tell them not to start other agents. Neither may see the other's report.
2. **One merge.** When both are done, start a third fresh subagent. Give it both full reports, the app's folder, the change, the user's limits and the section below.
3. **Hand over the merged report** as it is.

If you can't start subagents, do one normal review and say that the thorough one needs them.

## The merge

1. Collect every finding from both reports. Number them so none gets lost.
2. Open the code for each one. Check that the starting condition can happen, that the code leads to the result, and that nothing else already handles it, such as a guard, another handler or a library default.
3. Drop a finding only when you can point to the line that contradicts it. That only one report has it is not a reason. If the code supports it but it depends on how a library behaves, keep it and name what it depends on. Narrow a finding that claims too much.
4. Join findings only when one fix solves both. Keep every place, and every separate consequence for the user, in the joined finding.
5. If two reports disagree, settle it in the code.
6. Go through the numbered list once more. Each number must be in the report or have a reason for being dropped.
7. Write one report with these sections: `# Design review: <app or screen>`, two or three sentences of summary, a `Scope:` line, `## Findings` with `### Blocker`, `### Must`, `### Should` and `### Note` (number the findings straight through; title in bold, file and line, one line on why it matters, `Fix:`), `## Done well`, `## Needs a running app`. Start the title of a problem that was there before the change with "(older)". Leave out empty sections. Length is fine here; put the most serious first and keep each finding short. List what neither report could check.
