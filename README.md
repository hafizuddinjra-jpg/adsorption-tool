# Adsorption Learning Tool

An interactive Streamlit tool for learning adsorption, for chemical engineering
students. It runs locally in a web browser, with no login or database.

| Section | Status |
|---|---|
| 1. Mechanism for Adsorption | Available |
| 2. Batch Adsorption Calculation | Available |
| 3. Design Fixed Bed Reactor | Coming soon |

## Install and run on Windows

Open PowerShell in the `adsorption_tool` folder, then run:

```powershell
python -m venv "$env:USERPROFILE\.venvs\adsorption"
& "$env:USERPROFILE\.venvs\adsorption\Scripts\python.exe" -m pip install -r requirements.txt
& "$env:USERPROFILE\.venvs\adsorption\Scripts\python.exe" -m streamlit run app.py
```

The first two lines are only needed once. To open the tool again, run the last
line. The tool opens in your browser. To stop it, press `Ctrl+C` in PowerShell.

Keep the virtual environment in this short path, outside OneDrive. Streamlit
contains deeply nested files, so a long path can fail with an `OSError: [Errno 2]
No such file or directory` during install. OneDrive would also try to sync
thousands of package files.

## Project layout

```text
adsorption_tool/
├── app.py                            Entry point: page setup, styles, top navigation
├── home.py                           Home page: hero and one card per section
├── .streamlit/
│   └── config.toml                   Theme: colours, Inter font, corner radius
├── sections/
│   ├── 1_Mechanism_for_Adsorption.py Mechanism section
│   └── 2_Batch_Adsorption_Calculation.py  Batch section: equilibrium, adsorbent
│                                     needed, and isotherm fitting, with working
├── modules/
│   ├── ui.py                         Shared look: CSS, cards, charts, number format
│   ├── isotherms.py                  Isotherms, batch balance and isotherm fits
│   ├── mechanism_plots.py            Plotly figures for the Mechanism page
│   └── batch_plots.py                Plotly charts for the Batch page
├── requirements.txt
└── README.md
```

## Design

The look is minimal and clean: white space, thin borders, high contrast text and
the Inter typeface, with the bright blue `#1A73E8` as the accent colour. The
direction came from the UI UX Pro Max design-system search. The hero and the
section cards are adapted from two 21st.dev components, "Feature Hero" and
"Feature Grid Spotlight Cards".

All the custom styling lives in `modules/ui.py`. Change the colour tokens at the
top of its `CSS` block, or the theme in `.streamlit/config.toml`, to restyle the
whole tool. Streamlit gives each container made with `st.container(key=...)` the
CSS class `st-key-<key>`, which is how the styles reach the cards and panels.

## Adding a section later

1. Add a file to `sections/`, such as `2_Batch_Adsorption_Calculation.py`.
   Do not name the folder `pages/`: Streamlit would then open the page file on
   its own and skip the styles and navigation set up in `app.py`.
2. In `app.py`, add an `st.Page` line for it to `PAGES`.
3. In `home.py`, set that section's `"page"` to the new file, so its card shows
   "Available" and an "Open section" link.
4. Import from `modules/isotherms.py` to reuse the isotherms and the batch solver.
