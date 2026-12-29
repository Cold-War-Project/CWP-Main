# Leader Face Designer

A desktop app (Windows and Linux) for making Victoria 3 portrait DNA: shape a face from a photo or with sliders, see it as the
game draws it, and export it as a `common/dna_data` entry, a DNA string, or a row for `tools/portraits/faces.tsv`.
What a user reads is `README.txt`, which goes into the downloads.

- **Build:** `npm install`, then `npm run build` (from Linux; needs `zip`) writes both downloads to `dist/`. `npm start` runs it from here.
- **Never add game files or photos.** The app reads heads, hair and palettes from the user's own Victoria 3 at run time.
- `app/main.js` finds the game, serves its files to the window, and opens dialogs. `app/ui/`: `pdx.js` reads script, `.mesh`,
  `.anim` and `.dds`; `genes.js` holds the gene list and the DNA formats; `model.js` builds the head; `view.js` draws it (a port of what the
  portrait shader does); `solver.js` turns a photo into sliders; `app.js` is the window.
- `app/ui/expression.json`: averages over about 2,200 portraits that take the expression out of a photo. No picture or person in it.
- **Checks** (need a game folder and a photo): `LFD_GAME=<game> PHOTO=<jpg> STEPS=checks/roundtrip.js LFD_TEST=checks/drive.js npx electron app`.
  `tour.js` takes screenshots, `roundtrip.js` exports and reopens the game's own characters, `photos.js` tries women and bad pictures (it wants a gray `/tmp/flat.png` and a two-person `/tmp/two.png`).
  `fixes.js` covers ways to lose work.
  `windows.js` runs in the "Face designer" workflow against the packaged Windows app, which has no game files there.

## DNA format

A DNA string is base64: 12 color bytes (hair, skin, eye: x, y, x, y each), then four bytes per gene (template index, value, twice) in
the order of the gene files, accessories last. 432 bytes is the current form; 428 is the older one without `gene_asian_east`.
