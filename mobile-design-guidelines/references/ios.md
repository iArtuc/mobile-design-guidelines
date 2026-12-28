# iOS and iPadOS

Checked against Apple's Human Interface Guidelines (HIG) and developer docs in December 2026 (iOS 27.3, Liquid Glass).

Apple serves each HIG page as markdown: `https://developer.apple.com/design/human-interface-guidelines/<slug>.md`. The slug is in brackets after each rule. Fetch the page before quoting Apple or when a finding will be disputed. API versions come from `https://developer.apple.com/tutorials/data/documentation/<path>.json`.

Level: **B** blocker, **M** must, **S** should, **N** note. The "In code" column is our way of spotting the problem, not Apple's text. A rule marked *(ours)* is common practice that Apple does not state.

## Choose the right structure

| Need | Use |
|---|---|
| A few peer sections | `TabView` with `Tab`; on iPad add `.tabViewStyle(.sidebarAdaptable)` when there are many |
| Drill into one hierarchy | `NavigationStack` |
| List beside detail on iPad | `NavigationSplitView`; it collapses to a stack in compact width, so check that path too |
| Closely related views in one screen | Segmented control, about 5 segments at most on iPhone |
| Short task tied to the current screen | `.sheet`; add a `.medium` detent when half the height is enough |
| Camera, media or a long multistep task | `.fullScreenCover`, with a visible close button |
| A few controls on a wide screen | `.popover`; it should become a sheet in compact width |
| Unexpected problem that needs a decision | Alert |
| Options for something the person just started | `confirmationDialog`, attached to the button that opened it |
| Uncommon, irreversible delete | Alert or confirmation dialog |
| Common delete that can be undone | No confirmation. Offer undo |
| Information with nothing to decide | Inline text, not an alert |
| Main "add" action | Toolbar, trailing side. A floating round button is an Android pattern |

### Which control for which input

| The person | Use | Not |
|---|---|---|
| Turns something on or off | `Toggle` as a row in a list or form; elsewhere a button that shows its on state [toggles] | A switch floating outside a list |
| Picks one of 2 to 5 | `Picker` with `.segmented` or `.inline` | A segment that performs an action [segmented-controls] |
| Picks one of more | `Picker` with `.menu`; `.navigationLink` or a list for a long one [pickers] | A `Menu` of buttons with hand-drawn checkmarks |
| Picks several | A list with a checkmark per row, or one `Toggle` each | A `Picker` |
| Sets a rough amount | `Slider` with a label; add a text field or stepper when the exact number matters [sliders] | |
| Nudges a small number | `Stepper` with the value beside it, because it shows none itself [steppers] | |
| Picks a date or time | `DatePicker`; compact when space is tight [pickers] | A text field |
| Chooses between actions | `Menu`, keeping the main action outside it [pull-down-buttons] | |

## Numbers Apple states

| What | Value |
|---|---|
| Control size | 44x44 pt default, 28x28 pt minimum [accessibility]; buttons need a 44x44 pt hit region [buttons] |
| Space around controls | About 12 pt with a bezel, about 24 pt without [accessibility] |
| Text size | 17 pt default, 11 pt minimum; support at least 200% enlargement [typography, accessibility] |
| Contrast | 4.5:1 up to 17 pt; 3:1 from 18 pt or bold [accessibility]. Aim for 7:1 on custom colours in Dark Mode [dark-mode] |
| Toolbar | Title under 15 characters, about 3 groups at most, 1 prominent action [toolbars] |
| Alert | At most 3 buttons, titles of 1 or 2 words [alerts] |
| Widget and Live Activity margins | 16 pt (11 pt when tight) [widgets]; 14 pt on the Lock Screen [live-activities] |

Text styles at the default size (pt, size/leading): Large Title 34/41, Title 28/34, Title 2 22/28, Title 3 20/25, Headline 17/22 semibold, Body 17/22, Callout 16/21, Subheadline 15/20, Footnote 13/18, Caption 12/16, Caption 2 11/13.

