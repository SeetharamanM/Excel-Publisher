import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
import pandas as pd

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'dev_secret_key')

# store uploaded dataframes in memory; in production use a more persistent store
_data_store = {}

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files.get('file')
        if not file or file.filename == '':
            flash('No file selected', 'danger')
            return redirect(url_for('index'))
        try:
            # read all sheets with second row as header (skip row 0, use row 1)
            xls = pd.read_excel(file, sheet_name=None, header=1)
        except Exception as e:
            flash(f'Failed to read Excel file: {e}', 'danger')
            return redirect(url_for('index'))

        file_id = str(uuid.uuid4())
        _data_store[file_id] = xls
        return redirect(url_for('view', file_id=file_id))
    return render_template('index.html')

@app.route('/view/<file_id>')
def view(file_id):
    if file_id not in _data_store:
        flash('File not found or expired', 'warning')
        return redirect(url_for('index'))
    sheets = list(_data_store[file_id].keys())
    return render_template('view.html', file_id=file_id, sheets=sheets)

@app.route('/view/<file_id>/<sheet>', methods=['GET', 'POST'])
def view_sheet(file_id, sheet):
    if file_id not in _data_store or sheet not in _data_store[file_id]:
        flash('Sheet not found', 'warning')
        return redirect(url_for('view', file_id=file_id))

    df = _data_store[file_id][sheet]
    group_col = None
    grouped = None
    search_term = request.args.get('search', '').strip()
    filter_col = request.args.get('filter_col', '').strip()
    filter_val = request.args.get('filter_val', '').strip()
    
    # Apply search filter if provided
    if search_term:
        mask = df.astype(str).apply(lambda x: x.str.contains(search_term, case=False, na=False)).any(axis=1)
        df = df[mask]
    
    # Apply column filter if provided
    if filter_col and filter_col in df.columns and filter_val:
        df = df[df[filter_col].astype(str).str.strip() == filter_val]
    
    # Get unique values for filter dropdown
    filter_values = []
    if filter_col and filter_col in df.columns:
        filter_values = sorted(df[filter_col].dropna().unique().tolist())
    
    # Get selected columns for sum tiles
    sum_cols = request.args.getlist('sum_cols')
    
    # Get all numeric columns for the dropdown
    numeric_cols = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]
    
    # Calculate sums for selected numeric columns only
    numeric_sums = {}
    if sum_cols:
        for col in sum_cols:
            if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                numeric_sums[col] = df[col].sum()
    
    if request.method == 'POST':
        group_col = request.form.get('group_col')
        if group_col and group_col in df.columns:
            grouped = {k: v.to_dict('records') for k, v in df.groupby(group_col)}
    table_html = df.to_html(classes='table table-striped', index=False)
    columns = df.columns.tolist()
    return render_template('sheet.html', file_id=file_id, sheet=sheet,
                           table_html=table_html, columns=columns,
                           group_col=group_col, grouped=grouped, search_term=search_term,
                           filter_col=filter_col, filter_val=filter_val, filter_values=filter_values,
                           numeric_sums=numeric_sums, numeric_cols=numeric_cols, sum_cols=sum_cols)

if __name__ == '__main__':
    app.run(debug=False)
