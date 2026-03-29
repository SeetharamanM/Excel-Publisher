# Excel Publisher Web App

A Streamlit-based web app for uploading Excel files (.xlsx/.xls), browsing sheets, and displaying data with advanced filtering and grouping features.

## Features

- Upload an Excel workbook with second row as headers
- List sheet names and navigate between them
- Search across all columns
- Filter by specific column values
- Display sum tiles for numeric columns (select which columns to show)
- Group rows by column value with accordion-style display
- Responsive tables with hover-to-expand cell content

## Getting Started

### Prerequisites

- Python 3.8+
- pip (or a virtual environment)

### Installation

1. Clone or copy the repository.
2. Create and activate a virtual environment (recommended):

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate
   ```

3. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

### Running the App

Start the Streamlit server:

```powershell
streamlit run streamlit_app.py
```

By default, Streamlit opens in your browser at `http://localhost:8501`.

### Usage

1. Upload an Excel file using the file uploader.
2. Click a sheet name in the left panel to view its data.
3. Use the search box to filter rows by text.
4. Use the column filter dropdowns to filter by specific values.
5. Select columns in "Sum tiles" to display totals.
6. Use "Group by column" to organize data into expandable sections.

### Notes

- Uploaded data persists in the current session; refresh clears it.
- Tables display with fixed column widths; hover over cells to see full content.

## Tasks

A simple VS Code task is included to run the app.

---

Happy browsing!
