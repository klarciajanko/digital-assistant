# Design guidelines

## Owner-approved direction

Application launcher (like phone home screen) + modular dashboard (questionnaire concepts B and C). Inspired by Apple applications, Spotify and Google Chrome. Colourful icons explicitly selected, not monochrome theme-accent-only icons. Theme controls surrounding surfaces, text and navigation. Visual hierarchy and reduced clutter take priority over maximising visible features. Some scrolling is fine. Owner did not specify exact homepage content; make it curated and configurable, not mandatory every feature.

### What did not work

- V0.4 Sage appearance liked and working, but cards took too much space, everything bordered, mixed icons, editing controls visible constantly.
- V0.5 compact horizontal cards and Manage mode improved density but still felt chaotic: wall of identical buttons, duplicate Recently used/Favourites, little hierarchy and all elements full width.
- V0.6.1 is substantially different: icon-led flat launcher, labels underneath, selective grouped surfaces, optional sections. Owner said good other than Manage-mode screenshot. Do not revert to previous design or redesign globally without a clear reason.

## Visual rules and current source

- Use distinctive rounded-square colourful app icons with white glyphs, concise readable labels; built-in colour mapping in `app/dashboard.py::APP_COLOURS`. Category-based colours for shortcuts; explicit saved emojis retained. `app/icons.py` draws icon pixmaps; no new external icon package needed for current implementation. Avoid mixing random native icons and emoji for built-ins.
- Flat launcher tiles with hover/focus feedback; don't draw a persistent border around every action. Separate large grouped surfaces for information (notes/workspaces/agenda), simple navigational sidebar, strong section headings, muted metadata. Hide empty sections where appropriate. Show editing controls only in Manage or management pages; no overlap or hidden controls that cannot be reached via keyboard.
- Four current themes in `app/theme.py::THEMES`: Soft Dark (default; bg #292c36, accent #c0a9f5), Clean Light (#f5f6fa, #6a469f), Sage (#e8eee8, #37684a), Midnight Blue (#202c40, #a3c8ff). Keep all, apply instantly and persist; use central tokens rather than scattered colours. Sage has been used in owner screenshots; do not change actual preference. Colour contrast and focus should be tested across all four.
- Current font selection `main.py`: Segoe UI Variable Text → Segoe UI Variable → Segoe UI → Noto Sans → DejaVu Sans → app fallback, 10pt app font, QSS sets specific pixel sizes. Owner previously disliked font and overly dark UI; keep legible native Windows typography, avoid stylised type. Provide future adjustable font size at V0.12, but test scaling now.
- Current main window 1120×720 default, 760×500 min, sidebar 166px expanded / 58px collapsed. Launcher uses 3–8 columns based on available width (`width // 112` clamped), 46px icons, 108px maximum label width, tile minimum 96px and maximum width 128px. Notes/workspaces use horizontal grouping at available width >=750, stacked otherwise. These are implementation facts, not mandatory permanent dimensions; fix overlap by layout sizing, not clipping text. Test at minimum, laptop typical width, expanded/collapsed, larger external monitor, DPI/text scaling. Do not rely on fixed pixel geometry alone.
- Home preferences currently Quick actions, Workspaces, Pinned notes, Favourites, Recently used (off default). Hide does not delete. Search remains independent of visibility. Use clear empty, loading, error, disconnected states. Future calendar widget needs its own preference. Do not put all future tools in sidebar or homepage; Tools categories Personal, Development, System. System currently empty and omitted.
- Quick tasks: small popup (Calculator, Karaoke, Google Workspace, activity logger, quick note, future quick event and clipboard). Complex tasks: main window/page or sufficiently sized view (Workspaces, Calendar, Git, PC, network, PDF, OTJ wizard, notes manager). Current notes manager/OTJ remain larger modal dialogs; embedding them is a future option, not a requirement of V0.6.1. Proposed quick event width ~420–480px, not rigid. Fit screen, keyboard tab order, sensible default button, escape/cancel, no surprise external actions.
- Accessibility: accessible names for action/pin/edit controls, keyboard Enter/Space for launcher, visible focus, labels not colour alone, readable contrast, no audio-only feedback, no clipped wrapped labels. Check screen readers and Windows scaling before V1.0. Keep memory/battery overhead low, especially on laptop.

## Known current layout defect

Owner's 12 Dec Manage screenshot shows Google Workspace two-line label riding against/overlapping bottom edge of blue icon, while other single-line labels and stars align differently. User otherwise happy. Likely tile/label height allocation or layout compression; inspect `MainWindow.launcher_tile`, `launcher_grid`, `tool_section`, `section`, theme QSS and geometry on Windows. Root cause not yet proved. Reserve enough label height for two lines, ensure separate non-overlapping icon/label/pin controls, retain compact normal mode. Avoid simply truncating name or changing font globally. Test real rendered geometry and screenshot, not just button existence. See Known Issues.

## V0.6 questionnaire record

| Question | Owner response |
|---|---|
| General interface style | Application launcher — similar to a phone home screen |
| Current problems | Too many borders and boxes; too much stuff visible; everything looks same; lack of visual hierarchy |
| Homepage contents | No preference |
| Scrolling | Some scrolling fine |
| UI inspirations | Google Chrome, Spotify, Apple applications |
| Tool presentation | Depends: quick actions in popups, complex tools in main window |
| Calendar use | Annual leave, birthdays, social events, travel/holidays |
| Accounts | Just personal Google account |
| Features | Quick create; today; upcoming; reminders/desktop notifications |
| Presets | Birthday annually; full day off; half day AM; half day PM; multi-day holiday; appointment; university deadline; social event |
| Quick-add method | Small popup with a few fields |
| Visible fields | All-day toggle; start/end time; name; date |
| Default duration | 1 hour |
| V0.6 priority | All three equally (fast events, improve UI, useful dashboard) |
| Ambition | Large update; happy to test and debug |
| Additional | Mix of B modular dashboard and C app launcher; later explicitly colourful icons |

## Calendar UX (approved requirements + proposed details)

Home: quick-action New event icon; Your day grouped card showing today and coming up; no fake data; optional widget. Calendar page: today/upcoming list, small month navigation/date picker, open in Google Calendar, add event. Example events in past prototypes were illustrative only. No full weekly editor. Quick popup: choose preset, title/date/time/all-day prominent, recurrence and location/description/reminders under More options; holiday first/last dates, annual birthday indicator, half-day configurable, no need for advanced choices every time. Preset selection may apply title/time/colour/reminder; exact colours, naming and leave hours TBD. Keep current edit controls discoverable and not always visible. Calendar needs optional disconnected state and setup guidance, not forced login.
