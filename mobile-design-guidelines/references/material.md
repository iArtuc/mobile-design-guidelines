# Material 3 on Android and in Flutter

Checked in December 2026 against the source of Compose `material3` 1.5.0, `material3-adaptive` 1.3.0 and Flutter's `material_ui` 1.14.0, plus m3.material.io and developer.android.com. m3.material.io only renders in a real browser; for exact values the token files in the library source are the better reference.

Level: **B** blocker, **M** must, **S** should, **N** note. *(ours)* marks common practice that Google does not state.

Material is a system to theme, not a look to copy. An app with its own brand is fine when it sets colours, type and shapes in the theme and uses the roles correctly.

## Choose the right structure

This is for new structure. In an existing app keep the bar, rail and buttons it already uses; the `Short`, `Wide` and connected versions belong to Expressive.

| Need | Compose | Flutter |
|---|---|---|
| Top-level sections, narrow window | `ShortNavigationBar` (64 dp) | `NavigationBar` |
| Top-level sections, medium and wider | `WideNavigationRail`, expandable | `NavigationRail` |
| Bar and rail chosen automatically | `NavigationSuiteScaffold` | Width check with `LayoutBuilder` |
| List beside detail | `ListDetailPaneScaffold` (still experimental): 2 panes from 840 dp by default; check that both really fit | Two panes from 840 dp |
| Main action of a screen | `FloatingActionButton`; one, and never destructive | `FloatingActionButton` |
| Several related main actions | `FloatingActionButtonMenu` | - |
| Actions on the current content | `HorizontalFloatingToolbar`, `FlexibleBottomAppBar` | `BottomAppBar` |
| Pick one of a few options | Connected `ButtonGroup` | `SegmentedButton` |
| Short confirmation with Undo | `Snackbar` | `SnackBar` |
| Decision that blocks the task | `AlertDialog` | `AlertDialog` |
| Extra options or detail | `ModalBottomSheet` | `showModalBottomSheet` |
| Wait under about 5 seconds | `LoadingIndicator` (experimental) or progress indicator | Progress indicator |

Width classes: compact under 600 dp, medium 600, expanded 840, large 1200, extra-large 1600. In Compose use `currentWindowAdaptiveInfoV2().windowSizeClass.isWidthAtLeastBreakpoint(...)`, largest first. Flutter has no built-in class; use `MediaQuery.sizeOf(context).width`.

### Which control for which input

| The person | Use | Not |
|---|---|---|
| Picks one of up to five, all visible | Radio buttons, with a default when one makes sense; single-select chips when space is short | Checkboxes |
| Picks one of many | `ExposedDropdownMenuBox`; Flutter `DropdownMenu` | A plain menu under a text button |
| Picks several | Checkboxes; `FilterChip` for filters and tags | Switches |
| Turns something on right away | `Switch` | A switch in a form that needs Save: Material asks for a checkbox there. A Note at most, it is common |
| Sets a rough amount | `Slider` with the value shown as text; add a text field when the exact number matters | A slider alone for an exact amount |
| Picks a near date | `DatePickerDialog`; Flutter `showDatePicker` | A text field with no format check |
| Enters a far date, such as a birthday | The same picker opened for typing: `DisplayMode.Input`, `DatePickerEntryMode.input` | A calendar to page through |
| Picks a time | `TimePicker` with a way to `TimeInput` | The dial only |
| Starts an action tied to the content | `AssistChip`, `SuggestionChip`; Flutter `ActionChip` | A chip for the screen's main action |
| Adds and removes entries such as recipients | `InputChip` with a remove icon | |
| Switches between parts of one page | `PrimaryTabRow`; `SecondaryTabRow` only below it; the scrollable versions when labels don't fit | Tabs for steps in order, or for separate sections of the app |
| Moves between 3 to 5 sections | Navigation bar or rail; with two, tabs | |
| Searches | `SearchBar` with `SearchBarState` (in 1.4.0 experimental); Flutter `SearchAnchor` | A bare text field with a magnifier |
| Fills in a long form | A screen, or a full-screen dialog in compact windows | `AlertDialog` |

## Values

**Colour pairs.** Text and icons use the matching `on` role: `primary` with `onPrimary`, `primaryContainer` with `onPrimaryContainer` (same for secondary, tertiary, error), `surface` and every `surfaceContainer*` with `onSurface` or `onSurfaceVariant`, `inverseSurface` with `inverseOnSurface`. `outline` is for borders that matter, `outlineVariant` for dividers and decoration. Neither is a text colour.

