# Osquery GUI Tool

A small, cross-platform (Tkinter) GUI wrapper around `osqueryi` that makes it easy to run osquery SQL queries, filter results, apply simple themes, and export to CSV.

This project provides a lightweight desktop UI for people who use osquery interactively but prefer a graphical table view, column filters, and quick CSV exports.

## Table of contents

- Project overview
- Features
- Requirements
- Installation
- Running
- Usage and examples
- Exporting data
- Themes & filtering
- Troubleshooting
- Development notes
- Contributing
- License

---

## Project overview

The main entry point is `osquery_gui.py`. The GUI lets you enter any valid osquery SQL query, run it using the `osqueryi` CLI in JSON output mode, and view results in a table with per-column filters, theming, and CSV export.

Key design points:
- Uses the installed `osqueryi` binary to run queries (the program does not embed osquery).
- Parses `--json` output and displays it in a `ttk.Treeview` table.
- Provides per-column filter popups that let you select which values to show.
- Simple theme selector and CSV export using `pandas`.

## Features

- Run arbitrary osquery SQL queries from a text box
- Table view of query results with column headings
- Per-column filter popups (multi-select)
- CSV export of the currently visible table data
- Three visual themes: Default, Dark, Colorful

## Requirements

- Windows (recommended) — also works on macOS and Linux where `tkinter` is available
- Python 3.8 or newer
- `osquery` installed and `osqueryi` available on PATH
- Python packages: `pandas` (used for CSV export)

Notes:
- `tkinter` is part of the standard Python distribution on most platforms. On some Linux distributions you may need to install it separately (for example, `sudo apt install python3-tk`).
- `osqueryi` must be the same architecture as your Python (usually not an issue). Ensure `osqueryi` is installed and in your PATH.

## Installation

1. Install Python 3.8+ if you don't have it. On Windows download from https://www.python.org/downloads/.
2. Install `osquery` following the official instructions for your OS: https://osquery.io/downloads
3. Install Python dependency:

```powershell
python -m pip install pandas
```

Optional: create a virtual environment:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install --upgrade pip; python -m pip install pandas
```

## Running

From the project directory (where `osquery_gui.py` lives) run:

```powershell
python osquery_gui.py
```

If you get an error saying `osqueryi not found`, verify `osquery` is installed and `osqueryi` is on your PATH. Example (PowerShell) adding the osquery install folder to PATH for the current session:

```powershell
$env:Path += ";C:\\Program Files\\osquery"  # adjust to your actual osquery install path
```

## Usage and examples

1. Start the app with `python osquery_gui.py`.
2. Type an osquery SQL query into the text box. Example queries:

```sql
-- List active processes
SELECT pid, name, path, cmdline FROM processes LIMIT 50;

-- List listening network ports
SELECT address, port, protocol, pid FROM listening_ports;

-- Installed packages on Windows (choco/appx detection may vary)
SELECT name, version FROM programs;
```

3. Click the `Run` button. Results (if any) will populate the table.
4. Use the small dropdowns above each column to open a filter popup. You can uncheck values to hide rows that do not match.
5. Click `Export to CSV` to save the current table contents to a CSV file.

PowerShell escaping notes:
- When running multi-line queries or queries with double quotes in PowerShell, you can paste them into the GUI text area directly. The GUI passes the string to `osqueryi --json` as a command argument; if you encounter escaping issues, try wrapping inner strings with single quotes or run a short query as a single line.

## Exporting data

The `Export to CSV` button collects the currently visible rows and writes them to a CSV file using `pandas.DataFrame.to_csv`. If there are no visible rows the UI will prompt you that there's nothing to export.

## Themes & filtering

- The theme dropdown allows switching between `Default`, `Dark`, and `Colorful` themes. Theme changes affect row colors and selection colors.
- Filters are created dynamically from the values in each column after a query completes. The filter popup supports `Select All` and multi-select.

## Troubleshooting

- "osqueryi not found": Make sure `osquery` is installed and `osqueryi` is on your PATH. On Windows the installer places `osqueryi.exe` in `C:\Program Files\osquery` by default.
- "Osquery failed" with stderr output: The GUI surfaces stderr from `osqueryi` — check your SQL for syntax errors or permission issues.
- "Invalid output (not JSON)": `osqueryi --json` should return valid JSON. If `osqueryi` returns logs or other text the JSON parsing will fail.
- Missing `pandas`: Install with `python -m pip install pandas`.
- Tkinter missing (commonly on Linux): install `python3-tk` (distribution package) or ensure your Python build includes tkinter.

If you hit an error not listed here, please capture the full traceback shown by the GUI messagebox and open an issue with the details.

## Development notes

- Main file: `osquery_gui.py`
- Global state: `data` list is used as the in-memory result set after a query.
- Key functions:
	- `run_osquery()` — runs osquery and populates table and filters
	- `create_filter_menu()` / `open_filter_list()` — build and show filters
	- `apply_selected_filter()` — re-populate table from `data` with chosen filter
	- `export_to_csv()` — export currently visible rows

If you want to improve or extend the app consider:
- Adding unit tests for small pure functions (the current app is mainly GUI-driven).
- Replacing global state with a small class to make testing easier.
- Adding async execution or a subprocess thread so the GUI doesn't block for long-running queries.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes and add tests where possible
4. Open a pull request with a clear description of the change

Please keep changes small and focused. If you're unsure about a large feature, open an issue first to discuss design.

## License

This project is provided under the MIT License. Include a `LICENSE` file if you want to distribute this project publicly.

## Contact

If you want help or want to report an issue, open an issue in the repository or contact the project maintainer (add contact details here).

---

Happy querying!

