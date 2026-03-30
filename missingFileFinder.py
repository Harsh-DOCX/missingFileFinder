import os
import re
import tkinter as tk
from tkinter import filedialog, simpledialog

def findMissingPart(totalFiles, existingParts):
    present = set()
    for part in existingParts:
        try:
            present.add(int(part))
        except:
            continue
    
    missing = [i for i in range(1, totalFiles + 1) if i not in present]
    return missing


#main code logic 
root = tk.Tk()
root.withdraw()
root.update()


folder_path = filedialog.askdirectory(title="Select Folder")

if not folder_path:
    print("No folder selected!")
    root.destroy()
    exit()

# input for total files
totalFiles = simpledialog.askinteger(
    "Total Parts", 
    "total parts: ",
    minvalue=1,
    initialvalue=50
)

if totalFiles is None:
    print("Cancelled by user")
    root.destroy()
    exit()

# Getting files
files = os.listdir(folder_path)

existingParts = []

for f in files:
    name = os.path.splitext(f)[0]
    
    
    num = re.findall(r'(\d+)$', name)  
    if num:
        existingParts.append(num[0])

missing = findMissingPart(totalFiles, existingParts)

print(f"\nTotal expected : {totalFiles}")
print(f"Found in folder: {len(existingParts)}")
print(f"Missing files  : {len(missing)}")

if missing:
    print("\nMissing parts:")
    print(missing)
else:
    print("\n✅ All parts are present!")

root.destroy()