**Type** (sp, size/line): display 57/64, 45/52, 36/44; headline 32/40, 28/36, 24/32; title 22/28, 16/24, 14/20; body 16/24, 14/20, 12/16; label 14/20, 12/16, 11/16. Each is Large, Medium, Small. Each also has an emphasized variant for selection and headlines, such as `titleMediumEmphasized`; prefer it to `copy(fontWeight = ...)` where the theme has it (Flutter: only in `material_ui` 1.14 and later, with `ThemeData.typography` set to `Typography.material2025`).

**Shape** (dp): extraSmall 4, small 8, medium 12, large 16, largeIncreased 20, extraLarge 28, extraLargeIncreased 32, extraExtraLarge 48, full.

| Component | Height (dp) | Corner | Container / content |
|---|---|---|---|
| Button | 40; other sizes 32, 56, 96, 136 | full | `primary` / `onPrimary`; tonal uses `secondaryContainer` |
| FAB | 56; medium 80, large 96 | 16; 20, 28 | `primaryContainer` / `onPrimaryContainer` |
| Text field | 56 | 4, filled only on top | filled `surfaceContainerHighest`; outlined has an `outline` border |
| Chip | 32 | 8 | selected `secondaryContainer` |
| Card | - | 12 | filled `surfaceContainerHighest`, elevated `surfaceContainerLow`, outlined `surface` |
| Dialog | - | 28 | `surfaceContainerHigh`; title headlineSmall, text bodyMedium |
| Bottom sheet | max width 640 | 28 on top | `surfaceContainerLow` |
| Menu | - | 4 | `surfaceContainer` |
| Snackbar | 48, or 68 with two lines | 4 | `inverseSurface` / `inverseOnSurface` |
| Search bar | 56 | full | `surfaceContainerHigh`; text bodyLarge |
| Slider | track 16, handle 44 | full | `primary` and `secondaryContainer` |
| Badge | dot 6, with text 16 | full | `error` / `onError` |
| Tooltip | - | plain 4, rich 12 | `inverseSurface`; rich `surfaceContainer` |
| Top app bar | 64 | 0 | `surface`, then `surfaceContainer` when scrolled |
| Navigation bar | 64 short, 80 baseline | 0 | `surfaceContainer`; label labelMedium |
| List item | 56, 72, 88 | 0 | `surface` |

**Elevation** (dp): 0, 1, 3, 6, 8, 12. Show depth first with the `surfaceContainer` roles. There is no fixed table from elevation level to surface role.

**Spacing:** an 8 dp scale, with 4 dp steps for small elements. Screen margins 16 dp in compact and 24 dp in medium and expanded. 24 dp between panes.

**Touch:** targets at least 48x48 dp, about 8 dp apart. **Contrast:** text 4.5:1, icons and boundaries 3:1.

**Not confirmed on Google's current pages, so don't report as Material rules:** 4, 8 and 12 column grids, gutter widths, a fixed "+5% primary" tint per elevation level.

## Folds and big windows

| Posture | How to tell | Layout |
|---|---|---|
| Tabletop: half open, fold lies flat across | Compose `windowPosture.isTabletop` | What people watch above the fold, controls below |
| Book: half open, fold runs top to bottom | A vertical hinge in `windowPosture.hingeList` that is not `isFlat` | One page or pane on each side |
| Two screens with a gap | `isSeparating` is true even when flat | As above; never treat it as one wide screen |

Decide by the hinge and the window width, never by the device model.

- **Compose:** `ListDetailPaneScaffold` keeps its panes clear of a vertical fold when that fold separates the window, unless its directive was given another hinge policy. A `Row` you split yourself does not: read the hinge bounds, which are in window coordinates.
- **Flutter:** dialogs, menus and modal sheets already stay on one side; for `showDialog` and `showModalBottomSheet`, `anchorPoint` picks which. For your own layouts use `MediaQuery.displayFeaturesOf(context)` or `DisplayFeatureSubScreen`. Only Android reports folds.
- **Wide windows:** buttons, text fields and sheets don't run the full width. Aim for 40 to 60 characters in a line of text. Full-screen dialogs are for compact windows; use a normal dialog above that. Swapping a bottom sheet for a side sheet from 840 dp is optional.

