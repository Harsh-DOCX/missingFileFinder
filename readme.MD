# Missing Parts Finder

A simple Python GUI tool to detect missing numbered file parts in a folder (e.g., `file.001`, `video_part_05.mp4`, `archive (23).rar`, etc.).

## Features

- Select any folder via GUI
- Automatically detects numbered parts at the end of filenames
- Finds missing numbers in a sequence
- Clean and user-friendly interface using Tkinter
- Supports various common naming patterns

## Supported Filename Cases (Current)

The script currently detects numbers that appear **at the very end** of the filename (before the extension). Examples:

- `movie_part_01.mkv`
- `data.042.txt`
- `archive15.zip`
- `file23`
- `chapter-007.txt`
- `image 050.jpg`
- `backup_099.backup`

It extracts the **last sequence of digits** in the filename.

### Examples of Detected Numbers:
- `video_part_42.mp4` → detects **42**
- `file (007).rar` → detects **007**
- `document-123.pdf` → detects **123**
- `testfile99` → detects **99**

## Future Improvements (Planned)

More advanced filename parsing will be added in future updates, including:

- Numbers in the middle of filenames (e.g., `part01_of_50.mp4`)
- Multiple number groups in one filename
- Different separators and formats
- Support for padded zeros detection
- Custom regex patterns via settings

## How to Use

1. Run the script (`missingFileFinderinder.py`)
2. Select the folder containing your split/numbered files
3. Enter the **Total Number of Parts** expected
4. The tool will show:
   - Total expected parts
   - Parts found
   - List of missing part numbers (if any)

## Requirements

- Python 3.x
- Tkinter (usually comes pre-installed with Python)

## Installation

No installation or dependencies required. 
Just clone the repo and run the Python file.

```bash
cd C:\Users\userName\path\to\file\folder
python missingFileFinder.py
```

## Note
This is version 1.0 with basic end-of-filename number detection.
More filename patterns and options will be supported in upcoming versions.

Made with ❤️ for power users who deal with split archives, video series, and large file collections.
Feel free to suggest new filename formats you want supported!


---
