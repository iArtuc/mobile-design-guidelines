# React Native and Flutter

Checked December 2026. Neither framework has its own design guidelines, but both have a clear standard to meet: the platform the app runs on. Flutter also ships Material 3 and Cupertino widgets; React Native has native controls, `PlatformColor` and, through Expo, native tabs and SwiftUI or Compose views.

**The app may have its own look. It may not have its own behaviour.** Brand colours, type and shapes are fine on both platforms when they come from tokens. Back, dismissal, text scaling, screen readers, pickers and safe areas must work the way each platform's users expect.

First find out what ships: check for `ios/` and `android/` folders, `app.json` or `app.config.*`, and CI. Report a finding for a platform that does not ship yet as a risk for its launch, not as a live bug.

Level: **B** blocker, **M** must, **S** should, **N** note. Platform numbers and reasons are in `ios.md` and `material.md`; load the file for each platform that ships.

## Where the platforms differ

| Topic | iOS | Android |
|---|---|---|
| Back | Chevron in the navigation bar plus edge swipe | System back button or gesture, everywhere, including modals |
| Top-level navigation | Tab bar | Navigation bar; rail on wide windows |
| Main "add" action | Toolbar, trailing side | Floating action button |
| Options for an action | Action sheet | Menu or bottom sheet |
| Delete confirmation | System alert, "Cancel" plus a verb | Material dialog, same wording |
| Brief confirmation | Inline change | Snackbar, with Undo |
| Press feedback | Dim or highlight | Ripple |
| Touch target | 44 pt | 48 dp |
| Text size setting | Dynamic Type | Font size, up to 200% |
| Depth | Little shadow; Liquid Glass on system bars | Surface colour roles, small elevation |

## React Native: what to use

The structure tables in `ios.md` and `material.md` say what each platform expects. In React Native reach it with:

| Need | Use |
|---|---|
| Screens, titles, back, header buttons | `@react-navigation/native-stack` or Expo Router's `Stack`, with `title` and `headerRight` |
| Tabs | Native tabs, see RN-09 |
| Confirmation | `Alert.alert` |
| Edit one value or a short form | A screen with `presentation: 'modal'` or `'formSheet'`. `Alert.prompt` is iOS only |
| Options for an action | `ActionSheetIOS` on iOS, a menu or bottom sheet on Android |
| Share | `Share.share` |
| Button | `Pressable` with a pressed style, `android_ripple` and `accessibilityRole="button"` |

**Which control for which input:**

| The person | Use | Watch for |
|---|---|---|
| Turns something on right away | `Switch`; on iOS in a list row, elsewhere a button that shows its on state | A `Switch` drawn from two views |
| Picks one of a few | A native picker or menu where the platform uses one. For your own rows, a `radiogroup` in which each row has `accessibilityRole="radio"` and `accessibilityState={{ checked }}` | A selected look with no state: a screen reader cannot tell which one is chosen |
| Picks several | `expo-checkbox`, or own rows with `accessibilityRole="checkbox"` and `checked` | The same |
| Sets a rough amount | `@react-native-community/slider` with a label and the value as text | A pan gesture, see RN-15 |
| Picks a date or time | `@react-native-community/datetimepicker` | `mode="datetime"` is iOS only; Android needs a date step and a time step. On Android it opens as a dialog, so mount it only when asked |
| Searches a list | `headerSearchBarOptions` on the native stack | On iOS the list needs `contentInsetAdjustmentBehavior="automatic"` |
| Switches views on one page | On iOS a segmented control. `@react-native-segmented-control/segmented-control` draws an iOS-style copy on Android, so use tabs or chips there | One look forced on both |

## Rules for both frameworks