## Rules

### Colour, type and shape
| ID | Level | Rule | In code |
|---|---|---|---|
| MAT-01 | M | Works in light and dark, or is locked to one on purpose (then a Note) | One scheme with no sign that it is deliberate; `Color.White`, `Color.Black` or a literal as background or text |
| MAT-02 | M | Colours used in their pairs | `containerColor` set without `contentColor`; `onSurface` on `primaryContainer`; `outlineVariant` as text |
| MAT-03 | S | Colours come from roles | `Color(0x...)`, `Colors.blue` outside the theme |
| MAT-04 | S | The theme is complete | Only `primary` set. In Compose the other roles fall back to the default purple; in Flutter's `ColorScheme.light()` or `.dark()` they fall back to `primary`, `secondary` or `surface`, so a navigation bar indicator can turn out in the full accent colour. `ColorScheme.fromSeed` fills them all |
| MAT-05 | B | Dynamic colour is guarded | `dynamicLightColorScheme` without an API 31 check: it crashes on older devices |
| MAT-06 | S | Text uses the type scale | `fontSize = 14.sp`, `TextStyle(fontSize: 14)` in a screen |
| MAT-07 | M | Text sizes scale | Text sized in `dp`; text scaling switched off; fixed height around text |
| MAT-08 | S | Shapes come from the theme | `RoundedCornerShape(14.dp)`: 14 is not on the scale |
| MAT-09 | S | Depth through surface roles, not heavy shadow | `Modifier.shadow(8.dp)` on a card; `surfaceColorAtElevation` |
| MAT-10 | M | Text contrast at least 4.5:1 (3:1 from 18 sp, or 14 sp bold), icons and control borders 3:1 | `outline` or grey as text, opacity on text, a literal on a themed surface |
| MAT-11 | M | A brand colour keeps its partners | The brand hex put into `primary` with `.copy()` or `copyWith` while `onPrimary` and the containers stay from another palette. That is a reason to check each pair in light and dark, and a finding only when one fails or clearly clashes. In Flutter, `fromSeed` may not use the seed itself anywhere; `dynamicSchemeVariant: DynamicSchemeVariant.fidelity` stays closer |
| MAT-12 | S | Extra colours such as success and warning work like roles | One raw hex for both schemes with no matching `on` colour. Give each a colour, a container and an `on` for both, for light and dark. Shifting them towards `primary` is optional, and wrong for a logo or an exact brand colour |
| MAT-13 | S | A fixed brand scheme follows the system contrast setting | Android 14 and later: nothing reads `UiModeManager.getContrast()` or listens for changes, so the slider does nothing. Flutter: no `highContrastTheme` and `highContrastDarkTheme`; build them with `fromSeed(contrastLevel: 1.0)` |

### Touch and accessibility
| ID | Level | Rule | In code |
|---|---|---|---|
| MAT-20 | M | Targets at least 48 dp | Small tappables packed close together: Compose stretches a small `clickable`'s touch area past its bounds, so a lone one is fine until a neighbour overlaps it; `LocalMinimumInteractiveComponentSize` turned off; Flutter `MaterialTapTargetSize.shrinkWrap`. `IconButton` or `Modifier.minimumInteractiveComponentSize()` fixes it |
| MAT-21 | M | Icon-only actions have a name | `contentDescription = null` inside `IconButton` or a FAB. Null is right for an icon beside its own label |
| MAT-22 | M | One row, one target | A `Switch` or `Checkbox` beside its label, read separately. Use `Modifier.toggleable` on the row and `onCheckedChange = null` on the control |
| MAT-23 | S | Custom tappables show ripple in the right shape | `clip` after `clickable`, or missing; `background(color, shape)` alone does not clip the ripple, but `shadow` does by default |

