# The details

Benchmarks, limits, the scanner and the version history. For the short story, see the [README](../README.md).

## Benchmarks

Five open-source apps, December 2026. Each has a list of real problems, checked in the code and locked before any review ran. The score is how many **serious and medium** problems a review found.

| App | Known problems | Plain Claude, 3 reviews merged | Normal review, 3 merged | Deep review, average of 2 |
|---|---|---|---|---|
| React Native, new | 56 | 40 | 50 | **53** |
| Compose, new | 60 | 39.5 | 45.5 | **56.1** |
| Flutter, new | 86 | 63 | 66.3 | **81.9** |
| React Native, used for tuning | 75 | 43.5 | 63 | **72** |
| SwiftUI, used for tuning | 35 | 27.5 | 32.5 | **33.9** |

"New" apps were never used to improve the skill. Trust those most.

**Serious problems only**, the three new apps together: plain Claude 18.75 of 28, normal review 20, deep review 28 and 27.5.

**One review each**, on the two tuning apps:

| | Plain Claude | Normal review |
|---|---|---|
| React Native, 75 problems | 35.9 | **50.2** |
| SwiftUI, 35 problems | 23.4 | **30.1** |

**Wrong or exaggerated claims**, as a share of all findings:

| | Normal review, 3 merged | Deep review |
|---|---|---|
| New SwiftUI app | 2.8% and 2.8% | **1.8% and 1.2%** |
| New React Native app | 6.9% and 2.8% | **1.9% and 1.9%** |

Two separate checkers each time. Before the last check was added, the deep review failed this test (2.9% against 0.9% on the three new apps, one checker), which is why the check exists. Checkers differ in how strict they are, so compare only within a row.

**v0.6 against v0.4**, one normal review at a time, on four of these apps:

| | v0.4 | v0.6 |
|---|---|---|
| Serious and medium problems found, of 237 | 72% | 73% |
| All problems found, of 584 | 48% | 48% |
| Wrong or exaggerated claims | 5.6% | **2.5%** |

So v0.6 finds as much as v0.4, and made no more wrong claims: fewer in this test, on three apps out of four (on the fourth the share rose from 1.6% to 2.7%). Read that with care:

- Three or four reviews per version on each app, and one checker per app. Checkers differ in how strict they are.
- All four apps had been used in earlier tests.
- The reviews ran on two builds made before the release. The Compose and Flutter runs came before the last iOS and cross-platform rules were added, and the final wording was corrected after all runs. It was not tested again.

The deep review tables above were measured with v0.5. The deep review was not run again with the new rules.

**Reviewing a commit or pull request**, a normal review with v0.6 of ten commits (100 to 500 changed lines of UI code) from ten open-source React Native apps, two reviews per side on each:

| | Plain Claude | v0.6 |
|---|---|---|
| Commits 1 to 5: serious and medium problems found, of 48 | 68% | **78%** |
| Commits 6 to 10: the same, of 39 | 48% | **70%** |
| Wrong or exaggerated claims | 10 of 248 | **6 of 285** |
| Old problems not marked as old | **0** | 3 |
| Average time | about 3 minutes | about 4.5 minutes |
| Average tokens | about 126,000 | about 173,000 |

**By our own rule this failed.** The rule, written before the test, asked for more problems found, no more wrong claims, and no more unmarked old problems than plain Claude. The skill missed the last part.

- We tried a fix: a separate list for older problems. On commits 6 to 10 it was not better than v0.6. It left more old problems unmarked (5 against 2), and it hid some real problems of the change in that list. So it is not in the skill.
- On the first five commits most of the lead came from one of them.
- What counts as an old problem is partly a judgement, and checkers differ. Read those counts as rough.
- On commits 6 to 10, v0.6 was scored in a later batch than plain Claude, with other scorers and another checker.
- The names were removed from the reports before scoring, but the skill's report layout can still be recognised.

**The same test on SwiftUI and Flutter**, three commits from three open-source apps each, v0.6 unchanged:

| | SwiftUI, plain | SwiftUI, v0.6 | Flutter, plain | Flutter, v0.6 |
|---|---|---|---|---|
| Serious and medium problems found | 10 of 11 | 9.75 of 11 | 6.9 of 14 | **9.5 of 14** |
| Wrong or exaggerated claims | 0 of 59 | 0 of 54 | **2 of 45** | 3 of 55 |
| Old problems not marked as old | 0 | 0 | 2 | **0** |
| Average time | about 1.7 minutes | about 2.7 minutes | about 3.2 minutes | about 4 minutes |
| Average tokens | about 98,000 | about 120,000 | about 135,000 | about 162,000 |

**By the same rule both failed.** On SwiftUI the skill did not find more. On Flutter its share of wrong claims was 1.01 points higher, and we allowed 1.

- The whole Flutter lead comes from four problems that were there before the commits, on lines the commits touched. The skill marked them as older. Without them it is about equal: 6.4 of 10 for plain Claude, 6 of 10 for the skill. We looked at this after seeing the scores.
- The React Native lead above was not checked for the same thing, so part of it may also be older problems.
- These are few problems, so one more or less moves the result a lot. Read it as a direction, not as proof.

**A longer, careful review for commits: tried, not added.** It read each commit in two passes, merged them, then tried to prove its own findings wrong. We tested it on eight new commits, four React Native and four Flutter, from eight open-source apps:

| | Plain Claude, two reviews merged | v0.6, one review | v0.6, two reviews merged | Careful review |
|---|---|---|---|---|
| Serious and medium problems found, of 25 | 84% | 85% | 90% | 90% |
| All problems found, of 130 | 57% | 55% | 62% | 72% |
| Wrong or exaggerated claims | 1.0% | 2.7% | 1.0% | 0.7% |

- It failed the rule we set before the test: at least 10 points above one v0.6 review on serious and medium problems, and ahead of the two merged plain reviews on at least 5 of 8 commits. It was 5 points above, and ahead on 2. The second condition could not be met here: on the other six commits the merged plain reviews already found every serious and medium problem. The first one could.
- Running v0.6 twice and merging the two reports found just as many serious and medium problems, but fewer minor ones. It does not pass this rule either. We tested it again on more commits, with a new rule: see the next table.
- One plain review was not scored in this test, so it does not show how one v0.6 review compares with one plain review.
- It took about 720,000 tokens and 13 minutes per commit on average, against about 145,000 tokens and 3 minutes for one v0.6 review. What it adds is mostly minor problems.
- This is weak evidence: there were 25 serious and medium problems, and we wanted 40. On most commits every version found nearly all of them. One Flutter commit changed only desktop dialogs.

**Thorough review of a commit**, for when you ask for one: the normal review twice, side by side, then merged. Tested on 14 new commits from 14 open-source apps, seven React Native and seven Flutter, against one normal review of the same commits (the average of two):

| | One review | Thorough review |
|---|---|---|
| React Native: serious and medium problems found, of 51 | 77% | **85%** |
| Flutter: the same, of 42 | 86% | **93%** |
| Both together, of 93 | 81% | **89%** |
| Only problems the commit added or made worse, of 60 | 84% | **92%** |
| All problems, of 328 | 54% | **62%** |
| Wrong or exaggerated claims | 9 of 344 | **0 of 248** |
| Old problems not marked as old, per report | 0.54 | **0.07** |
| Average time | about 5 minutes | about 14 minutes |
| Average tokens | about 162,000 | about 478,000 |

**It passed the rule we set before the test:** at least 80% on both platforms, at least 5 points above one review, at most 1 point more wrong claims, and no more unmarked old problems. It was ahead on 10 commits, level on 4 and behind on none.