| ID | Level | Rule | What to look for |
|---|---|---|---|
| X-01 | B | Every action works with VoiceOver **and** TalkBack | Actions reachable only by pan or long press. React Native: `onAccessibilityTap` fires on iOS only, so Android needs `accessibilityActions` with `onAccessibilityAction`, or `onPress` |
| X-02 | M | Every pushed screen has a way back | Android back closes modals, sheets and custom overlays, and steps back inside a multi-page flow held in local state. iOS edge swipe still works. A tab's screen that is also pushed on its own has no back button (a **B** on iOS when the swipe is gone too). A call that replaces the history in the middle of a flow strands the user |
| X-03 | M | Content and controls clear the system bars | Bottom buttons, floating tabs and absolute elements with a fixed `bottom` and no inset. Last list item hidden under a floating button |
| X-04 | M | Text scaling stays on | See the framework tables. Also fixed heights around text, which clip once it scales |
| X-05 | M | Icon-only controls have a label and a role; unnamed main tabs are a **B** | Missing or copied labels; a hint that describes another button; `undefined` or raw enum values read aloud |
| X-06 | M | Touch targets reach 44 pt and 48 dp | Add up size, padding and `hitSlop`. In React Native, `hitSlop` cannot reach outside the parent |
| X-07 | M | Loading, empty and error are three visible states | A screen that fetches and renders only the data; `return null` while pending; an empty list that looks like a failed one; an error with no retry |
| X-08 | M | Both colour schemes work, or the app is deliberately locked to one | Literals that ignore the theme. If locked, the status bar style must still suit every screen |
| X-09 | M | Destructive actions are guarded and named | "Yes" and "No"; no undo and no confirmation |
| X-10 | S | Each platform keeps its own idiom | A floating button or ripple in an iOS build; iOS chevrons or iOS-style switches on Android |
| X-11 | S | System pickers, alerts, sheets and share | Hand-built versions |
| X-12 | S | Every tappable element shows it was pressed | No pressed style |
| X-13 | S | Meaning does not rest on colour alone | Status dots |
| X-14 | S | Reduced motion is honoured | Looping or large movement with no check. Reanimated follows the system setting by default, unless `ReduceMotion.Never` is set; React Native's own `Animated` needs `AccessibilityInfo.isReduceMotionEnabled()` |
| X-15 | S | Close button for modals, back button for pushed screens | An X on a screen that slid in from the side; both at once |
| X-16 | M | The keyboard never covers the focused field or the submit button | Forms with no keyboard handling; a resize that was switched off for one parent and breaks under another |
| X-17 | M | Text contrast at least 4.5:1, large text 3:1 | Light grey text, opacity on text, dark-mode tints |
| X-18 | M | Work that outlives its sheet or screen still ends somewhere | A sheet closes, then awaits an upload: the result, the next screen and the error are all lost. Keep it open until the work ends, or hand the work to something that lives longer |
| X-19 | S | Every control does something | Empty handlers, a menu whose choice is never saved, an icon that looks tappable, a number field that saves only on submit (the iOS number pad has no submit key). **B** when it blocks a main task or saves a different choice than the one shown. A control nobody can reach is a Note |
| X-20 | M | Every sign-in option works on each platform that shows it | Missing iOS entitlement, URL scheme or client ID; an Apple button on Android with no web setup; cancelling reported as an error. **B** when no option works |

## React Native

| ID | Level | Look for | Use |
|---|---|---|---|
| RN-01 | M | `SafeAreaView` from `react-native`: deprecated, iOS only | `react-native-safe-area-context`. Absolutely positioned children still need `useSafeAreaInsets()` added to their offset |
| RN-02 | M | `<Modal>` without `onRequestClose` | Add it; Android back calls it |
| RN-03 | M | `allowFontScaling={false}`, `maxFontSizeMultiplier={1}` | Remove. If a layout truly cannot grow, cap higher and say why |
| RN-04 | M | A header built from `View` and `Text` | The native stack's header options (`title`, `headerRight`, large titles) |
| RN-05 | S | Custom dialog for a simple confirmation | `Alert.alert` with a `cancel` button and a verb such as "Delete Trip". On iOS the `destructive` style is optional when the person already tapped Delete |
| RN-06 | S | `TouchableOpacity` everywhere | `Pressable` with a pressed style, plus `android_ripple` |
| RN-07 | S | `shadow*` props without `elevation`: only `shadowColor` does anything on Android | `boxShadow` (New Architecture, Android 9 and later), or both |
| RN-08 | S | iOS-only props doing the whole job | `tintColor` on `RefreshControl` needs `colors` for Android. `expo-blur` draws a flat tint on Android unless `blurMethod` and a `BlurTargetView` are set (SDK 55 and later), so check legibility |
| RN-09 | S | Hand-built tab bar | Native tabs (`expo-router/native-tabs` in SDK 58; `unstable-native-tabs` in 54 to 57) |
| RN-10 | S | Literal colours where a system colour is meant | `PlatformColor`, `DynamicColorIOS`, or a theme chosen with `useColorScheme` |
| RN-11 | S | `Gesture.Pan()` inside a scrolling list with no `activeOffsetX` or `failOffsetY` | Set them so vertical scrolling still works |
| RN-12 | M | `Dimensions.get('window')` read once, outside the component or in a `StyleSheet`, with nothing listening for changes: the layout keeps its first width after a rotation, an unfold or a window resize | `useWindowDimensions()` in the component, and size-dependent styles inline |
| RN-13 | B | `numColumns` that changes with the width on the same mounted list: `FlatList` throws, so unfolding or rotating crashes the screen. Check that the app can rotate or resize at all | `key={columns}`. It remounts the list, so keep selection in the parent and scroll back to the visible item |
| RN-14 | M | A field error that is only a red border and a `Text`. React Native has no error prop, so nothing is announced when it appears and nothing ties it to the field | Make it heard once: keep the error `Text` mounted with `accessibilityLiveRegion="polite"` for TalkBack and call `announceForAccessibility` on iOS, or move focus to the field. An error added to the label comes after the field's name |
| RN-15 | M | A slider or stepper built from a pan gesture | `accessible`, `accessibilityRole="adjustable"`, `accessibilityValue`, and `increment` and `decrement` in `accessibilityActions` with a handler |
| RN-16 | S | `"orientation": "portrait"` as the reason a layout has no wide version. Large Android screens ignore the lock (see MAT-36), and with the iOS 27 SDK `UIRequiresFullScreen` no longer stops resizing | Layouts that follow the window width, with a maximum width for forms |
| RN-17 | S | Fields that open the wrong keyboard, offer no autofill, or have no way to the next field | `inputMode` or `keyboardType`, `autoComplete` or `textContentType` (which wins on iOS), and `onSubmitEditing` that moves focus. `enterKeyHint` only names the key, and the iOS number pad has none, so give it a visible button |
| RN-18 | S | A long form kept only in `useState`. Changing font or display size recreates the Android activity unless `configChanges` lists it, and the draft is probably lost | Save the draft as it changes; confirm on a device |
| RN-19 | S | A fixed palette that ignores the contrast settings | `AccessibilityInfo.isDarkerSystemColorsEnabled()` for iOS Increase Contrast, `isHighTextContrastEnabled()` for Android high contrast text. Both arrived in 0.77 and could hang before 0.86, so don't hold up drawing for them. `PlatformColor` system colours follow iOS by themselves |
| RN-20 | S | A count drawn over an icon with nothing for screen readers. React Navigation's JavaScript tab bar builds its iOS label from the title and leaves `tabBarBadge` out | Put it in the label: "Messages, 3 unread". With `tabBarBadge`, set `tabBarAccessibilityLabel` |