### Layout and navigation
| ID | Level | Rule | In code |
|---|---|---|---|
| MAT-30 | M | Content clears the system bars and keyboard | `Scaffold { _ -> }` ignoring its padding, unless a parent applies the same insets and the `Scaffold` has no bars of its own; a custom bottom bar with a fixed height and no inset (check with three-button navigation). Edge-to-edge is enforced on Android 15 when targeting API 35; on Android 16 the opt-out is gone when targeting 36 |
| MAT-31 | M | Back works, including the predictive gesture | Custom back handling outside the back APIs; Flutter `WillPopScope` |
| MAT-32 | S | Layout follows window size, not device type | `isTablet`, `screenWidthDp`, `displayMetrics.widthPixels` |
| MAT-33 | S | Wide windows don't stretch one column | No maximum width or second pane from 840 dp |
| MAT-34 | S | Bar items have distinct icons and short labels *(ours)* | The same icon twice; missing labels |
| MAT-35 | S | A screen's title sits in a top app bar *(ours)* | A `Text` in the list acting as the title |
| MAT-36 | M | The layout works without an orientation or size lock | `screenOrientation="portrait"`, `resizeableActivity="false"` or `setRequestedOrientation` holding a layout together. When targeting API 36, Android 16 ignores them on displays whose smallest width is 600 dp or more, so not on an ordinary phone in landscape. Games are excepted, the user can override it, and an opt-out property works until the app targets API 37. Look for screens that don't scroll and lose their button in landscape |
| MAT-37 | M | Typed text, selection and scroll position survive rotating, folding and resizing | Form input or the open item in plain `remember`. Use a `ViewModel`, or `rememberSaveable` above the point where the layout switches: inside a branch that gets replaced it can still be lost |
| MAT-38 | M | Nothing people read or tap sits on a separating fold | A two-pane split by weight, or a hand-made overlay, that ignores the fold. See "Folds and big windows" |
| MAT-39 | S | Everything also works with a keyboard and a mouse | `pointerInput` as the only way to do something; a custom control with no focus state. `clickable` handles both |

### Components
| ID | Level | Rule | In code |
|---|---|---|---|
| MAT-40 | M | No Material 2 in a Material 3 app | `androidx.compose.material.*` imports other than icons and ripple. They read a theme the app never sets. During a planned, screen-by-screen migration this is a Note. Flutter `useMaterial3: false`. An older Flutter widget with a Material 3 successor is an **S** |
| MAT-41 | S | Use the component before building it | `Row` plus `shadow` plus `background` standing in for `Card(onClick)` |
| MAT-42 | S | FAB is for the main constructive action | Delete in a FAB; two FABs |
| MAT-44 | M | Destructive actions have a confirmation or Undo, and a named verb *(ours)* | Delete on one tap with no dialog or `Snackbar`; "Yes" and "No" |
| MAT-43 | N | Motion uses the theme's springs | `tween(300)` on component state; use `MaterialTheme.motionScheme` |
| MAT-45 | S | Motion stops when the person turned animations off | Compose's animation APIs follow the system scale by themselves; a pager moved by a `delay` loop or `withFrameNanos` does not. Flutter: `controller.repeat()` keeps running unless you check for it, see FL-13 |
| MAT-46 | M | A field error says what to fix, in text, and is read out | Only a red border or `isError = true`: TalkBack then says a general "invalid input". Add `supportingText` and `Modifier.semantics { error(message) }`. Flutter: `errorText` |
| MAT-47 | S | Fields help with typing | No visible label once filled; no `KeyboardOptions` for email, number or Next; no `contentType` on sign-in fields; a password field built by hand. Flutter: `keyboardType`, `textInputAction`, `autofillHints` |
| MAT-48 | M | A slider has a name and a value that makes sense when read | Check both. Name: no `contentDescription` and no label merged with it, so nobody hears what it sets. Value: a bare number that needs a unit; set `stateDescription`, such as "450 euros". A percentage can stand alone. Flutter: `semanticFormatterCallback` |
| MAT-49 | M | A choice is exposed as a choice | Selection shown only by colour on an `AssistChip` or a `Box`. Use `FilterChip(selected = ...)`, or `Modifier.selectable` with a role. Radio rows need `selectableGroup()` around them; Flutter `RadioGroup` |
| MAT-50 | M | Swiping and dragging have another way | `SwipeToDismissBox`, `Dismissible` or drag to reorder as the only route. Add `customActions` for screen readers and a visible menu or button for everyone else. Flutter's `ReorderableListView` adds its own actions |
| MAT-51 | M | Important errors don't live only in a snackbar | Failed payment or lost data in a message that disappears. Show it in place or in a dialog |
| MAT-52 | S | A snackbar with an action stays until it is used or closed | `SnackbarDuration.Short` or `persist: false` with Undo. The default already waits; add `withDismissAction = true` |
| MAT-53 | M | Closing a form asks first when changes would be lost | A close button or Back that drops the input. Every way out needs the check: Compose `BackHandler` and Flutter `PopScope` cover Back, but a close button that calls `Navigator.pop()` skips `PopScope`. Intercept Back only while there is something to lose. A form that saves by itself is fine |
| MAT-54 | S | A sheet can be closed without dragging | A full-height sheet with `dragHandle = null` and no close button: the expand and dismiss actions for screen readers go with the handle. Tapping outside still closes a lower one, unless that is switched off. Flutter shows no handle unless you ask: `showDragHandle: true` |
| MAT-55 | S | A badge says what it counts | `Badge()` with no description: use "3 unread messages", not "3". In a `NavigationBarItem` or rail item with a label, everything in the icon slot is silent, badge included, so put the description on the label's `Text` (check with TalkBack) |
| MAT-56 | S | Pull to refresh is not the only refresh *(ours)* | `PullToRefreshBox` or `RefreshIndicator` alone. Add a button or a custom action |
| MAT-57 | S | A spinner says what is loading, and shows progress when it is known | An endless spinner for an upload with a known size. The Compose indicators already announce that something is in progress, so what is missing is only the name of the thing; a home-made animation says nothing at all |
| MAT-58 | N | A carousel has a "Show all" | The carousel as the only way to its items |

