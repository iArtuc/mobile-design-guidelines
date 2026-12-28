---
name: mobile-design-guidelines
description: Use when building, changing or reviewing the UI of a mobile app in SwiftUI, UIKit, Jetpack Compose, Android XML, Flutter or React Native. Covers Apple's Human Interface Guidelines and Liquid Glass on iOS and iPadOS, Material 3 and M3 Expressive on Android, how a cross-platform app should differ per platform, and hardcoded colours, margins, spacing, font sizes or design-token drift. Also for questions like "does this feel native", "design review", "audit the UI", "is this Material 3 compliant" or "why does this look off". Not for Mac apps or websites.
---

# Mobile design guidelines

Build or review mobile UI against the platform's real rules and the app's own design tokens.

**Core principle:** the platform decides behaviour, the app's theme decides looks. A brand colour from the theme is not a finding, unless people can't read it. A back button that doesn't work is, however good it looks.

## Load only what applies

| Project has | Read |
|---|---|
| SwiftUI or UIKit | [references/ios.md](references/ios.md) |
| Compose or Android XML | [references/material.md](references/material.md) |
| React Native | [references/cross-platform.md](references/cross-platform.md), plus `ios.md` and `material.md` for each platform it ships on |
| Flutter | The same three; `material.md` has a Flutter section |
| Raw colours, sizes or spacing, or no visible design system | [references/tokens.md](references/tokens.md) |

These rules don't cover macOS targets. Say so if the project has one.

UIKit and Android XML apps keep their own toolkit: read the structure tables for the pattern, not the API.

## Before you start, building or reviewing

Find the platforms that ship, the minimum OS (`IPHONEOS_DEPLOYMENT_TARGET`, `minSdk`, `targetSdk`) and the resolved UI library versions. Suggest only what those support. A newer API in the code may sit behind an availability check, so it doesn't prove the minimum. Can't find it? Say it is unknown.

## Check on every screen

- **States:** loading, empty, error with a retry, in plain words (X-07).
- **Way out:** back, close and swipe work from every route that opens the screen, not only the usual one.
- **Keyboard and system bars:** the focused field, its error and the submit button stay reachable.
- **Window changes:** layout and typed text survive rotating, unfolding and resizing.
- **Controls:** each one does something, and what it shows is what gets saved.
- **Screen reader:** controls have a name, role and state such as selected or on. Focus moves into a custom modal, stays there, and returns.
- **Text:** the largest size, long translations and right-to-left still fit where the app supports them.

## The scanner

`python3 -I <this skill's folder>/scripts/scan.py PATH...` takes folders or single files and never changes anything. It finds the app's token files, then lists raw colours, spacing, font sizes, radii and shadows grouped by value, names the token that already has each value, and flags a few certain problems such as disabled text scaling. If the theme lives in another package, add `--tokens <that folder>`.

Its hits are candidates. It skips tests, previews and generated code, it cannot see values that arrive through variables, and in token files it checks only the flags, not the values.

## Building

1. **Find what exists.** Locate the theme, tokens and shared components, and read one finished screen close to the one you're making. Use them. Never add a second system beside the first. Where that screen breaks the theme or a **B** or **M** rule, follow the rule and say so.
2. **Choose the structure and the controls** from the tables at the top of the platform file before writing layout.
3. **Prefer the system component.** It brings sizing, press states, dark mode, accessibility and Liquid Glass or Material behaviour with it. Go custom only where the brand needs it.
4. **Cover the every-screen list** above.
5. **Use tokens for every value.** If one is missing, say so. Add it to the theme when the value will repeat; keep a true one-off local.
6. **Check before finishing.** Scan the files you changed, and go through the platform file's **B** and **M** rules. Tell the user about anything you left open.

Stay inside the task. Mention old problems in nearby code; don't fix them unasked.

## Reviewing

Report first. Change code only when asked.

