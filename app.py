import streamlit as st
import pandas as pd

st.set_page_config(page_title="Stock Sector Mapper", layout="wide")
st.title("📊 Stock Sector & Industry Mapper")

# ---------- LOAD STOCK MASTER ----------
@st.cache_data
def load_stock_master():
    df = pd.read_csv("stock_master.csv")

    # Normalize column names internally
    df.columns = df.columns.str.strip()

    # Rename to standard internal names
    rename_map = {
        "Symbol": "symbol",
        "Sector": "sector",
        "Industry": "industry"
    }

    missing_cols = [c for c in rename_map if c not in df.columns]
    if missing_cols:
        st.error(f"❌ stock_master.csv missing columns: {missing_cols}")
        st.stop()

    df = df.rename(columns=rename_map)

    # Clean symbol values
    df["symbol"] = df["symbol"].astype(str).str.upper().str.strip()

    return df


stock_master = load_stock_master()
st.success(f"Loaded {len(stock_master)} stocks successfully")

# ---------- FILE UPLOAD ----------
st.subheader("📤 Upload Your File")

uploaded_file = st.file_uploader(
    "Upload CSV or Excel file containing a 'Symbol' column",
    type=["csv", "xlsx"]
)

# ---------- PROCESS UPLOADED FILE ----------
if uploaded_file is not None:
  if uploaded_file is not None:

    # ---------- ORIGINAL FILENAME ----------
    original_name = uploaded_file.name.rsplit(".", 1)[0]

    # ---------- READ FILE ----------
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        user_df = pd.read_csv(uploaded_file)

    elif file_name.endswith(".xlsx"):
        user_df = pd.read_excel(uploaded_file)

    else:
        st.error("❌ Unsupported file type")
        st.stop()

    # ---------- NORMALIZE ----------
    user_df.columns = user_df.columns.str.strip()

    if "Symbol" not in user_df.columns:
        st.error("❌ Uploaded file must contain a 'Symbol' column")
        st.stop()

    user_df = user_df.rename(columns={"Symbol": "symbol"})
    user_df["symbol"] = user_df["symbol"].astype(str).str.upper().str.strip()

    st.write("### Uploaded File Preview")
    st.dataframe(user_df.head(20), use_container_width=True)

    # ---------- MERGE ----------
    merged_df = user_df.merge(
        stock_master[["symbol", "sector", "industry"]],
        on="symbol",
        how="left"
    )

    st.success("✅ Sector & Industry mapped successfully")

    output_df = merged_df.rename(columns={
        "symbol": "Symbol",
        "sector": "Sector",
        "industry": "Industry"
    })

    st.write("### Updated File Preview")
    st.dataframe(output_df.head(20), use_container_width=True)

    # ---------- DOWNLOAD ----------
    st.subheader("💾 Save Updated File")

    # Save as CSV
    csv_data = output_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Save as CSV",
        data=csv_data,
        file_name=f"{original_name}-updated.csv",
        mime="text/csv"
    )

    # Save as XLSX
    from io import BytesIO
    excel_buffer = BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        output_df.to_excel(writer, index=False, sheet_name="Updated Data")

    st.download_button(
        label="⬇️ Save as XLSX",
        data=excel_buffer.getvalue(),
        file_name=f"{original_name}-updated.xlsx",
        mime="application/vnd.openxmlformats-officedsheetml.sheet"
    )