## No longer recommended

Google moved on from these with M3 Expressive, but they are **not deprecated in code**. Report at most a Note, and only where the app is adopting Expressive.

| Was | Now |
|---|---|
| Navigation drawer | Expanded navigation rail |
| `NavigationBar` 80 dp, `NavigationRail` | `ShortNavigationBar`, `WideNavigationRail` |
| Segmented buttons | Connected button group |
| `MediumTopAppBar`, `LargeTopAppBar` | `MediumFlexibleTopAppBar`, `LargeFlexibleTopAppBar` |
| `BottomAppBar` | `FlexibleBottomAppBar` or a floating toolbar |
| Small and surface-coloured FAB | 56 dp and larger, in a container colour |

## Deprecated in code

**Compose 1.5.0:** `Divider` → `HorizontalDivider`; `TabRow` → `PrimaryTabRow` or `SecondaryTabRow`; `LinearProgressIndicator(progress = x)` → `progress = { x }`; `SearchBar(query = ...)` → the `SearchBarState` version; `ListItem(headlineContent = ...)` → the version with a `content` lambda; `rememberModalBottomSheetState` → `rememberBottomSheetState`; `currentWindowAdaptiveInfo()` → `currentWindowAdaptiveInfoV2()`. On an older version these are still correct, so check the version catalog first. The list comes from comparing library source, so let the compiler warning confirm a symbol.

**Flutter:** `ColorScheme.background` → `surface`; `onBackground` → `onSurface`; `surfaceVariant` → `surfaceContainerHighest`; `MaterialState*` → `WidgetState*`; `WillPopScope` → `PopScope`; `withOpacity` → `withValues(alpha:)`. Older widgets with a Material 3 successor: `BottomNavigationBar` → `NavigationBar`, `ToggleButtons` → `SegmentedButton`, `DropdownButton` → `DropdownMenu`. From 3.50 import `package:material_ui/material_ui.dart` rather than `package:flutter/material.dart`.

## M3 Expressive availability

Stable in Compose 1.5.0: `MaterialExpressiveTheme`, `MotionScheme`, `ButtonGroup`, `SplitButtonLayout`, floating toolbars, `FloatingActionButtonMenu`, `WideNavigationRail`, `ShortNavigationBar`, flexible top app bars, wavy progress indicators. Still experimental: `LoadingIndicator`, `MaterialShapes`, `ModalBottomSheet`, `AppBarWithSearch`.

Flutter has only part of it, in `material_ui`: button variants, `LoadingIndicator`, `Springs` and `Typography.material2025`, opted into with `StyleVariant.material3Expressive`. It has no split button, button group, floating toolbar, FAB menu or wide rail. Don't suggest them.

**On Compose 1.4.0** `MaterialExpressiveTheme` and `MotionScheme` are not public, and button groups, split buttons, floating toolbars and the FAB menu don't exist. `WideNavigationRail` and `ShortNavigationBar` do.

Expressive is a choice. A plain Material 3 app is not wrong for skipping it.