- Only 2 of the 93 problems were serious, and both sides found both. The gain is in medium problems.
- One commit gave 2.75 of the 7 extra problems. Without it the lead is about 5 points, and React Native is about 82% against 78%.
- We picked 19 commits by script and skipped 5 that had fewer than three serious or medium problems.
- Compare only within this table. These were other commits than in the tables above.
- Plain Claude was not part of this test, and neither were SwiftUI and Compose.
- We looked up all nine wrong claims from the single reviews: the merge had dropped, corrected or narrowed each one. There was one claims checker per platform.
- The averages count the two reviews and the merge. The session that starts them adds some: about 80,000 tokens in the one run where we measured it.
- Merged reports look a little different, so a scorer could have guessed which one was merged.
- Before this we tried a table of everything a change touches, filled in during one review. On eight commits it found 81%, against 84% without it, so it is not in the skill.

**Cost** for a whole app, in tokens:

| Plain Claude | Normal review | Deep review |
|---|---|---|
| about 0.2 million | about 0.3 million | about 2 million |

<details>
<summary>How the tests were done</summary>

- **Problem lists.** Two AIs listed the problems separately, without the skill. For the three new apps one of them was Codex. A third opened the code for every item and dropped what it could not prove.
- **Same conditions.** Same model (Claude Sonnet) for every review, a one-line request, a fresh copy of the app, no internet.
- **Fair amount of work.** A deep review reads the app three times, so it is compared with three reviews merged into one.
- **Blind scoring.** Reports were shuffled and stripped of anything that names their source. Two scorers marked every problem as found, partly found (half a point) or missed.
- **Rules first.** What counts as a win was written down before the results were read.
- The deep review scores were measured before the last check was added. On the new React Native app the check changed no serious or medium score.

</details>

## Limits

- **Claude did most of the judging.** It wrote the skill, most of the problem lists and all the scores. Blind scoring lowers the risk of bias, it does not remove it.
- **The lists come from code.** Nobody ran the apps, so problems you only see or feel on a phone are missing from them. A high score does not mean an app has no other problems.
- **Small numbers.** Five apps, two deep reviews each. On two of them the lead over three merged normal reviews was 3 points or less.
- **Not tested:** UIKit and Android XML, and reviewing a commit or pull request in a Compose app. Building was tried on one small Compose app, which plain Claude already built almost perfectly, so it is not known how much the skill helps there. For whole SwiftUI apps, how much it finds was measured only on a tuning app without serious problems.
- **Check a finding before you fix it.** Even the deep review gets a few in every hundred wrong. Scanner results are things to look at, not confirmed mistakes.
- It reads code. Still try the app on a phone, with VoiceOver and TalkBack.
- The rules were checked in December 2026. Apple and Google change theirs, so look at the source when it matters.
- It does not cover Mac apps or websites.

## Install by hand

For an older Claude Code, or to change the rules yourself:

```sh
git clone https://github.com/iArtuc/mobile-design-guidelines.git
mkdir -p ~/.claude/skills
cp -R mobile-design-guidelines/mobile-design-guidelines ~/.claude/skills/
```

## The scanner on its own

It needs Python 3.9 or later and nothing else. It never changes your files.

```sh
python3 -I mobile-design-guidelines/scripts/scan.py path/to/app/src
```

```
FLAGS
  text scaling switched off  x1
      Home.tsx:2

SPACING: 2 uses, 2 distinct
  tokens: 8, 16, 24
  16  x1  = spacing.md
      Home.tsx:1
  13  x1  off the scale
      Home.tsx:1
```

If your theme lives in another package, add `--tokens path/to/that/package`.

## Versions

| Version | What changed |
|---|---|
| `v0.7` | Thorough review of a commit: two separate reviews, merged and checked against the code. The normal review is the same |
| `v0.6` | Choosing the right control, forms, foldables and contrast settings on every platform; rules reworded so they don't flag correct code; installs as a plugin |
| `v0.5` | Deep review: three passes, a merge, and a check that tries to prove the report wrong |
| `v0.4` | Reviews follow each value from the screen into the code |
| `v0.3` | Back to the full set of rules |
| `v0.2` | Shorter rules. Scored about a point lower for almost no saving |
| `v0.1` | First version |

## Tests

```sh
python3 tests/test_scan.py
```
