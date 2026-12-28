# Futverse — interface implementation audit

**Date:** 2026-12-28  
**Working branch:** `design/futverse-interface-rebuild-native`  
**Base:** `rebuild/second-major-native-mobile`  
**Status:** first integration defect isolated; regression guard added; full migration remains in progress.

## 1. Verified cause of the mixed-interface behavior

Static inspection of `scripts/apply-native-shell-integration.py` found three concrete causes:

1. The WebView was attached as the visible content root first, while the native Compose shell started with `View.GONE`. The native launcher was only shown after the JavaScript page-ready callback. This allowed the legacy screen to appear before the native screen.
2. The page-ready callback explicitly hid the native shell and set the WebView alpha to 1 when the PWA was not in its launcher state. Opening a career therefore switched presentation ownership back to the old interface.
3. `runLegacyShellAction` and `showLegacyMenuAction` hid Compose and revealed the WebView before invoking legacy actions. This made a new-screen action capable of navigating into an old screen.

These are source-level findings from the reconstruction script, not assumptions based only on the reported visual symptom.

## 2. First corrective change on this branch

The shell integration generator now:

- Sets the WebView alpha to zero before attaching it to the root.
- Removes the hidden WebView's descendants from accessibility navigation.
- Keeps the WebView available for legacy engine/data bridge execution.
- Makes the Compose shell visible immediately and shows the native launcher before page readiness.
- Keeps the WebView transparent after page readiness, regardless of whether the PWA reports its own launcher state.
- Executes legacy engine actions behind the native shell instead of revealing the legacy presentation.

The intent is to establish one visible presentation owner: Compose. The WebView is a temporary compatibility runtime, not a second visible UI.

## 3. Regression guard added

`tests/native-shell-integration.test.cjs` now asserts that the generated Android Activity:

- Starts the WebView transparent.
- Removes hidden WebView content from accessibility navigation.
- Shows the native shell before the legacy document is ready.
- Keeps legacy actions behind Compose.
- Does not hide Compose or reveal the WebView through the shell-action methods.

## 4. Important incomplete flows — do not release yet

The first shell correction is not a complete interface migration.

- Career creation is still invoked through the legacy `createCareer` bridge. Because the WebView is now hidden, the native career-creation form and its input contract must be implemented before this action can be considered complete.
- The current native migration covers only a subset of career destinations. The remaining squad, player, tactics, transfers, finance, staff, facilities, match and other flows require a complete route inventory and native screen parity.
- The native back stack, route restoration after process death, and all bridge callbacks still require end-to-end validation.
- Save/restore, season transition persistence, and the actual APK must be tested against disposable synthetic careers. Personal career files must not be accessed for testing.

## 5. Next implementation sequence

1. Reconstruct the exact source tree used by the Android build.
2. Inventory every PWA route, action, dialog, bridge callback and data contract.
3. Implement native career creation and verify it opens a real career without exposing the legacy UI.
4. Establish typed route/state ownership and a deterministic back stack.
5. Build the shared design system and migrate remaining screens by complete user journey.
6. Add screen-by-screen functional and visual regression tests.
7. Run the full reconstruction workflow, compile, install and exercise the APK in an emulator.
8. Deliver an APK only after the migration and regression gates pass.

## 6. Data handling

No personal career save, private account data, token or secret was read or used. All future save testing must use generated disposable fixtures. No release branch or `main` branch was changed by this work.

## 7. Validation status

- Source-level root cause identified: **yes**.
- Shell generator updated on the isolated design branch: **yes**.
- Regression assertions added: **yes**.
- Reconstructed Android source generated after this patch: **not yet**.
- Automated test suite run against generated Android source: **not yet**.
- APK rebuilt or installed: **not yet**.
- Full UI migration: **not complete**.


## 8. Shared native design-system foundation added

A reusable Compose design-system source was added at
`patches/native-design-system/NativeDesignSystem.kt` and is copied into the
reconstructed Android project by the CI workflow after the Compose foundation
is installed.

The foundation defines semantic colors for backgrounds, surfaces, borders,
primary/secondary text, accent, positive, warning, negative, informational and
disabled states. It also centralizes landscape page spacing, component gaps,
radii, touch-target minimums and type sizes.

Reusable primitives currently included:
- `FutversePageSurface`
- `FutverseSectionHeading`
- `FutversePanel`
- `FutverseStatusTag`
- `FutverseMetric`
- `FutversePrimaryButton`

A source-contract test verifies that the tokens and reusable primitives are
present, that the primary button respects the minimum touch target, and that
text components provide bounded overflow behavior. This is a foundation, not
a claim that every existing screen has already been migrated to the tokens.

The workflow now installs the design-system source and runs its focused test
during reconstruction. The change is isolated to
`design/futverse-interface-rebuild-native`; no release branch is modified.
