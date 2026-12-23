# Placeholder art and text

Items that stay in the mod until better ones replace them. Players see no marker.

- `images.tsv`: placeholder pictures. `confidence` says how sure the sorting is (`high` or `likely`); pictures that could not be judged are left out until a person decides. `shown_in_game` is `fallback` for the DLC-named loading screens, which only appear if the mod's own do not load. `same_picture_as` marks copies and crops: replace the original, then remake the copies.
- `text.tsv`: placeholder lines of localization. `placeholder` is wording from before the house style ([loc-style.md](../loc-style.md), 2026-11-18). `weak` is wording from 18 November to 1 December 2026 that a review marked for rewriting. Text from 2 December on had its own review and is not listed. Plain names, quotations, and text by people or from vanilla are left out.
- Every listed localization file has a `# cwp_placeholder:` comment under `l_english:`.

`python3 .claude/tools/placeholders.py` shows what is still open (`--list` for every item, `--shown` for pictures shown in game). It compares each item with its recorded sha1, so replacing the picture or the wording closes the item: do not edit the lists for that. If you move a picture, update its path in `images.tsv`. When the last line of a file is closed, remove the comment from that file.

Replacement pictures keep the size and format of the old file, need an open licence, and get a line in `credits.txt`.
