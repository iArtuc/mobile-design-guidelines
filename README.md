# Mobile design guidelines

**A mobile design reviewer for [Claude Code](https://claude.com/claude-code). It reads your app's code and finds what your users will trip over.**

iOS and Android. React Native, Flutter, SwiftUI, UIKit, Jetpack Compose and Android XML.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/findings-dark.svg">
  <img src="docs/images/findings-light.svg" alt="Three findings on a phone screen: a wrong password is tried four times before the error shows, an unanswered request shows a bare spinner for about two minutes, and a message says the default directory was updated although nothing was sent.">
</picture>

<sub>Found by the deep review in one open-source React Native app, drawn here on one example screen. Three plain Claude reviews of the same app missed all three.</sub>

## Install

```sh
claude plugin install mobile-design-guidelines --marketplace iArtuc/mobile-design-guidelines
```

Start a new Claude Code session and ask in your own words ([other ways to install](docs/details.md#install-by-hand)):

| Say | You get |
|---|---|
| "Review the design of the settings screen" | Problems with file, line, how bad it is, and the fix |
| "Do a thorough review of this commit" | Two separate reviews, merged and checked against the code |
| "Do a deep review before the release" | Three separate passes, then a check that tries to prove the report wrong |
| "Build a profile screen that feels native on iOS and Android" | System components, every state, your own design tokens |
| "Find hardcoded colours and margins" | Each raw value, and the token you already have for it |

## Why not just ask Claude?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/benchmark-dark.svg">
  <img src="docs/images/benchmark-light.svg" alt="Serious problems found, out of 28. Plain Claude, three reviews merged: 18.8. This skill, normal review, three merged: 20. This skill, deep review: 27.8.">
</picture>

Plain Claude already finds a lot. This skill makes sure it also follows each button, number and message into the code behind it, and checks what happens when the network is slow, the text is huge or the screen is read aloud.

About 2 in every 100 deep review findings were wrong or exaggerated in our latest tests. [All benchmarks, and how we tested](docs/details.md#benchmarks).

## What it checks

- **Honest:** does the app do what the screen says?
- **Sturdy:** slow, failed, repeated and late requests, and coming back to the app
- **For everyone:** VoiceOver, TalkBack, touch size, contrast, dark mode, large text
- **At home:** what iOS and Android users each expect, from Liquid Glass to Material 3
- **Consistent:** your own colours, spacing and type, instead of stray values

## Good to know

- A normal review of a whole app takes 4 to 11 minutes. A deep review takes about 40 and uses roughly seven times as much, so save it for a release.
- A commit or pull request takes about 3 to 5 minutes. There it found more serious and medium problems than plain Claude on React Native, but not on SwiftUI. On Flutter the extra ones were older problems near the change; we did not check that for React Native. It sometimes reports an old problem as if it were new. [The numbers](docs/details.md#benchmarks).
- A thorough review of a commit takes about 14 minutes and three times the tokens of a normal one. On 14 React Native and Flutter commits it found 89% of the serious and medium problems, against 81% for one review.
- It reads code. Still try the app on a phone.
- Claude also did most of the scoring in our tests. [Read the limits](docs/details.md#limits).

[Details](docs/details.md) · [Where the rules come from](mobile-design-guidelines/CREDITS.md) · [MIT licence](LICENSE)

Not connected to Apple, Google or Anthropic.
