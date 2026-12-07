# Stage Map

A drag-and-drop stage plot editor for church worship teams. Use it to lay out the stage for Sunday services, Christmas, Easter and special events, with figures drawn to scale.

It's a single HTML file. It needs no install, build step or server.

## Download and run

1. Go to the [latest release](https://github.com/connorduckett/stage-map/releases/latest) and download **Stage-Map.html** under Assets.
   ([Direct download link](https://github.com/connorduckett/stage-map/releases/latest/download/Stage-Map.html). This link always gets the newest version.)
2. Open it in Chrome, Edge, Safari or Firefox.

Plots are saved in the browser you open it in. If you use a different computer or browser, you won't see those plots, and clearing your browser data deletes them. Use plot files to share and back up your plots.

## Share and back up plots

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
- **Stage size.** Set your stage's width, depth and curved front edge in the **Stage** tab.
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

Open **Settings → App updates** to see your version and click **Check for updates**. The app also checks each time it opens (you can turn this off). When a new version is out, an **Update** button appears at the top. It walks you through backing up your plots and downloading the new file.

If your plots don't show up after you open the new file, click **Open plot file** and pick the backup.

### Publishing an update (maintainers)

1. Change `APP_VERSION` in `index.html`, e.g. `1.2.0` → `1.3.0`.
2. Set the same version in `version.json`, with today's date and a few short notes.
3. Commit and push to `main`. Anyone with an older copy is offered the update the next time they open the app.
4. Create a release with the app attached as `Stage-Map.html`:
   ```bash
   cp index.html /tmp/Stage-Map.html && gh release create v1.3.0 /tmp/Stage-Map.html --title "Stage Map 1.3.0" --notes "What changed"
   ```

## Shared version

When the app is hosted as a Claude artifact, plots, figure sizes and the stage size are saved centrally. Everyone with access sees the same plots, and you can upload stage photos and seating charts to trace over. The downloaded file has none of these: it saves only in your own browser, and photo uploads are turned off.

## License

MIT. See [LICENSE](LICENSE).