React Native itself cannot tell where a fold is, and Expo says not to use `expo-hinge` for layout. As a fallback, use two panes in wide windows and keep key controls off the centre. That does not cover a fold that lies flat across or off centre; those need a native module that reads the fold's bounds.

`expo-glass-effect` gives real Liquid Glass on iOS 26 and later and falls back to a plain `View`. Check `isLiquidGlassAvailable()` and make the fallback readable.

## Flutter

| ID | Level | Look for | Use |
|---|---|---|---|
| FL-01 | M | `TextScaler.noScaling`, `textScaleFactor: 1`, `RichText` without `textScaler` | Remove; use `Text.rich` |
| FL-02 | M | `GestureDetector` as a button: no ripple, focus or semantics | `InkWell` in a `Material`, `Card` with `InkWell`, `ListTile`, or a button. In a shared press wrapper, add `Semantics(button: true)` once, there |
| FL-03 | M | `IconButton` or `FloatingActionButton` without `tooltip` | Add it; it is also the screen reader label |
| FL-04 | M | `FutureBuilder` or `StreamBuilder` that never reads `hasError` or `connectionState`. Riverpod 3 retries a provider that throws 10 times by default, so a first-load error can hide behind the spinner for about 38 seconds | Handle all states; set a short `retry` on `ProviderScope` |
| FL-05 | S | `Icons.arrow_back` as `leading` | Leave `leading` out so `AppBar` adds the right one, or use `BackButton` |
| FL-06 | S | Material dialogs, switches and spinners on iOS | `showAdaptiveDialog` with `AlertDialog.adaptive` (its action buttons need adapting too), `Switch.adaptive`, `CircularProgressIndicator.adaptive` |
| FL-07 | S | `WillPopScope` | `PopScope`; the old one blocks predictive back |
| FL-08 | S | Styles repeated per widget | Component themes (`cardTheme`, `filledButtonTheme`) and `ThemeExtension` for the app's own tokens |
| FL-09 | S | `Navigator.pop` with the screen's context inside a dialog | The dialog builder's own context. It only breaks with a nested navigator, so check for one |
| FL-10 | M | `CustomTransitionPage` or `PageRouteBuilder` for ordinary pushed screens: iOS edge swipe is gone | `MaterialPage` or `MaterialPageRoute`; put a custom look in `pageTransitionsTheme`, and keep `CupertinoPageTransitionsBuilder` for iOS |
| FL-11 | M | go_router `context.go` where the user expects to come back; `mounted` or `context` used after `pop` and an `await` | `push` when Back should return to this screen, `pushReplacement` only when it should not; finish the work before `pop` |
| FL-12 | M | Text styles that carry their own colour from another theme, used without `copyWith(color:)` | Leave colour out of the type ramp; the theme adds it |
| FL-13 | S | Reduced motion read only from `MediaQuery.disableAnimations`: iOS Reduce Motion does not set it | Check `MediaQuery.reduceMotionOf` as well (in Flutter 3.50). In older versions read `accessibilityFeatures.reduceMotion` from the view's `platformDispatcher` |
| FL-14 | M | A `TextField` with no controller inside a lazy list: scrolled away, it loses its text while the filter it set stays on | A controller owned by the screen, or keep the field outside the list |

Flutter adapts page transitions, scroll physics, system font and text editing by itself. It does not adapt information architecture, dialogs or button placement.

From Flutter 3.50 the bundled Material and Cupertino libraries are deprecated in favour of the `material_ui` and `cupertino_ui` packages. Accept both import styles, and follow the one the project uses. Never switch a single file: the two sets of classes don't mix, and themes silently stop applying. Material rules for Flutter are in `material.md`.