**Apple does not state these. Never report them as Apple rules:** 16 or 20 pt screen margins, a 4 or 8 pt grid, a 49 pt tab bar or 44 pt navigation bar, corner radius values, animation durations, a 60-30-10 colour split, a maximum of 5 iPhone tabs.

## Rules

### Text
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-01 | M | Text follows Dynamic Type [typography] | `.font(.system(size:))`, `systemFont(ofSize:)` without `UIFontMetrics`, `.custom(_:fixedSize:)`. Use a text style or `.custom(_:size:relativeTo:)`. A fixed size on an SF Symbol used as artwork is fine |
| IOS-02 | M | Layout survives the largest sizes [typography, layout] | `.frame(height:)` around text, `.lineLimit(1)` on content, side-by-side text with no `ViewThatFits` or `dynamicTypeSize.isAccessibilitySize` branch |
| IOS-03 | M | No text under 11 pt [typography] | Literal sizes below 11 |
| IOS-04 | S | No Ultralight, Thin or Light weights [typography] | `.fontWeight(.light)` |

### Colour and Dark Mode
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-10 | M | Works in light and dark [dark-mode] | `Color.white`, `Color.black` or a literal as background or text; a `.colorset` with one appearance; `UIUserInterfaceStyle` forced in Info.plist (a Note if the app is locked to one look on purpose) |
| IOS-11 | M | Meaning never rests on colour alone [color] | A red or green dot with no text, symbol or accessibility value |
| IOS-12 | S | Semantic colours keep their meaning [color] | `.separator` as text colour, `.secondaryLabel` as background |
| IOS-13 | S | Right background set [color] | `systemGroupedBackground` family with grouped lists, `systemBackground` family otherwise |
| IOS-14 | S | Never hard-code a system colour's value [color] | Hex or RGB copies of system blue and similar |
| IOS-16 | M | Text contrast at least 4.5:1, or 3:1 for large text [accessibility] | Grey on grey, opacity on text, a dark-mode tint too close to its background |
| IOS-15 | S | Custom colours respond to Increase Contrast [color, accessibility] | RGB literals never change with the setting; a `.colorset` with no High Contrast version. System colours adapt by themselves, and a theme may switch colours itself with `colorSchemeContrast`. Normal contrast that is too low is IOS-16 |
| IOS-17 | S | See-through backgrounds behind text turn solid under Reduce Transparency | A hand-made `.opacity` layer with no `accessibilityReduceTransparency` check. For system materials, check on a device |

SwiftUI's `Color.red`, `.blue` and the other named hues adapt to Dark Mode. Only `.white` and `.black` are fixed.

### Touch and accessibility
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-20 | M | Hit region at least 44x44 pt [buttons] | Small `.frame` on the button itself. Toolbar items get their hit region from the system, so check on screen before reporting those. Apple's absolute minimum is 28 pt, so raise a smaller one when the control matters |
| IOS-21 | M | Icon-only controls have a label [toolbars, accessibility] | `Button { Image(...) }` with no `.accessibilityLabel`. Prefer `Button("Add", systemImage: "plus")` |
| IOS-22 | M | Tappable things are controls [buttons] | `.onTapGesture` used as a button: no press state, no button trait. Use `Button` or `NavigationLink` |
| IOS-23 | S | A gesture is never the only way [gestures, accessibility] | Action reachable only by swipe, long press or `.contextMenu`. **M** for a row swipe or reorder built from `DragGesture` with no other route: VoiceOver gets nothing. Use `.swipeActions` or `.onMove`. `.accessibilityAction(named:)` helps VoiceOver only, so everyone else still needs a visible way |
| IOS-24 | S | Honour Reduce Motion [motion] | Repeating or large movement with no `accessibilityReduceMotion` check |
| IOS-25 | M | A custom slider, rating or dial can be adjusted with VoiceOver | Built from `DragGesture` or taps with no adjustable action. Wrap it in `.accessibilityRepresentation { Slider(...) }` (iOS 15) or add `.accessibilityAdjustableAction`. System sliders and steppers still need a real label, even when it is hidden |

