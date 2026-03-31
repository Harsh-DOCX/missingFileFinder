import os
import re
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox, scrolledtext


def findMissingPart(totalFiles, existingParts):
    present = set()
    for part in existingParts:
        try:
            present.add(int(part))
        except:
            continue

    return [i for i in range(1, totalFiles + 1) if i not in present]


def show_results(totalFiles, existingParts, missing):
    result_window = tk.Toplevel()
    result_window.title("Scan Results")
    result_window.geometry("500x400")

    text_area = scrolledtext.ScrolledText(result_window, wrap=tk.WORD)
    text_area.pack(expand=True, fill="both", padx=10, pady=10)

    result_msg = (
        f"Total expected: {totalFiles}\n"
        f"Found in folder: {len(existingParts)}\n"
        f"Missing files: {len(missing)}\n\n"
    )

    if missing:
        result_msg += "Missing parts:\n" + ", ".join(map(str, missing))
    else:
        result_msg += "✅ All parts are present!"

    text_area.insert(tk.END, result_msg)
    text_area.config(state="disabled")  # make read-only


# Main app
root = tk.Tk()
root.withdraw()

folder_path = filedialog.askdirectory(title="Select Folder")
if not folder_path:
    messagebox.showwarning("No Folder", "No folder selected!")
    root.destroy()
    exit()

totalFiles = simpledialog.askinteger(
    "Total Parts",
    "Enter total parts:",
    minvalue=1,
    initialvalue=50
)

if totalFiles is None:
    messagebox.showinfo("Cancelled", "Operation cancelled by user.")
    root.destroy()
    exit()

files = os.listdir(folder_path)
existingParts = []

for f in files:
    name = os.path.splitext(f)[0]
    num = re.findall(r'(\d+)$', name)
    if num:
        existingParts.append(num[0])

missing = findMissingPart(totalFiles, existingParts)

show_results(totalFiles, existingParts, missing)

root.mainloop()