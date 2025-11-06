import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox
import chardet
import re

def get_user_max_id():
    """Prompt user for the starting ID number."""
    try:
        return int(entry_id.get())
    except ValueError:
        messagebox.showerror("Input Error", "Invalid ID. Please enter a numeric value.")
        return None

def detect_encoding(file_path):
    """Detect file encoding using chardet."""
    with open(file_path, "rb") as f:
        raw_data = f.read(50000)  # read sample bytes
    result = chardet.detect(raw_data)
    return result["encoding"]

def clean_special_characters(df, target_columns=None):
    """Remove only commas and double quotes from specific columns."""
    # Only remove commas and double quotes
    pattern = re.compile(r'[,""]')

    if target_columns is None:
        target_columns = df.columns

    for col in target_columns:
        if col in df.columns:
            df[col] = df[col].apply(
                lambda x: pattern.sub("", str(x)) if pd.notna(x) and str(x).strip() != "" else ""
            )

    return df

def update_csv_with_ids():
    """Read CSV without headers, clean commas and double quotes, add ID column, stop at blank rows, and save."""
    csv_file_path = file_path_var.get()
    if not csv_file_path:
        messagebox.showerror("File Error", "Please select a CSV file.")
        return

    max_id = get_user_max_id()
    if max_id is None:
        return

    try:
        # Detect encoding of the input CSV (fallback to utf-8 if not found)
        encoding = detect_encoding(csv_file_path) or "utf-8"

        try:
            with open(csv_file_path, "r", encoding=encoding, errors="ignore") as f:
                df = pd.read_csv(f, header=None, keep_default_na=False, na_values=[""])
        except UnicodeDecodeError:
            with open(csv_file_path, "r", encoding="utf-8", errors="ignore") as f:
                df = pd.read_csv(f, header=None, keep_default_na=False, na_values=[""])

        # Stop at first fully blank row
        stop_index = None
        for i, row in df.iterrows():
            if all(str(x).strip() == "" for x in row):
                stop_index = i
                break
        if stop_index is not None:
            df = df.iloc[:stop_index]

        # Clean commas and double quotes in selected columns (example: 0,1,3,7,12,14)
        df = clean_special_characters(df, target_columns=[0, 1, 3, 7, 12, 14])

        # Insert new ID column
        if isinstance(max_id, int):
            df.insert(0, 'ID', range(max_id, max_id + len(df)))
        else:
            messagebox.showerror("Error", "Invalid ID format")
            return

        # Save CSV, keep empty strings instead of NaN
        df.to_csv(csv_file_path, index=False, header=False, encoding=encoding, na_rep="")

        messagebox.showinfo(
            "Success",
            f"Updated CSV saved to {csv_file_path} (encoding: {encoding}).\nRemoved commas and double quotes from selected columns."
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))

def upload_file():
    """Open file dialog to select a CSV file."""
    filename = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if filename:
        file_path_var.set(filename)

def draw_ui():
    """Create a UI using Tkinter."""
    global entry_id, file_path_var
    root = tk.Tk()
    root.title("CSV ID Updater")
    root.geometry("400x300")

    file_path_var = tk.StringVar()

    tk.Label(root, text="Upload CSV File:").pack(pady=5)
    tk.Button(root, text="Browse", command=upload_file).pack()
    tk.Label(root, textvariable=file_path_var, wraplength=350).pack(pady=5)

    tk.Label(root, text="Enter Starting ID:").pack(pady=5)
    entry_id = tk.Entry(root)
    entry_id.pack()

    tk.Button(root, text="Update CSV", command=update_csv_with_ids).pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    draw_ui()
