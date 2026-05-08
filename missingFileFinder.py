import json
import os
import re
import tkinter as tk
from collections import Counter
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


CONFIG_FILE = Path(__file__).with_name("settings.json")
PARSE_MODE_END = "end_only"
PARSE_MODE_ANY = "anywhere"


def load_settings():
    if not CONFIG_FILE.exists():
        return {}
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_settings(data):
    try:
        CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except OSError:
        # Keep app usable even if settings cannot be saved.
        pass


def parse_part_numbers(filename_stem, parse_mode):
    if parse_mode == PARSE_MODE_ANY:
        return [int(value) for value in re.findall(r"(\d+)", filename_stem)]

    end_match = re.search(r"(\d+)$", filename_stem)
    if end_match:
        return [int(end_match.group(1))]
    return []


def scan_folder(folder_path, total_parts, start_number, parse_mode):
    present_numbers = []
    no_number_files = 0

    try:
        entries = os.listdir(folder_path)
    except OSError as exc:
        raise RuntimeError(f"Could not read folder: {exc}") from exc

    for entry in entries:
        full_path = os.path.join(folder_path, entry)
        if not os.path.isfile(full_path):
            continue

        stem = os.path.splitext(entry)[0]
        numbers = parse_part_numbers(stem, parse_mode)

        if numbers:
            present_numbers.extend(numbers)
        else:
            no_number_files += 1

    expected = list(range(start_number, start_number + total_parts))
    present_set = set(present_numbers)
    missing = [num for num in expected if num not in present_set]
    duplicates = sorted([num for num, count in Counter(present_numbers).items() if count > 1])

    return {
        "present_numbers": present_numbers,
        "present_unique": sorted(present_set),
        "missing": missing,
        "duplicates": duplicates,
        "no_number_files": no_number_files,
        "scanned_files": len([f for f in entries if os.path.isfile(os.path.join(folder_path, f))]),
    }


class MissingFileFinderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Missing File Finder")
        self.root.geometry("860x620")
        self.root.minsize(760, 540)

        settings = load_settings()

        self.folder_var = tk.StringVar(value=settings.get("last_folder", ""))
        self.total_parts_var = tk.StringVar(value=str(settings.get("last_total_parts", 50)))
        self.start_number_var = tk.StringVar(value=str(settings.get("last_start_number", 1)))
        self.parse_mode_var = tk.StringVar(value=settings.get("last_parse_mode", PARSE_MODE_END))
        self.status_var = tk.StringVar(value="Ready. Select a folder and scan.")

        self.expected_var = tk.StringVar(value="0")
        self.found_var = tk.StringVar(value="0")
        self.missing_var = tk.StringVar(value="0")
        self.duplicates_var = tk.StringVar(value="0")

        self.latest_missing = []
        self._build_ui()
        self._bind_events()
        self._set_default_results_text()
        self._validate_inputs()

    def _build_ui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(3, weight=1)

        container = ttk.Frame(self.root, padding=14)
        container.grid(row=0, column=0, sticky="nsew")
        container.columnconfigure(0, weight=1)
        container.rowconfigure(4, weight=1)

        title_label = ttk.Label(
            container,
            text="Missing File Finder",
            font=("Segoe UI", 18, "bold"),
        )
        title_label.grid(row=0, column=0, sticky="w", pady=(0, 2))

        subtitle_label = ttk.Label(
            container,
            text="Detect missing numbered file parts quickly and export results.",
        )
        subtitle_label.grid(row=1, column=0, sticky="w", pady=(0, 10))

        controls_frame = ttk.LabelFrame(container, text="Scan Setup", padding=10)
        controls_frame.grid(row=2, column=0, sticky="ew")
        controls_frame.columnconfigure(1, weight=1)

        ttk.Label(controls_frame, text="Folder").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        folder_entry = ttk.Entry(controls_frame, textvariable=self.folder_var)
        folder_entry.grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Button(controls_frame, text="Browse", command=self._browse_folder).grid(row=0, column=2, padx=(8, 0), pady=4)

        ttk.Label(controls_frame, text="Total Parts").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(controls_frame, textvariable=self.total_parts_var, width=14).grid(row=1, column=1, sticky="w", pady=4)

        ttk.Label(controls_frame, text="Start Number").grid(row=1, column=2, sticky="w", padx=(12, 8), pady=4)
        ttk.Entry(controls_frame, textvariable=self.start_number_var, width=10).grid(row=1, column=3, sticky="w", pady=4)

        ttk.Label(controls_frame, text="Parse Mode").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Radiobutton(
            controls_frame,
            text="End number only (recommended)",
            variable=self.parse_mode_var,
            value=PARSE_MODE_END,
            command=self._validate_inputs,
        ).grid(row=2, column=1, sticky="w", pady=4)
        ttk.Radiobutton(
            controls_frame,
            text="Any number in filename",
            variable=self.parse_mode_var,
            value=PARSE_MODE_ANY,
            command=self._validate_inputs,
        ).grid(row=2, column=2, columnspan=2, sticky="w", pady=4)

        actions_frame = ttk.Frame(controls_frame)
        actions_frame.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(8, 0))
        self.scan_button = ttk.Button(actions_frame, text="Scan", command=self._run_scan)
        self.scan_button.pack(side="left")
        ttk.Button(actions_frame, text="Clear", command=self._clear_form).pack(side="left", padx=6)
        ttk.Button(actions_frame, text="Copy Missing", command=self._copy_missing).pack(side="left", padx=6)
        ttk.Button(actions_frame, text="Export", command=self._export_results).pack(side="left", padx=6)

        stats_frame = ttk.LabelFrame(container, text="Summary", padding=10)
        stats_frame.grid(row=3, column=0, sticky="ew", pady=(10, 8))
        for idx in range(4):
            stats_frame.columnconfigure(idx, weight=1)

        self._summary_card(stats_frame, 0, "Expected", self.expected_var)
        self._summary_card(stats_frame, 1, "Found", self.found_var)
        self._summary_card(stats_frame, 2, "Missing", self.missing_var)
        self._summary_card(stats_frame, 3, "Duplicates", self.duplicates_var)

        results_frame = ttk.LabelFrame(container, text="Results", padding=10)
        results_frame.grid(row=4, column=0, sticky="nsew")
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)

        self.results_text = tk.Text(results_frame, wrap="word", height=14)
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_text.yview)
        self.results_text.configure(yscrollcommand=scrollbar.set)
        self.results_text.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.results_text.configure(state="disabled")

        status_label = ttk.Label(container, textvariable=self.status_var, foreground="#333333")
        status_label.grid(row=5, column=0, sticky="w", pady=(8, 0))

    def _summary_card(self, parent, column, title, variable):
        frame = ttk.Frame(parent, padding=8)
        frame.grid(row=0, column=column, sticky="ew", padx=4)
        ttk.Label(frame, text=title, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        ttk.Label(frame, textvariable=variable, font=("Segoe UI", 14, "bold")).pack(anchor="w")

    def _bind_events(self):
        self.folder_var.trace_add("write", lambda *_: self._validate_inputs())
        self.total_parts_var.trace_add("write", lambda *_: self._validate_inputs())
        self.start_number_var.trace_add("write", lambda *_: self._validate_inputs())

    def _set_default_results_text(self):
        self._set_results_text(
            "No scan run yet.\n\n"
            "1. Select a folder.\n"
            "2. Enter total parts and start number.\n"
            "3. Click Scan to see missing items."
        )

    def _set_results_text(self, text):
        self.results_text.configure(state="normal")
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert(tk.END, text)
        self.results_text.configure(state="disabled")

    def _browse_folder(self):
        chosen = filedialog.askdirectory(title="Select Folder to Scan")
        if chosen:
            self.folder_var.set(chosen)

    def _validate_inputs(self):
        folder = self.folder_var.get().strip()
        total_raw = self.total_parts_var.get().strip()
        start_raw = self.start_number_var.get().strip()

        is_valid = True

        if not folder:
            self.status_var.set("Select a folder path.")
            is_valid = False
        elif not os.path.isdir(folder):
            self.status_var.set("Folder path is invalid.")
            is_valid = False

        try:
            total_parts = int(total_raw)
            if total_parts < 1:
                raise ValueError
        except ValueError:
            self.status_var.set("Total parts must be a positive integer.")
            is_valid = False

        try:
            int(start_raw)
        except ValueError:
            self.status_var.set("Start number must be an integer.")
            is_valid = False

        if is_valid:
            self.status_var.set("Ready to scan.")

        self.scan_button.state(["!disabled"] if is_valid else ["disabled"])
        return is_valid

    def _run_scan(self):
        if not self._validate_inputs():
            messagebox.showerror("Invalid Input", self.status_var.get())
            return

        folder = self.folder_var.get().strip()
        total_parts = int(self.total_parts_var.get().strip())
        start_number = int(self.start_number_var.get().strip())
        parse_mode = self.parse_mode_var.get()

        try:
            result = scan_folder(folder, total_parts, start_number, parse_mode)
        except RuntimeError as exc:
            messagebox.showerror("Scan Failed", str(exc))
            return

        self.latest_missing = result["missing"]
        self.expected_var.set(str(total_parts))
        self.found_var.set(str(len(result["present_unique"])))
        self.missing_var.set(str(len(result["missing"])))
        self.duplicates_var.set(str(len(result["duplicates"])))

        mode_text = "End number only" if parse_mode == PARSE_MODE_END else "Any number in filename"
        lines = [
            f"Folder: {folder}",
            f"Parse mode: {mode_text}",
            f"Scanned files: {result['scanned_files']}",
            f"Files without numbers: {result['no_number_files']}",
            "",
            f"Expected range: {start_number} to {start_number + total_parts - 1}",
            f"Found unique numbers: {len(result['present_unique'])}",
            f"Missing count: {len(result['missing'])}",
            f"Duplicates count: {len(result['duplicates'])}",
            "",
        ]

        if result["missing"]:
            lines.append("Missing numbers:")
            lines.append(", ".join(map(str, result["missing"])))
        else:
            lines.append("All expected parts are present.")

        if result["duplicates"]:
            lines.extend(["", "Duplicate numbers:", ", ".join(map(str, result["duplicates"]))])

        self._set_results_text("\n".join(lines))

        if not result["present_unique"]:
            self.status_var.set("Scan complete. No numbered files were detected.")
        else:
            self.status_var.set("Scan complete.")

        self._persist_settings()

    def _copy_missing(self):
        if not self.latest_missing:
            messagebox.showinfo("Copy Missing", "No missing numbers to copy.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(",".join(map(str, self.latest_missing)))
        self.status_var.set("Missing numbers copied to clipboard.")

    def _export_results(self):
        content = self.results_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showinfo("Export", "No results available to export.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Export Results",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not file_path:
            return

        try:
            if file_path.lower().endswith(".csv"):
                csv_lines = ["metric,value"]
                for line in content.splitlines():
                    if ":" in line:
                        key, value = line.split(":", 1)
                        csv_lines.append(f"\"{key.strip()}\",\"{value.strip()}\"")
                Path(file_path).write_text("\n".join(csv_lines), encoding="utf-8")
            else:
                Path(file_path).write_text(content, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Export Failed", f"Could not save file: {exc}")
            return

        self.status_var.set(f"Results exported: {file_path}")

    def _clear_form(self):
        self.folder_var.set("")
        self.total_parts_var.set("50")
        self.start_number_var.set("1")
        self.parse_mode_var.set(PARSE_MODE_END)
        self.latest_missing = []
        self.expected_var.set("0")
        self.found_var.set("0")
        self.missing_var.set("0")
        self.duplicates_var.set("0")
        self._set_default_results_text()
        self.status_var.set("Form reset.")

    def _persist_settings(self):
        save_settings(
            {
                "last_folder": self.folder_var.get().strip(),
                "last_total_parts": int(self.total_parts_var.get().strip()),
                "last_start_number": int(self.start_number_var.get().strip()),
                "last_parse_mode": self.parse_mode_var.get(),
            }
        )


def main():
    root = tk.Tk()
    MissingFileFinderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