### Navigation and bars
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-30 | M | Title comes from the navigation bar [toolbars] | A large `Text` on top instead of `.navigationTitle`. Never the app name |
| IOS-31 | M | Keep the system Back button and swipe [toolbars, gestures] | `.navigationBarBackButtonHidden(true)` with a custom button |
| IOS-32 | S | Tabs navigate; they never act, hide or disable [tab-bars] | A tab that opens a sheet; `if hasItems { Tab }`; bar hidden on pushed screens |
| IOS-33 | S | Every tab has a short label [tab-bars] | Icon-only tabs |
| IOS-34 | S | Search uses the system field and role [search-fields] | A hand-built `TextField` with a magnifier; `Tab("Search")` without `role: .search` |
| IOS-35 | S | Toolbar symbols have no circle around them [toolbars] | `ellipsis.circle`, `plus.circle` in toolbar items. Use `ellipsis`, `plus` |
| IOS-36 | S | Badges are the system's, and rare [tab-bars, notifications] | A circle drawn over a tab or row: use `.badge(_:)`, or put the count in the accessibility label. An app icon badge that counts anything but unread notifications |

### Forms
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-70 | M | A field error is text next to the field, and VoiceOver hears it [writing, voiceover] | A red border or red text alone. Post `AccessibilityNotification.Announcement` (iOS 17) or move `@AccessibilityFocusState` to the error (iOS 15). Which of the two is your choice; Apple names neither for this |
| IOS-71 | S | Fields say what they hold [text-fields] | No `.keyboardType` for email, numbers or links; no `.textContentType` on sign-in, address and code fields. New passwords use `.newPassword`, SMS codes `.oneTimeCode` |
| IOS-72 | M | Passwords use a secure field and are never filled in by the app [text-fields, entering-data] | `TextField` for a password |
| IOS-73 | S | People can move to the next field and finish without hunting | No `.onSubmit` with `@FocusState` in a form with several fields. `.submitLabel` only names the key. The number pad has no Return key, so it needs a button |
| IOS-74 | S | A label stays when the placeholder is gone [text-fields, writing] | The placeholder as the only label in a form with several fields |

### Modals, alerts and writing
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-40 | M | A destructive choice also offers "Cancel", by that name [alerts] | "Yes" and "No"; a delete with no cancel role |
| IOS-41 | S | Button titles are verbs [alerts] | "Yes", "OK" confirming a delete. Write "Delete Trip" |
| IOS-42 | S | Destructive role where the person did not already choose destruction [alerts] | Missing `role: .destructive`. In an alert that only confirms a deliberate delete, Apple leaves the style off, so do not report that case |
| IOS-43 | M | Unsaved input is not lost on dismiss [modality, sheets] | Form sheet with no `.interactiveDismissDisabled(hasChanges)` and no dialog |
| IOS-44 | S | One sheet at a time [sheets] | `.sheet` inside a sheet |
| IOS-45 | S | Cancel leading, Done trailing [sheets] | Use `.cancellationAction` and `.confirmationAction` |
| IOS-46 | S | No vague waiting text [progress-indicators] | `ProgressView("Loading...")` |
| IOS-47 | S | Section headers in title case [adopting-liquid-glass] | `Section("MY ITEMS")`, `.textCase(.uppercase)` |

### Liquid Glass (iOS 26 and later)
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-50 | S | No custom background behind bars, sheets or popovers on iOS 26 and later; **M** when it hurts legibility [layout, toolbars] | `.toolbarBackground(Color...)`, `UINavigationBarAppearance.backgroundColor`, `barTintColor`, `.presentationBackground` |
| IOS-51 | M | Glass is for controls and navigation, not content [materials] | `.glassEffect()` on cards, rows or backgrounds |
| IOS-52 | S | No glass on glass; group neighbours [adopting-liquid-glass] | Two or more sibling `glassEffect` views without `GlassEffectContainer` |
| IOS-53 | S | Tint one primary action, not every control [color] | `.tint` on each toolbar item |
| IOS-54 | N | Use the system button styles | `glassEffect` on a button instead of `.buttonStyle(.glass)` or `.glassProminent` |

`[adopting-liquid-glass]` is not a HIG page: `https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass.md`. Check custom glass over light, dark and busy content, with Reduce Transparency on.

