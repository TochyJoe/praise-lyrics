# Praise Lyrics

Live lyrics for the church wall. Praise Lyrics follows the slide that is live in ProPresenter 7 and draws it as big,
moving lyrics. The lyrics go to Resolume over NDI ("Praise Lyrics"), and Resolume puts them on the LED wall.

## Using it

- **Start:** double-click the **Praise Lyrics** icon on the Desktop or in the Start menu. The control page opens in the
  browser (http://localhost:8777). Starting it twice just opens the control page again.
- **Stop:** the power button at the top right of the control page.
- **The control page:**
  - **Live** shows what the wall shows. Here you pick the part of the service, turn big lyrics and the top line on
    or off, and tap the tempo.
  - **Looks** has a small picture of every look. Point at one to see it move, and click it to use it.
  - **Setup** has the band input, Resolume, the screen size, the names in highlight and the ProPresenter connection.
- **ProPresenter** must have its network on (ProPresenter, Settings, Network, Enable Network). Praise Lyrics finds the
  port by itself.
- **If something goes wrong:** look in the `logs` folder. `praise-lyrics.log` says what happened and when.
  `tools\Start with window.bat` starts Praise Lyrics with a window that shows the same notes as it goes.
- **If the icon is missing**, or the folder or Python moved: double-click `tools\Make shortcuts.vbs`.

## What is in this folder

| | |
|---|---|
| `praise_lyrics.py` | The app. It follows ProPresenter, serves the control page, draws the wall and sends it over NDI. |
| `music.py`, `scenes.py` | They listen to the band: the tempo, how full the sound is, and the moments in the song. |
| `resolume.py` | Drives Resolume: the Praise & Worship decks, the intro clips, and the effects that follow the band. |
| `web/` | The control page (`control.html`), the look engine (`engine.js`), the wall page, fonts and pictures. |
| `settings.json`, `learned.json` | What was chosen on the control page, and the timing learned for each song. |
| `assets/` | The Praise Lyrics icon. |
| `tools/` | The shortcut maker, the start-with-window file, and test tools (below). |
| `Backups/` | A copy of the files from before each install, for a quick rollback. It stays on this laptop only. |
| `DCHQ Songs v2 work/` | The ProPresenter song library clean-up, and the service lists. |
| `Archive/` | Old designs, old versions and old tools. It stays on this laptop only. |

## For whoever changes it

- New versions are made and tested in a copy under `%LOCALAPPDATA%\PraiseLyrics\dev-x.y`, and only then copied here.
  Never install during a service.
- Test tools, all on this computer only:
  - `tools/control_test.py`: a test copy's control page on its own app logic. It uses no ProPresenter, NDI or Resolume.
  - `tools/serve_dev.py`: serves a test copy's web folder for test pages (for example a lookbook).
  - `tools/wall_bench.py`: measures how smoothly a web folder draws the wall.
  - `tools/serve_recordings.py` with `listen.html`: what the band listener heard in a recording.
  - `tools/scenes_offline.py`, `tools/scenes_report.py`: run the band listener over a recording and summarise it.
  - `tools/resolume_clean.py`: tidies the Resolume composition.
- Needs Python 3.11 with numpy, Google Chrome or Microsoft Edge (the wall is drawn in a hidden browser), and the NDI
  runtime.
