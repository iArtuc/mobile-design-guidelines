# Deep review

For a release, a hand-over, or when someone asks for a deep or thorough review of an app or part of one. For a commit, diff or pull request, use the [thorough commit review](thorough-commit-review.md) instead. This one takes about seven times the tokens of a normal review. For everything else, use the normal steps in `SKILL.md`.

Three separate passes start from different places, one merge joins them, and a last check tries to prove the finished report wrong. Agree the scope first and give each pass the same one.

If you can start subagents, run the three passes at the same time, each in its own subagent, then the merge in a fresh one, then the last check in new ones. Give each subagent the scope, the path to this skill, the name of its pass, and a file or message to hand its findings back in. If you can't, do the passes one after another yourself. Finish and write down one pass before starting the next, and don't use its findings to skip anything.

## Every pass

1. Read `SKILL.md`, the reference files for the project, and all the code in scope. Follow what the screens call, down to storage and network code in the app itself.
2. Before looking for problems, write your ledger: one row for each starting point listed under your pass. Take the rows from the code with a search, not from memory.
3. Work through the ledger row by row. A row is done when you have followed it to its end and written *fine*, a finding, or *could not tell* with the reason.
4. Report anything else you notice, even if it belongs to another pass.
5. Hand back all findings in the report format from `SKILL.md`, small ones too, then the rows you did not finish. Don't shorten the list. The merge does that.

### Pass 1: what people see and reach

**Rows:** every route, sheet and dialog, and every shared component.

For each one:
- List the distinct states it can be drawn in. For each state, say what a person sees, and what a screen reader says.
- Check shared components where they are used, not only where they are defined. Does each use look, behave and read out as its caller intends?
- For each piece of text, take the longest and shortest real content, at normal and at the largest text size. What gets cut, wraps badly or overflows, and does that matter to the reader?
- Calculate the contrast of each foreground and background pair that carries meaning, text or not, in each theme.
- For each thing that changes by itself, ask how someone who isn't looking at that spot finds out.
- Find how someone discovers each action, and every way in and out.

### Pass 2: what is true

**Rows:** every input, every stored setting, every value shown, and every call that changes something.

For each one:
- Follow it in both directions: input, validation, conversion, storage, server, and back to the screen. At each step compare the set of values one side can produce with the set the other side accepts.
- Try at least one ordinary value, one empty, one at each edge, and one unusual but valid value a real person would have. When you can, run the real code on these values in a scratch file instead of judging by eye.
- When the same fact appears in more than one place, check that the places agree.
- Read each label, option and message as a promise. Does the code do exactly that, in every configuration the app supports?
- For each destructive or lasting action: does the person know what it affects, and can they get back?

### Pass 3: what happens over time

**Rows:** every request, timer, subscription, listener, stored or cached state, and every way the app is opened or returned to.

For each one:
- Write the start state, the event, the next state, and what the person sees at each point.
- Read the settings that control it, such as time limits, retries, refresh and cache, including the defaults of the library. Check that what is on screen fits how long the wait may be.
- Walk it again with the event arriving late, twice, out of order, never, or after the person has moved on.
- Walk it again with the app sent to the background, closed, or opened from outside in the middle.
- When something changes, list every other place that shows or uses it, and check each one hears about it.
- When something fails, say what work is lost, what is kept, and what the person can do next.

## The merge

1. Collect every finding from every pass. Number them so none gets lost.
2. Open the code for each one. Check that the starting condition can happen, that the code leads to the result, and that nothing else already handles it, such as a guard, another handler or a library default.
3. Drop a finding only when you can point to the line that contradicts it. That only one pass found it is not a reason. If the code supports it but it depends on how a library behaves, keep it and name what it depends on. Narrow a finding that claims too much.
4. Join findings only when one fix solves both. Keep every place, and every separate consequence for the user, in the joined finding.
5. If two passes disagree, settle it in the code.
6. Go through the numbered list once more. Each number must be in the report or have a reason for being dropped.
7. Write one report in the format from `SKILL.md`. Length is fine here; put the most serious first and keep each finding short. List what no pass could check.

## The last check

A finding can be wrong although its cited line is right: the line that disproves it is often somewhere else, or an exception got lost on the way. So check the finished report with fresh eyes.

1. Split the findings over fresh subagents, about 40 each. Give each one the report, its finding numbers and the scope, but not the notes from the passes. If you can't start subagents, do it yourself once the report is written.
2. For each finding, try to prove it wrong. Take every separate statement in it: what happens, when, where, how often and to whom. Look where a counterexample would be, not only at the cited line: other callers, the parent, a guard, a branch for another platform or build, the project settings. A number, or a word such as *every*, *never*, *only* or *always*, needs a search or a calculation.
3. Hand back one row per finding: its number, *stands* or the corrected text, and the file and line that decide it. Corrected text keeps every part that is true, and names the exception. Drop a finding only when nothing true is left.
4. Put the corrections in the report word for word, and fix the summary if it repeats a corrected claim. A finding without a row goes back to a checker.
