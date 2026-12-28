# Futverse — Interface Rebuild Charter

**Status:** design and implementation baseline  
**Branch:** `design/futverse-interface-rebuild`  
**Created:** 2026-12-28  
**Scope:** Android-first, landscape-oriented football management simulator

## 1. Product objective

Rebuild the Futverse experience as one coherent, game-like product. The goal is not a cosmetic reskin or a collection of attractive screens. The goal is a complete interface system in which visual identity, navigation, interaction, data, persistence, accessibility and performance work together.

The interface must feel purpose-built for a football management simulator rather than like a website displayed inside an app. References from football games, strategy games, RPGs, racing games and premium mobile applications may inform patterns, but no product's visual identity or assets should be copied.

## 2. Non-negotiable quality principles

1. **One visible interface owner.** The player must never see the new and legacy interfaces flash, overlap or alternate during startup or navigation.
2. **One predictable navigation model.** Every route has a defined parent, destination, back behavior and state-restoration rule.
3. **Real actions only.** A control is not complete until it is connected to its actual operation and tested. No decorative buttons that imply unavailable functionality.
4. **One source of truth.** UI state is derived from the actual career/game state; presentation must not create competing copies of business rules.
5. **Preserve game behavior.** UI work must not silently rewrite simulation, transfer, competition or save rules.
6. **Progressive migration.** Replace legacy presentation by verified screen flows, with compatibility adapters and regression tests. Do not delete legacy code merely because a new screen exists.
7. **Landscape-first.** Design for the supported horizontal phone/tablet viewport, including short landscape screens, cutouts and system insets.
8. **Performance is part of design.** Large club/player lists must scroll smoothly; expensive artwork and content should be loaded efficiently.
9. **Accessible by default.** Maintain readable text, adequate touch targets, meaningful labels, contrast, non-color status cues and reduced-motion support.
10. **Evidence before completion.** A screen is accepted only after visual review, functional tests and integration checks.

## 3. Product design direction

### Visual personality

- Premium sports-management atmosphere: confident, modern, strategic and immersive.
- Deep forest/graphite backgrounds with controlled green and lime accents.
- Strong editorial typography for club, competition and career identity.
- Restrained gradients, depth and lighting; avoid excessive glass effects, glowing outlines and decorative cards.
- Use real club crests and competition marks only when their provenance and mapping are verified. Unknown assets need deliberate neutral fallbacks, never misleading duplicate badges.
- The same design language should be recognizable across every screen, while each screen has a hierarchy appropriate to its task.

### Visual system to define before broad implementation

- Semantic color tokens: background, elevated surface, primary text, secondary text, accent, positive, warning, negative, informational and disabled.
- Typography scale: display, page title, section title, body, metadata, numeric/statistical and compact table text.
- Spacing scale and landscape grid.
- Shape, border, elevation and focus/selection tokens.
- Icon rules, crest sizes and image aspect ratios.
- Motion tokens: duration, easing, transition type and reduced-motion alternative.
- Component states: default, hover/focus where applicable, pressed, selected, disabled, loading, success and error.

Exact tokens must be validated against real device screenshots and contrast checks before they become permanent.

## 4. Information architecture and primary journeys

### Entry and career flow

1. Splash / startup restoration
2. Main menu
3. Career/save selection
4. Create career
5. Career hub

The startup flow must resolve to exactly one destination. It must not briefly render the legacy web screen before showing the new interface.

### Career hub

The hub should answer at a glance:
- Which club and season are active?
- What is the next match and competition context?
- What needs the player's attention?
- What changed recently?
- Which management actions are most relevant now?

The hub should not become a dashboard full of equally weighted cards. Use clear priority, compact summaries and direct paths to the next task.

### Main management areas

- Club overview and identity
- Squad / player list
- Player profile
- Tactics and formation
- Competitions and standings
- Calendar and fixtures
- Match center / match presentation
- Transfers and negotiations
- Finances and contracts
- Staff and facilities
- News, inbox and notifications
- Statistics and history
- Settings, save management and backup/restore

Each area needs a screen map, state model, loading/empty/error states and defined back behavior before implementation.

## 5. Navigation contract

- A single navigation controller/host owns visible route changes.
- Route identifiers are stable and typed; avoid scattered string comparisons and hidden navigation side effects.
- Every screen declares its entry arguments and return destination.
- Back behavior is deterministic and tested from every primary screen.
- Deep navigation (for example Hub → Squad → Player → Contract) must return to the correct previous context, including scroll/filter state when appropriate.
- Global actions remain discoverable without duplicating navigation bars.
- Dialogs, sheets and confirmation flows are distinct from full-screen routes.
- Startup, resume, process recreation and save loading must restore a valid route without briefly mounting another UI.

