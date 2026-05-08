# MissingFileFinder

Because manually checking 300 file parts is definitely how you wanted to spend your evening.

`MissingFileFinder` is a Tkinter desktop app that scans a folder, extracts part numbers from filenames, and tells you what is missing. It also politely points out duplicates and files that forgot to bring numbers at all.

## Version

Current version: `1.2.0`

## What Changed in 1.2.0

1. Promoted from popup-chaos to a proper single-window GUI.
2. Added scan setup controls in one place (folder, total parts, start number, parse mode).
3. Added a summary dashboard: Expected, Found, Missing, Duplicates.
4. Added parse mode options:
- End number only (recommended)
- Any number in filename
5. Added `Copy Missing` to clipboard.
6. Added export to `.txt` and `.csv`.
7. Added basic validation and smarter status messages.
8. Remembers your last settings in `settings.json`, because memory is hard.

## Features

1. Folder picker with browse support.
2. Configurable expected range (`start number` + `total parts`).
3. Missing number detection.
4. Duplicate number detection.
5. Count of files with no numeric part.
6. Scrollable result output panel.
7. Copy/export actions for results.

## Parse Modes

1. `End number only (recommended)`
- Extracts only trailing digits from filename stems.
- Example: `movie_part_042.mkv` -> `42`

2. `Any number in filename`
- Extracts every numeric group in filename stems.
- Example: `ep12_part03_final.mp4` -> `12, 03`

## How To Use

1. Run the app.
2. Click `Browse` and pick your folder.
3. Enter `Total Parts` (must be positive).
4. Enter `Start Number` (integer, usually `1`).
5. Pick parse mode.
6. Click `Scan`.
7. Read the results and pretend this was always under control.

## Running It

```bash
python missingFileFinder.py
```

Double-clicking the script also works on systems where `.py` is associated with Python.

## Export

1. Click `Export`.
2. Save as `.txt` for human eyes.
3. Save as `.csv` for spreadsheets and suspiciously serious reporting.

## Requirements

1. Python 3.x
2. Tkinter (usually bundled with Python)

## Files in Project

1. `missingFileFinder.py` - Main app.
2. `settings.json` - Auto-generated settings file after first successful scan.

## Known Limitations

1. It does not read your mind.
2. Parse mode `anywhere` can over-count numbers in complex names (because it does exactly what you asked).
3. No background threading yet, so very large folders may take a moment.

## License

Use it, fork it, improve it, and spare future-you from filename archaeology.