Asked for a deep, careful or thorough review? For a commit, diff or pull request, follow [references/thorough-commit-review.md](references/thorough-commit-review.md). For an app or part of one, or before a release, follow [references/deep-review.md](references/deep-review.md). Otherwise use these steps, for a commit too.

1. **Set the scope.** The facts from above, plus where the theme lives. For a diff, review the diff plus what it touches.
2. **Scan** the code in scope.
3. **Read the shell first:** navigation, theme, shared components. Check that each theme colour has a dark value, unless the app is locked to light. A problem there repeats on every screen, so report it once with a count. Then read the screens.
4. **Trace, don't only read.** Screens can look right and still be wrong. Pick out each control that saves, sends or deletes something, and each status, number or date that comes from a server or storage. Open the hook, store, mapping and client code behind it, for every kind of backend, platform or plan the app supports. Check that:
   - what is sent matches what the user chose, and a success message appears only after it worked;
   - every label, number and status is true for each value the code can receive, including missing, zero and unknown;
   - valid input is accepted, and wrong input gets a message;
   - a slow, failed or repeated request ends in something the user can understand and act on.
5. **Walk the rules** in each file you loaded, **B** and **M** first. Go through the every-screen list too. The lists hold the common problems, not all of them. Report anything else that would hurt a user, with `-` as its ID.
6. **Settle doubts.** Before you write "not verified", look for the answer: type definitions in `node_modules`, the SDK source, the platform docs. If you can't reach them, say which finding depends on it. Leave open only what needs a running app.
7. **Look at it** if a simulator, emulator or screenshots are available: light and dark, largest text size, landscape where the app allows it, and the smallest phone at normal text size (360 dp wide or less). When a Blocker rests on behaviour, prove it: a small widget or UI test in a scratch copy settles it faster than arguing from code. Load the app's real fonts before measuring text. If you can't run one, mark the finding as read from code.
8. **Drop weak findings.** Each one needs a line of code and a consequence for a user or the team. Check that the component is used somewhere; dead code is one Note, not a finding per problem.

### Report

```
# Design review: <app or screen>

<Two or three sentences: does it follow the platform, does it follow its own theme, what to fix first.>

Scope: <platforms, minimum OS, what was read, what was not, questions left open by missing files>

## Findings
### Blocker
1. **<Problem, as the user meets it>** [IOS-21] `path/File.swift:42`
   <Why it matters, one line.> Fix: <the concrete change, naming the API or token.>
### Must
### Should
### Note

## Tokens
<Tokens the app has. A table of raw value, uses, and what to use instead. Repeated values that deserve a token.>

## Done well
<Two to four real things, so they are kept.>

## Needs a running app
<What code alone can't settle, and how to check it.>
```

Group one cause into one finding, with every place it occurs. Leave out empty sections. Number findings straight through so they can be referred to. Cite the rule that fits best, and add others only when the one finding really breaks them too. In a native app that is an IOS or MAT rule; in React Native or Flutter it is RN or FL, then X, then IOS or MAT. Use `-` for plain token drift. Give no score unless asked; if asked, leave out categories that don't apply.

### Levels

| Level | Meaning |
|---|---|
| **Blocker** | Someone cannot complete a task, cannot read or reach something essential, or loses data |
| **Must** | Breaks a rule the platform states, or a whole group of users has a clearly worse time |
| **Should** | Breaks a convention, or drifts from the app's own tokens |
| **Note** | Optional improvement |

The level in a rule table is the starting point. Raise it when it hits the app's main task; lower it when the effect here is small.

## Being right

- Say "Apple says" or "Material says" only for a rule marked with a source. Ours are marked *(ours)*, and the reference files list popular numbers that Apple never published.
- These files were checked in December 2026. For a newer OS or library, or when someone disputes a finding, open the source page first.
- Suggest an API only if the project's minimum OS or library version has it.
- Client apps have brand rules you can't see. When a choice looks deliberate and consistent, ask; don't call it wrong.
