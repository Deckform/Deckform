<p align="center">
  <img src="https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/deckform.jpg" alt="" width="76">
</p>

<h1 align="center">Deckform</h1>
<p align="center"><b>Four layouts for Anki Desktop. One familiar review routine.</b></p>
<p align="center">
  <a href="https://github.com/Deckform/Deckform/releases/download/v1.3.0/Deckform-1.3.0.ankiaddon"><b>Download v1.3.0</b></a> ·
  <a href="https://github.com/Deckform/Deckform#install">Install</a> ·
  <a href="https://github.com/Deckform/Deckform/issues">Report an issue</a> ·
  <a href="https://ko-fi.com/deckform">Support on Ko-fi</a>
</p>

![Folio shows illustrated covers and study counts for four decks](https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/Deckform-04-Folio.png)

Find a deck inside a collapsed folder with **⌘F** or **Ctrl+F**. See what’s due, start a study session, or switch from a familiar list to an illustrated bookshelf. Anki still handles your cards, scheduling and grades.

## Install

1. Download [**Deckform-1.3.0.ankiaddon**](https://github.com/Deckform/Deckform/releases/download/v1.3.0/Deckform-1.3.0.ankiaddon) from the [release page](https://github.com/Deckform/Deckform/releases/tag/v1.3.0).
2. In Anki Desktop choose **Tools → Add-ons → Install from file**, then select the downloaded file.
3. Restart Anki. On **Decks**, click or drag the slider at the top right to switch layouts. Arrow keys also work when the slider has focus.

Requires Anki Desktop 26.11 or later. Tested on macOS with 26.11. Other platforms and releases are unverified. Only enable one copy at a time. Disable Deckform under **Tools → Add-ons** and restart to restore the original appearance. Back up the add-on’s `user_files` folder before removing it or changing distributions.

## Four layouts

| Classic · Expandable deck list | Studio · Selected deck and Study Now |
|---|---|
| ![Classic](https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/Deckform-01-Classic.png) | ![Studio](https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/Deckform-02-Studio.png) |
| **Folio Index · Illustrated list** | **Folio · Bookshelf** |
| ![Folio Index](https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/Deckform-03-Folio-Index.png) | ![Folio](https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/Deckform-04-Folio.png) |

Screenshots use a test collection. All four layouts are free. Deckform is an independent project built with AI assistance. It has no tracking or remote scripts. [Optional tips on Ko-fi](https://ko-fi.com/deckform) help fund maintenance and new cover art.

<details>
<summary><strong>See the color wheel and dashboard controls</strong></summary>

| Choose a layout and color | Choose where each tool appears |
|---|---|
| ![Appearance](https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/appearance.png) | ![Customize](https://raw.githubusercontent.com/Deckform/Deckform/main/screenshots/customize.png) |

</details>

## Feedback

[Open an issue](https://github.com/Deckform/Deckform/issues/new) with your Anki version, operating system, layout, steps to reproduce and any other interface add-ons you use. Remove private deck names and personal information from screenshots.

<details>
<summary><strong>Study tools, shortcuts and privacy</strong></summary>

## Appearance and dashboard

Click the color circle above the slider on Decks. The wheel angle sets hue. The rings select Classic, Studio, Folio Index and Folio from outside to center. Arrow keys change hue or ring while the wheel has focus. Choose Apply or press Enter. Escape cancels. Original color restores automatic theme accents. Shared accents cover the toolbar, deck list, overview, reviewer buttons, Deckform dialogs and native Browse controls. The Browse editor toolbar and label colors follow the theme. Note contents and card templates keep their own formatting.

Drag a dashboard item to another item or to the Left, Center or Right drop areas that appear at the bottom. Launchpad moves the item off the dashboard. Hide removes it from the dashboard, keeping an existing Launchpad copy. Choose a layout under Customize → Layout to reset positions.

Customize → Appearance → AMBOSS home widget allows the optional third-party widget to appear if AMBOSS has it enabled. This switch only controls display of the known home widget on Decks. It does not change AMBOSS settings or network behavior. Customize → Tools controls the independent Qbank link.

## Study tools

Click today’s count for the breakdown and streak. Command-F on Mac or Ctrl-F elsewhere searches for decks. Command-Shift-L or Ctrl-Shift-L toggles Launchpad on Decks even if the grid button is hidden. In Customize → Tools, check Dashboard and Launchpad independently. Clearing both boxes hides a tool. Drag the dotted handles to reorder actions, or focus a handle and use the arrow keys. AMBOSS Qbank is off by default. Customize → Layout offers Split, Inline and Centered headers, a numbered clock and a personalized greeting. Save to apply. The Study and Appearance tabs control review feedback, progress, notifications, timer lengths, drafts, Browse styling, sync status, motion and scheduling.

- Search builds an index from the current deck tree on demand, including folded descendants. It displays the first 50 matches.
- Daily totals use top-level counts. The background streak query runs only when the summary is opened. It checks for graded answers on consecutive days ending today or yesterday, using the current Anki day cutoff.
- Session progress is an estimate based on answered cards and remaining queued counts. The queue can change as cards return. Progress skips unsupported reviewer versions.
- Deck notes are plain text under user_files, keyed by a hash of the local profile path and by deck ID. Moving or renaming the profile changes that path. Notes are outside Anki’s collection and sync. Draft card prefills the first field in the standard Add window for a regular deck. You control saving. The default model is Basic with a fallback to a standard current model with at least two fields.
- The Pomodoro timer waits for manual start of the next phase. The AMBOSS shortcut opens its Qbank in your external browser only on request, without transmitting card content. It does not authenticate or call an account API. Sync indicators listen to native events and never initiate sync.

</details>

<details>
<summary><strong>Developer guide, build and test results</strong></summary>

## How it works

- The add-on registers Anki’s webview_will_set_content and webview_did_receive_js_message hooks. It accepts theme changes from the top toolbar while Decks is active and study commands from the deck browser.
- decks.js decorates Anki’s existing rows. The gears, collapse controls, displayed counts, string deck IDs and native drag handlers stay attached. Anki renders and escapes deck names. The additional labels are in English.
- Studio previews a deck locally. Overview calls Anki's open command. Study Now selects the deck through aqt.operations.deck, starts Anki's timebox and enters the native reviewer. Anki handles scheduling, edits and grades.
- Folio selects from 20 packaged SVGs using local keyword matching on the deck name and then its ancestors. Opaque names get a stable fallback based on deck ID. No card content is inspected for cover choice. No dependencies are fetched. There is no analytics or telemetry.
- The reviewer bottom bar gets styles. The card webview, templates, review intervals and note fields are untouched by the theme.
- This version targets Anki Desktop 26.11 on macOS. Other platforms and releases are unverified. Anki UI changes and other add-ons that restructure the deck browser may conflict. Use one deck layout add-on at a time.

## Build

Run `python3 build.py` from the extracted source directory. The standard library builds two archives under outputs. The .ankiaddon includes unminified source with __init__.py at the archive root and is the file for local installation or an eventual AnkiWeb upload. The source ZIP additionally includes the build and integration test scripts. See [Anki's sharing guide](https://docs.ankiweb.net/addons/sharing) and [hook documentation](https://docs.ankiweb.net/addons/hooks-and-filters).

## Isolated integration test

Run only as a standalone process with a matching Anki 26.11 Python environment. The test creates a fresh temporary profile and installs the built package there. It uses Qt's offscreen platform and needs permission to run Anki's localhost media server. It avoids the normal single-instance handoff and disables startup update checks. It creates synthetic cards in the test profile and captures only the offscreen test window. Test images are written into work. The temporary profile stays in the OS temporary directory for inspection.

For the macOS 26.11 app bundle used in testing, run from the source directory after building.

```sh
A=/Applications/Anki.app/Contents
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$A/Resources/app_packages" \
  "$A/Frameworks/Python.framework/Versions/3.13/bin/python3" -u smoke.py
```

The test exercises package installation, mixed counts, theme selection and persistence to disk, nested decks, options, overview, Study Now, a recorded native rating, shortcuts, light and night colors, a narrow window and long deck names. It uses timer-based waits, so a slow machine may need a longer delay.

Run the same command with one optional argument per invocation for additional tests.

- `--interactions` checks wheel input with Qt pointer events, the AMBOSS display toggle using an inert marker, simulated home drags, Browse search and theme changes, automatic cover selection and hover motion.
- `--features` checks search, summary, tour, timer, dual placement, simulated reordering, the Launchpad shortcut, all three header arrangements at two widths, preference changes, deck note persistence, draft creation, Browse styling and simulated sync status. It never invokes AnkiWeb or AMBOSS.
- `--large` checks 120 deck rows in all four layouts, scrolling to the last deck and opening its native options menu.
- `--bench` compares warm DOM creation and forced layout on synthetic rows inside Qt WebEngine. Two warm-ups precede 11 samples per variant. Median times in milliseconds in the macOS 26.11 test environment follow.

| Rows | Base table | Classic alone | Classic with default dashboard |
| ---: | ---: | ---: | ---: |
| 8 | 1.0 | 1.6 | 1.7 |
| 100 | 9.7 | 9.5 | 9.5 |
| 500 | 49.0 | 27.8 | 27.2 |

These timings exclude startup, collection queries, paint, scroll and reviewer latency. Large tree layouts defer work on offscreen groups. The base table is reconstructed from Anki markup in the same webview. This is a component benchmark only. Results vary by system.

</details>

## License

Deckform code and artwork are available under the GNU Affero General Public License, version 3 or any later version. See addon/LICENSE. Distributed without warranty. Anki itself is distributed separately.
