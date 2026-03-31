# MissingFileFinder

A simple Python GUI tool to detect missing numbered file parts in a folder
(e.g., `file.001`, `video_part_05.mp4`, `archive (23).rar`, etc.).

---

## 🚀 Version 1.1.0 (Latest)

### ✨ What's New

* Fully converted to **GUI-based tool (Tkinter)**
* Removed terminal dependency completely
* Added:

  * File dialog for folder selection
  * Input dialogs for user input
  * Message boxes for results
  * Scrollable output display
* Now supports **double-click execution** (no terminal needed)

👉 See full updates in Releases section

---

## ✨ Features

* Select any folder via GUI
* Automatically detects numbered parts at the end of filenames
* Finds missing numbers in a sequence
* Clean and user-friendly interface using Tkinter
* Works without terminal (pure GUI experience)

---

## 📂 Supported Filename Cases

The script detects numbers that appear **at the end** of filenames:

* `movie_part_01.mkv`
* `data.042.txt`
* `archive15.zip`
* `file23`
* `chapter-007.txt`
* `image 050.jpg`
* `backup_099.backup`

### Examples:

* `video_part_42.mp4` → **42**
* `file (007).rar` → **007**
* `document-123.pdf` → **123**
* `testfile99` → **99**

---

## 🖱️ How to Use (Updated)

### ✅ Method 1: Double Click (Recommended)

1. Locate `missingFileFinder.py`
2. Double-click the file
3. The GUI will open
4. Select your folder
5. Enter total number of parts
6. View results in the window

---

### 🧑‍💻 Method 2: Run via Command Line

```bash
python missingFileFinder.py
```

---

## 📦 Requirements

* Python 3.x
* Tkinter (comes pre-installed with Python)

---

## ⚙️ Installation

No installation required.

```bash
git clone https://github.com/your-username/repo.git
cd repo
python missingFileFinder.py
```

---

## 📌 Notes

* This tool now works completely without terminal interaction
* Designed for ease of use for non-technical users
* Just double-click and use

---

## 🔮 Future Improvements

* Numbers in the middle of filenames
* Multiple number groups support
* Custom regex patterns
* Advanced filename parsing

---

Made with ❤️ for power users dealing with split files, archives, and media collections.