**Compatibility boundary:** the legacy WebView may be retained temporarily as a hidden engine/data compatibility layer only if code inspection proves it is necessary and safe. It must not compete as a second visible presentation layer. The migration plan must document its lifecycle, bridge contract and eventual removal criteria.

## 6. Screen design standards

### Tables and large directories
- Stable column alignment and readable numeric typography.
- Clear sorting, filtering and search affordances.
- Fixed/sticky headers where useful.
- Row selection and tap targets large enough for touch.
- Virtualized/lazy rendering for large datasets.
- Explicit empty, loading, no-results and failure states.

### Player and club profiles
- Identity and most important status first.
- Attributes grouped by meaning, not scattered.
- Distinguish confirmed data, unavailable data and derived ratings.
- Actions are contextual and permission/state aware.
- Use charts only when they make comparison or change easier to understand.

### Competition and match screens
- Competition identity, season and stage always clear.
- Standings prioritize position, points and relevant qualification/relegation context.
- Status is not communicated by color alone.
- Match events and statistics have a clear chronology and visual hierarchy.

### Forms and confirmations
- Labels remain visible; placeholders are not the only labels.
- Validation is local and understandable.
- Destructive or irreversible actions require explicit confirmation.
- Preserve entered values after recoverable errors.

## 7. Technical design and implementation boundaries

- Separate presentation, navigation, application logic and data access.
- Compose UI components should render state and emit events; they must not duplicate simulation rules.
- Use repositories/adapters for career, clubs, players, competitions, fixtures, finances and backups.
- Define immutable UI models where practical and make state transitions explicit.
- Keep expensive simulation work off the main/UI thread.
- Use lazy lists/grids and stable keys for large collections.
- Avoid unnecessary recomposition and repeated asset decoding.
- Cache and provide fallbacks for crests, flags, fonts and other media.
- Do not introduce a second source of truth for saves or career state.
- Keep backup/restore transactional, validated and recoverable.

## 8. Required validation

### Visual
- Review every primary screen at supported landscape dimensions.
- Check alignment, clipping, truncation, contrast, text scaling and visual consistency.
- Compare screenshots against approved references and the design system.
- Inspect animation timing and reduced-motion behavior.

### Functional
- Tap every visible control.
- Verify all routes and back-stack paths.
- Verify filters, sorting, search, selection and contextual actions.
- Test loading, empty, success and error states.
- Verify dialogs and cancellation paths.

### Persistence and lifecycle
- Create, save, close, reopen and continue careers across multiple season transitions.
- Test process death and app restart.
- Test backup export, preview, restore, invalid files and interrupted restore.
- Verify UI route/state restoration does not duplicate or corrupt game state.

### Performance and compatibility
- Test large player/club lists and long-running careers.
- Measure startup, frame stability, memory and main-thread work.
- Test supported Android versions, device aspect ratios, system insets and immersive mode.
- Run automated tests plus emulator/device smoke tests.

## 9. Delivery gates

A phase is not complete merely because code compiles.

- **Gate A — Audit:** source paths, startup, routes, legacy/new UI ownership, screen inventory and current tests understood.
- **Gate B — Design foundation:** approved design tokens, navigation map, screen templates and reusable components.
- **Gate C — Vertical slice:** one complete flow from menu → save selection → career hub → one management area, with real data and back navigation.
- **Gate D — Screen migration:** remaining primary screens migrated and legacy visible UI removed only after parity checks.
- **Gate E — QA:** functional, visual, persistence, lifecycle, accessibility and performance checks.
- **Gate F — APK:** reproducible build, install and launch verified; artifact metadata and limitations disclosed.

## 10. Constraints to preserve

- The game remains landscape-first.
- The global senior first-team squad maximum is 26 players per club. This is a roster rule, not a competition registration rule; do not start a competition-specific registration research task as part of UI work.
- Existing simulation and save behavior must be protected by tests while the interface is rebuilt.
- No user career save should be read, overwritten or used as a test fixture. Use synthetic disposable careers for validation.
- Do not merge this work into `main` or the release candidate without explicit approval.

## 11. Immediate execution sequence

1. Inspect the current `main`, release candidate, native reconstruction and V18 UI branches; compare ancestry and identify the actual source package used by build workflows.
2. Reconstruct a reproducible working source tree from the checked-in base archive and documented patches.
3. Inventory every visible screen, navigation entry point, bridge callback and legacy route.
4. Identify and reproduce the startup flash / mixed-route defect before changing presentation.
5. Build the design system and a single navigation owner.
6. Implement one end-to-end vertical slice and prove it with tests.
7. Expand screen-by-screen, maintaining regression coverage.

**Current status:** charter created. No production UI screen has been changed by this document, and no APK is claimed as rebuilt or validated.