Standard bars, sheets and controls adopt glass by themselves once built with the current SDK. The best change is often to delete custom chrome.

### iPad
| ID | Level | Rule | In code |
|---|---|---|---|
| IOS-60 | M | Any window size works [layout, multitasking] | `UIScreen.main.bounds`, fixed widths such as `390`, `userInterfaceIdiom` or orientation deciding layout. Use size classes |
| IOS-61 | S | Pointer and hardware keyboard work [pointing-devices, keyboards] | Custom bar buttons without `.hoverEffect`; a standard shortcut such as Command-F reused for something else |
| IOS-62 | M | Typed text and position survive a resize or fold [layout] | `if horizontalSizeClass == .compact { Editor() } else { HStack { Editor() } }`: each branch is a new view, so its `@State` starts empty. Keep the state above the branch, or switch the container with `AnyLayout` (iOS 16) |
| IOS-63 | S | The app comes back where it was left [launching] | A long draft or the open screen kept only in `@State`: gone when the system ends the app in the background. Save drafts in the model, small view state in `@SceneStorage`; never anything sensitive there |

### iPhone Duo (iOS 27.1)

Apple has its own page [designing-for-iphone-duo]. An app that follows IOS-60 and IOS-62 and uses standard bars mostly adapts by itself, so report these only for an app that builds with that SDK, as an **S** unless something is cut off or lost:

- The same content and controls can be reached in every pose. Size classes do most of the work; a separate layout for each pose is rarely needed.
- Toolbar items with a symbol also have a title. Text-only items are allowed, but they and custom views stay in the horizontal bar when the rest moves to the side.
- Left and right safe areas can differ; handle each side.
- An even number of grid columns helps when content is split at the fold. Hand-placed items in the middle stay off the fold with `ReservedRegion`. Alerts, menus and sheets move by themselves.
- Two related views can use `ArrangementView`, outside any scroll view or split view. Closed and in landscape it can show only the first one, so nothing essential lives only in the second.
- Hinge updates are for effects, never for layout.

## Current API names

Recommend a replacement only when the project's deployment target supports it. Apple marks most of these as deprecated in iOS 27.3, so Xcode stays silent for older targets.

| Old | Use | Needs iOS |
|---|---|---|
| `NavigationView` | `NavigationStack`, `NavigationSplitView` | 16 |
| `.tabItem` | `Tab(...)` | 18 |
| `.foregroundColor` | `.foregroundStyle` | 15 |
| `.cornerRadius(n)` | `.clipShape(.rect(cornerRadius: n))` | 13 |
| `.accentColor(_:)` modifier | `.tint` (`Color.accentColor` is fine) | 15 |
| `.actionSheet`, `Alert` | `confirmationDialog`, `alert(_:isPresented:actions:message:)` | 15 |
| `.navigationBarLeading`, `.navigationBarTrailing` | `.topBarLeading`, `.topBarTrailing` | 14 |
| `navigationBarTitle`, `navigationBarItems` | `navigationTitle`, `.toolbar` | 14 |
| `toolbar(_:for:)` for visibility | `toolbarVisibility(_:for:)` | 18 |
| `presentationMode` | `dismiss` | 15 |
| `edgesIgnoringSafeArea` | `ignoresSafeArea` | 14 |
| `UIScreen.main` | The window scene's screen, or traits | 13 |

iOS 26 adds `glassEffect(_:in:)`, `GlassEffectContainer`, `.glass` and `.glassProminent`, `tabBarMinimizeBehavior`, `scrollEdgeEffectStyle` (`.automatic`, `.soft`, `.hard`), `safeAreaBar`, `backgroundExtensionEffect`, `ToolbarSpacer`, `ConcentricRectangle`. iOS 27 adds `toolbarMinimizationBehavior(_:for:)`, `ToolbarOverflowMenu`, `visibilityPriority(_:)` and `TabRole.prominent`.

When building with the iOS 27 SDK, `UIDesignRequiresCompatibility` is ignored, `UIRequiresFullScreen` no longer prevents resizing, and a launch screen is required for submission.
