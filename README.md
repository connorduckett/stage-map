# Stage Map

A drag-and-drop stage plot editor for church worship teams. Use it to lay out the stage for Sunday services, Christmas, Easter and special events, with figures drawn to scale.

Stage Map is a desktop app for Mac and Windows. Teams share plots through a synced folder. There's also a single-file browser version.

## Download

Go to the [latest release](https://github.com/connorduckett/stage-map/releases/latest) and pick the file for your computer under **Assets**:

| Computer | File | Install |
| --- | --- | --- |
| Mac (Apple silicon) | `StageMap-…-macos-arm64.zip` | Unzip it and drag **Stage Map** into Applications. |
| Windows 10 or 11 | `StageMap-…-windows-x64.zip` | Unzip it and run **Stage Map.exe** inside the folder. Keep the folder together. |
| Any browser | `Stage-Map.html` | Open it in Chrome, Edge, Safari or Firefox. Plots save only in that browser. |

### First launch

The app isn't signed with an Apple or Microsoft developer certificate, so the first launch takes one extra step:

- **Mac:** if macOS says it can't check the app, open **System Settings → Privacy & Security**, scroll down and click **Open Anyway**. Or right-click the app in Finder and choose **Open**. You only do this once.
- **Windows:** if SmartScreen says "Windows protected your PC", click **More info**, then **Run anyway**.

## Share plots with your team

1. Make a folder that everyone has, for example `Stage Map` in a shared iCloud Drive, Google Drive, Dropbox or OneDrive folder.
2. In Stage Map, open **Settings → Plot library** and click **Choose shared folder**. Pick that folder.
3. Everyone else does the same on their computer, choosing the same folder.

Each plot is saved as its own file in the folder, so everyone sees the same plots. Changes show up on other computers as soon as the folder syncs, usually within a few seconds. Figure sizes, the stage size and reference photos are shared too. If two people change the same plot at the same moment, the last save wins.

Plots you made before choosing a shared folder are copied into it. Nothing already in the folder is overwritten.

## Send and back up plot files

- **Send one plot:** open the plot, go to the **Plot** tab and click **Save plot file**. This saves a `.stageplot.json` file you can email or text.
- **Open a plot someone sent you:** click **Open plot file** in the Plots list and pick the file. It's added as a new plot, so nothing you already have gets overwritten.
- **Back up everything:** click **Back up all** in the Plots list. Opening that file later restores every plot in it.

Custom figures go with the plot, along with any sizes you've marked as measured. Reference photos don't.

## What it does

- **Plots for each event.** Each plot has a name, an event type (Sunday, Christmas, Easter, Special event, Other) and a date. You can search plots, filter them by event and duplicate them, so last year's Christmas plot can be the starting point for this year's.
- **Starting layouts.** Start from a Sunday band, Christmas (band, choir risers, strings and brass), Easter (band, brass, cross) or a blank stage.
- **About 55 figures, drawn to scale from above:**
  - **Keys:** Yamaha grand pianos (C7, GC1), Nord Stage 88, Nord Electro 73, organ
  - **Band:** drum kit, drum shield, guitarists, bass, percussion, amps
  - **Vocals and speaking:** vocalists, podiums, choir risers
  - **Orchestra:** a chair and music stand for each instrument, plus timpani, harp and a conductor podium
  - **Audio and video:** wedges, mic stands, cameras, LED walls
  - **Staging:** risers, chairs, tables, a communion table, Christmas trees, flowers, text notes
- **Real sizes over time.** Every size starts as an estimate. Enter the measured width and depth (`5'1"`, `61"` and `5.1` all work), tick **Measured**, and every plot updates. You can also add your own figures.
- **Editing.** Drag, rotate, label ("Jordan · Vox 2"), add notes, lock, duplicate, line figures up, and undo or redo. Positions snap to a 6″ grid.
- **Reference photos.** Add stage photos or orchestra seating charts to a plot, and lay one under the stage as a tracing layer (desktop app and online version).
- **Stage size.** Set your stage's width, depth and curved front edge in **Settings**.
- **Export.** Save a PNG of the plot for printing, or copy a list of everything on the plot for the crew.

## Shortcuts

| Key | Action |
| --- | --- |
| Arrow keys | Nudge 3″ (Shift: 1′) |
| R | Rotate 15° (Shift+R: back) |
| ⌘/Ctrl + D | Duplicate |
| Delete | Remove |
| Shift-click | Select several |
| ⌘/Ctrl + Z | Undo (add Shift to redo) |

## Updates

Click the gear button (or open **Settings → App updates**) to see your version and click **Check for updates**. The app also checks each time it opens (you can turn this off). When a new version is out, an **Update** button appears at the top.

- **Desktop app (1.6.0 and later):** click **Update now**. Stage Map downloads the new version, checks that it starts, then closes, swaps it in and opens again. Your plots stay in their folder. On a Mac, keep Stage Map in your Applications folder so it can replace itself. Older copies (1.5.0 and earlier) open the release page instead: replace those by hand once.
- **Browser version:** back up your plots, download the new file and open it. If your plots don't show up, click **Open plot file** and pick the backup.

## For maintainers

### Run from source

```bash
python3 -m pip install -r requirements.txt
python3 run.py
```

### Build the app

```bash
python3 -m pip install -r requirements-build.txt
python3 build.py
```

The zip goes to `release/`. The build runs the packaged app's self-test before finishing.

### Publish an update

1. Change `APP_VERSION` in `index.html`, e.g. `1.3.0` → `1.4.0`.
2. Set the same version in `version.json`, with today's date and a few short notes.
3. Commit, push to `main`, then tag and push the tag:
   ```bash
   git tag v1.4.0 && git push origin v1.4.0
   ```

GitHub Actions builds the Mac and Windows apps, checks that the tag and both version numbers match, and publishes the release with the two zips and `Stage-Map.html`. The release notes come from `version.json`. Anyone with an older copy is offered the update the next time they open the app.

The icon is drawn by `tools/make_icon.py` (needs Pillow).

## Online version

Stage Map can also run as a hosted Claude artifact. There, plots are saved centrally and everyone with access sees them live.

## License

MIT. See [LICENSE](LICENSE).
