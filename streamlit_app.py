import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="Excel Publisher", layout="wide")

st.title("Excel Publisher")

# Initialize session state
if 'excel_data' not in st.session_state:
    st.session_state.excel_data = None
if 'selected_sheet' not in st.session_state:
    st.session_state.selected_sheet = None
if 'search_term' not in st.session_state:
    st.session_state.search_term = ""
if 'filter_col' not in st.session_state:
    st.session_state.filter_col = ""
if 'filter_val' not in st.session_state:
    st.session_state.filter_val = ""
if 'sum_cols' not in st.session_state:
    st.session_state.sum_cols = []
if 'group_col' not in st.session_state:
    st.session_state.group_col = None

# File upload
uploaded_file = st.file_uploader("Upload an Excel file", type=['xlsx', 'xls'])

if uploaded_file is not None:
    try:
        # Read all sheets with second row as header
        st.session_state.excel_data = pd.read_excel(uploaded_file, sheet_name=None, header=1)
        st.success("File uploaded successfully!")
    except Exception as e:
        st.error(f"Failed to read Excel file: {e}")

# Display sheet selector if data is loaded
if st.session_state.excel_data:
    sheets = list(st.session_state.excel_data.keys())
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.subheader("Sheets")
        for sheet_name in sheets:
            if st.button(sheet_name, key=f"btn_{sheet_name}", use_container_width=True):
                st.session_state.selected_sheet = sheet_name
                st.session_state.search_term = ""
                st.session_state.filter_col = ""
                st.session_state.filter_val = ""
                st.session_state.sum_cols = []
                st.session_state.group_col = None
                st.rerun()
    
    with col2:
        if st.session_state.selected_sheet:
            sheet_name = st.session_state.selected_sheet
            st.header(f"Sheet: {sheet_name}")
            
            df = st.session_state.excel_data[sheet_name].copy()
            
            # Get numeric columns
            numeric_cols = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]
            
            # --- Filters Section ---
            st.divider()
            filter_col1, filter_col2 = st.columns(2)
            
            with filter_col1:
                # Search
                st.session_state.search_term = st.text_input(
                    "Search", 
                    value=st.session_state.search_term,
                    placeholder="Search across all columns..."
                )
            
            with filter_col2:
                # Column filter
                filter_options = [""] + list(df.columns)
                st.session_state.filter_col = st.selectbox(
                    "Filter by column",
                    options=filter_options,
                    index=filter_options.index(st.session_state.filter_col) if st.session_state.filter_col in filter_options else 0
                )
                
                if st.session_state.filter_col:
                    filter_values = sorted(df[st.session_state.filter_col].dropna().unique().tolist())
                    filter_val_options = [""] + [str(v) for v in filter_values]
                    selected_val = st.selectbox(
                        "Select value",
                        options=filter_val_options,
                        index=filter_val_options.index(st.session_state.filter_val) if st.session_state.filter_val in filter_val_options else 0
                    )
                    st.session_state.filter_val = selected_val if selected_val else ""
            
            # Clear filters button
            if st.session_state.search_term or st.session_state.filter_val:
                if st.button("Clear Filters"):
                    st.session_state.search_term = ""
                    st.session_state.filter_col = ""
                    st.session_state.filter_val = ""
                    st.rerun()
            
            # Apply filters
            if st.session_state.search_term:
                mask = df.astype(str).apply(lambda x: x.str.contains(st.session_state.search_term, case=False, na=False)).any(axis=1)
                df = df[mask]
            
            if st.session_state.filter_col and st.session_state.filter_val:
                df = df[df[st.session_state.filter_col].astype(str).str.strip() == st.session_state.filter_val]
            
            # --- Sum Tiles Section ---
            if numeric_cols:
                st.divider()
                st.subheader("Sum Tiles")
                
                selected_sums = st.multiselect(
                    "Select columns to sum",
                    options=numeric_cols,
                    default=st.session_state.sum_cols
                )
                st.session_state.sum_cols = selected_sums
                
                if selected_sums:
                    sum_cols_display = st.columns(min(len(selected_sums), 4))
                    for idx, col in enumerate(selected_sums):
                        with sum_cols_display[idx % 4]:
                            sum_val = df[col].sum()
                            formatted_val = f"{sum_val:,.0f}" if sum_val == int(sum_val) else f"{sum_val:,.2f}"
                            st.metric(label=col, value=formatted_val)
            
            # --- Group By Section ---
            st.divider()
            group_options = [None] + list(df.columns)
            st.session_state.group_col = st.selectbox(
                "Group by column",
                options=group_options,
                index=group_options.index(st.session_state.group_col) if st.session_state.group_col in group_options else 0,
                format_func=lambda x: "No grouping" if x is None else x
            )
            
            # --- Data Display Section ---
            st.divider()
            
            if st.session_state.group_col:
                # Grouped display with expanders
                st.subheader("Grouped Results")
                grouped = df.groupby(st.session_state.group_col)
                
                for key, group_df in grouped:
                    with st.expander(f"{key} ({len(group_df)} rows)", expanded=True):
                        # Apply CSS styling
                        st.markdown("""
                        <style>
                        .stDataFrame td {
                            max-width: 300px !important;
                            white-space: nowrap !important;
                            overflow: hidden !important;
                            text-overflow: ellipsis !important;
                        }
                        .stDataFrame td:hover {
                            white-space: normal !important;
                            overflow: visible !important;
                            background-color: #fff !important;
                            z-index: 1 !important;
                        }
                        </style>
                        """, unsafe_allow_html=True)
                        st.dataframe(group_df, use_container_width=True, hide_index=True)
            else:
                # Regular table display
                st.subheader("Data Table")
                
                # CSS for table styling
                st.markdown("""
                <style>
                .stDataFrame td {
                    max-width: 300px !important;
                    white-space: nowrap !important;
                    overflow: hidden !important;
                    text-overflow: ellipsis !important;
                }
                .stDataFrame td:hover {
                    white-space: normal !important;
                    overflow: visible !important;
                    background-color: #fff !important;
                    z-index: 1 !important;
                }
                </style>
                """, unsafe_allow_html=True)
                
                st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download filtered data as CSV",
                data=csv,
                file_name=f"{sheet_name}_filtered.csv",
                mime="text/csv"
            )
        else:
            st.info("Select a sheet from the left panel to view its data.")
else:
    st.info("Please upload an Excel file to get started.")
