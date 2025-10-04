import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import json
import pandas as pd

# Global data store
data = []

# Run osquery command
def run_osquery():
    global data
    command = command_text.get("1.0", tk.END).strip()
    if not command:
        messagebox.showwarning("Warning", "Please enter an osquery query.")
        return

    try:
        result = subprocess.run(["osqueryi", "--json", command],
                                capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
    except subprocess.CalledProcessError as e:
        messagebox.showerror("Error", f"Osquery failed:\n{e.stderr}")
        return
    except FileNotFoundError:
        messagebox.showerror("Error", "osqueryi not found.\nPlease add it to PATH.")
        return
    except json.JSONDecodeError:
        messagebox.showerror("Error", "Invalid output (not JSON).")
        return

    # Clear tree
    tree.delete(*tree.get_children())
    if not data:
        messagebox.showinfo("Info", "No results.")
        return

    # Set columns
    columns = list(data[0].keys())
    tree["columns"] = columns
    for col in columns:
        tree.heading(col, text=col, anchor="w")
        tree.column(col, width=200, anchor="w", stretch=True)

    # Add filters
    filter_menus.clear()
    for widget in filter_frame.winfo_children():
        widget.destroy()

    for col in columns:
        values = sorted(set(row.get(col, "") for row in data))
        create_filter_menu(col, values)

    # Insert rows
    for i, row in enumerate(data):
        values = [row.get(col, "") for col in columns]
        tag = "evenrow" if i % 2 == 0 else "oddrow"
        tree.insert("", "end", values=values, tags=(tag,))

# Create filter menu
def create_filter_menu(col, values):
    col_frame = tk.Frame(filter_frame, bg="#2C3E50")
    col_frame.pack(side=tk.LEFT, padx=2)
    lbl = tk.Label(col_frame, text=col, font=("Arial", 10, "bold"), fg="white", bg="#2C3E50")
    lbl.pack(fill=tk.X)
    btn = tk.Button(col_frame, text="▼", width=3, command=lambda: open_filter_list(col, values))
    btn.pack(fill=tk.X)
    filter_menus[col] = []

# Open filter popup
def open_filter_list(col, values):
    popup = tk.Toplevel(root)
    popup.title(f"Filter - {col}")
    popup.geometry("300x350")

    frame_inner = tk.Frame(popup)
    frame_inner.pack(fill=tk.BOTH, expand=True)

    y_scroll = ttk.Scrollbar(frame_inner, orient=tk.VERTICAL)
    canvas = tk.Canvas(frame_inner, yscrollcommand=y_scroll.set)
    inner = tk.Frame(canvas)
    y_scroll.config(command=canvas.yview)
    canvas.create_window((0, 0), window=inner, anchor="nw")

    selected = {}
    select_all_var = tk.IntVar(value=1)

    def toggle_all():
        val = select_all_var.get()
        for v in selected.values():
            v.set(val)

    cb_all = tk.Checkbutton(inner, text="Select All", variable=select_all_var, command=toggle_all)
    cb_all.pack(anchor="w")

    for v in values:
        var = tk.IntVar(value=1)
        cb = tk.Checkbutton(inner, text=str(v), variable=var)
        cb.pack(anchor="w")
        selected[v] = var

    def apply_filter():
        selected_vals = [k for k, v in selected.items() if v.get() == 1]
        apply_selected_filter(col, selected_vals)
        popup.destroy()

    btn_apply = tk.Button(popup, text="Apply Filter", command=apply_filter, bg="#27AE60", fg="white")
    btn_apply.pack(fill=tk.X)

    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    inner.update_idletasks()
    canvas.config(scrollregion=canvas.bbox("all"))

# Apply filter
def apply_selected_filter(column, selected_values):
    tree.delete(*tree.get_children())
    for row in data:
        if row.get(column, "") in selected_values:
            values = [row.get(c, "") for c in tree["columns"]]
            tag = "evenrow" if len(tree.get_children()) % 2 == 0 else "oddrow"
            tree.insert("", "end", values=values, tags=(tag,))

# Export to CSV
def export_to_csv():
    rows = [tree.item(i, "values") for i in tree.get_children()]
    if not rows:
        messagebox.showwarning("Warning", "No data to export.")
        return
    cols = tree["columns"]
    df = pd.DataFrame(rows, columns=cols)
    f = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
    if f:
        df.to_csv(f, index=False)
        messagebox.showinfo("Success", "Exported to CSV.")

# Apply theme
def apply_theme(theme):
    if theme == "Default":
        even_bg, odd_bg, fg, select_bg = "#f2f2f2", "#ffffff", "black", "#2980B9"
    elif theme == "Dark":
        even_bg, odd_bg, fg, select_bg = "#333333", "#444444", "white", "#0078D7"
    elif theme == "Colorful":
        even_bg, odd_bg, fg, select_bg = "#E1F5FE", "#FFFFFF", "black", "#81D4FA"
    else:
        return

    tree.tag_configure("evenrow", background=even_bg, foreground=fg)
    tree.tag_configure("oddrow", background=odd_bg, foreground=fg)
    style.configure("Treeview",
                    background=odd_bg,
                    foreground=fg,
                    rowheight=25,
                    fieldbackground=odd_bg)
    # Safe style map for Windows
    style.map("Treeview", background=[("selected", select_bg)], foreground=[("selected", "white")])

    for item in tree.get_children():
        tag = tree.item(item, "tags")[0]
        tree.item(item, tags=(tag,))

# ------------------ GUI Layout ------------------

root = tk.Tk()
root.title("Osquery GUI Tool")
root.geometry("1200x700")
root.configure(bg="#34495E")

frame = tk.Frame(root, bg="#2C3E50", padx=10, pady=10)
frame.pack(pady=10, fill=tk.X)

label = tk.Label(frame, text="Enter Osquery Command:", font=("Arial", 14, "bold"), fg="white", bg="#2C3E50")
label.pack(side=tk.TOP, anchor="w")

command_text = tk.Text(frame, height=5, width=80, font=("Arial", 12), wrap=tk.NONE)
command_text.pack(fill=tk.BOTH, expand=True)

button_frame = tk.Frame(root, bg="#2C3E50", pady=10)
button_frame.pack(fill=tk.X)

run_button = tk.Button(button_frame, text="Run", command=run_osquery, bg="#27AE60", fg="white", font=("Arial", 14, "bold"))
run_button.pack(side=tk.LEFT, padx=10)

export_button = tk.Button(button_frame, text="Export to CSV", command=export_to_csv, bg="#2980B9", fg="white", font=("Arial", 14, "bold"))
export_button.pack(side=tk.LEFT, padx=10)

theme_label = tk.Label(button_frame, text="Select Theme:", font=("Arial", 12), fg="white", bg="#2C3E50")
theme_label.pack(side=tk.LEFT, padx=10)

themes = ["Default", "Dark", "Colorful"]
theme_var = tk.StringVar(value="Default")
theme_dropdown = ttk.Combobox(button_frame, textvariable=theme_var, values=themes, state="readonly")
theme_dropdown.pack(side=tk.LEFT, padx=10)
theme_dropdown.bind("<<ComboboxSelected>>", lambda e: apply_theme(theme_var.get()))

filter_outer_frame = tk.Frame(root, bg="#2C3E50")
filter_outer_frame.pack(fill=tk.X)

filter_canvas = tk.Canvas(filter_outer_frame, bg="#2C3E50", height=50)
filter_frame = tk.Frame(filter_canvas, bg="#2C3E50")
filter_scroll = ttk.Scrollbar(filter_outer_frame, orient="horizontal", command=filter_canvas.xview)
filter_canvas.configure(xscrollcommand=filter_scroll.set)
filter_scroll.pack(side=tk.BOTTOM, fill=tk.X)
filter_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
filter_canvas.create_window((0, 0), window=filter_frame, anchor="nw")
filter_frame.bind("<Configure>", lambda e: filter_canvas.configure(scrollregion=filter_canvas.bbox("all")))

filter_menus = {}

tree_frame = tk.Frame(root, bg="#2C3E50", bd=2, relief=tk.SUNKEN)
tree_frame.pack(pady=10, fill=tk.BOTH, expand=True)

x_scroll = ttk.Scrollbar(tree_frame, orient="horizontal")
y_scroll = ttk.Scrollbar(tree_frame, orient="vertical")
tree = ttk.Treeview(tree_frame, show="headings", xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)
x_scroll.config(command=tree.xview)
y_scroll.config(command=tree.yview)
x_scroll.pack(side=tk.BOTTOM, fill=tk.X)
y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

style = ttk.Style()
style.configure("Treeview",
                background="#ffffff",
                foreground="#000000",
                rowheight=25,
                fieldbackground="#ffffff")
style.map("Treeview", background=[("selected", "#2980B9")], foreground=[("selected", "white")])

tree.tag_configure("evenrow", background="#f2f2f2")
tree.tag_configure("oddrow", background="#ffffff")

root.mainloop()
