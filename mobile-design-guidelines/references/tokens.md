# Hardcoded values and design drift

Works for any app, including one with no design system. The thresholds here are *(ours)*: judgement, not standards.

## Read the scanner output

| Output | Meaning | Do |
|---|---|---|
| `= Spacing.m` | A token has exactly this value | Should: use the token. When several share the value, pick by purpose |
| `close to brand #3355CC` | Almost the same as a token | Usually a typo or an old brand colour. Ask which is right. Only very near matches are marked, so also compare the listed theme colours by eye |
| `with different opacity` | A token colour with its own alpha | Fine through the token's alpha helper; otherwise a new token |
| `off the scale` | The app has a scale, and this isn't on it | One use: round to a step, unless it is a deliberate one-off. Many uses: the scale is missing a step |
| `no scale found` | No tokens of this kind that the scanner could read, for that language | First check the dependencies: the theme may be in another package. If it is, rerun with `--tokens <that folder>`. Otherwise one finding for the whole app, not one per value |

The scanner does not list absolute offsets (`top`, `bottom`), line heights, letter spacing, or a token with alpha glued on (`${colors.white}80`). Look for those while reading.

**Look at where the value is before you report it.** The same number can be a design decision, an illustration's geometry or a chart's data.

Not findings: values inside token files; 0, 1 and hairlines; transparent; fully round radii (999, 50%); SVG paths, charts and illustrations; icon sizes; animation internals; tests, previews and stories. White or black over a photo, or as a mask, is often right in both schemes.

## What makes it matter

Rank by consequence, not by count:

1. **Breaks something:** a literal that ignores dark mode, or text that can't scale. Must, under the platform's own rule.
2. **Already drifted:** near-duplicates of a token, or two palettes for the same meaning.
3. **Will drift:** a token exists and wasn't used.
4. **No token yet:** a raw value repeated in three or more files. Propose one token.

A `16` used forty times with no spacing scale is one Should: "add a spacing scale". It is not forty findings.

## Where tokens live

| Stack | Definition | Use in UI code |
|---|---|---|
| SwiftUI | Asset catalog colours with light, dark and high-contrast variants; `enum Spacing` | `Color(.brand)`, `Spacing.m`, text styles, bare `.padding()` |
| Compose | `ui/theme/Color.kt`, `Theme.kt`, `Type.kt`, `Shape.kt`; own spacing object or `CompositionLocal` | `MaterialTheme.colorScheme.primary`, `.typography.bodyMedium`, `.shapes.medium` |
| Android XML | `res/values/colors.xml`, `dimens.xml`, `values-night` | `?attr/colorPrimary`, `@dimen/space_m` |
| Flutter | `ThemeData`, `ThemeExtension` | `Theme.of(context).colorScheme`, `.textTheme` |
| React Native | `theme/` or `tokens/` module | The theme hook, `spacing.m`, `PlatformColor` for system colours |

Alpha comes first in Android and Flutter (`0xAARRGGBB`) and last in React Native and CSS (`#RRGGBBAA`). Mixing them up turns a colour translucent or changes it.

## An app with no design system

1. Take the values it uses most as the scale it already has. Report the outliers beside a common value, such as a 13 next to forty 12s.
2. Name colours by purpose (`textPrimary`, `surface`, `danger`), not by appearance. Raw palette values stay inside the theme file.
3. Propose the smallest set that covers what's there: about 6 to 8 spacing steps, 3 or 4 radii, one text style per role. On Android start from Material's scale; on iOS from the system text styles and semantic colours.
4. Look for other signs: the same button or card built several times, different screen margins inside one flow, several names for one colour, uppercase labels each with their own letter spacing.
5. Suggest migrating shared components first, then screens as they are touched. Don't propose one big rewrite.

To stop drift from returning, point to a linter for the stack: SwiftLint `custom_rules`, `design_token_lints` for Flutter (new, so try it first), or `eslint-plugin-react-native`'s `no-color-literals`, which misses spacing and font sizes. The common Compose lint sets have no rule for raw colours or dp.
