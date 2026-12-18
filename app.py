import sys
import subprocess
from streamlit.runtime.scriptrunner import get_script_run_ctx

# Direct run from VS Code
if __name__ == "__main__" and get_script_run_ctx(suppress_warning=True) is None:
    subprocess.run([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        __file__,
        "--server.address",
        "127.0.0.1"
    ])
    sys.exit()

import streamlit as st
import pandas as pd
import hashlib
from io import BytesIO
from cleandatakit import DataCleaner

# Page configuration
st.set_page_config(
    page_title="CleanDataKit",
    page_icon="🧹",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #0f172a,
        #1e3a8a,
        #2563eb
    );
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 900px;
    padding-top: 8rem;
    padding-bottom: 3rem;
}

h1 {
    text-align: center;
    color: white !important;
    font-size: 55px !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: white !important;
}

[data-testid="stCaptionContainer"] p {
    text-align: center;
    color: #dbeafe !important;
    font-size: 18px;
}

[data-testid="stWidgetLabel"] p {
    color: white !important;
}

[data-testid="stFileUploader"] label {
    justify-content: center;
    width: 100%;
}

[data-testid="stFileUploader"] label p {
    color: white !important;
    font-size: 18px;
    text-align: center;
}

[data-testid="stFileUploaderDropzone"] {
    background-color: #eff6ff;
    border: 2px dashed #60a5fa;
    border-radius: 15px;
    padding: 25px;
}

[data-testid="stFileUploaderDropzone"] p,
[data-testid="stFileUploaderDropzone"] span,
[data-testid="stFileUploaderDropzone"] small {
    color: #1e3a8a !important;
}

.stButton > button {
    background-color: #ffffff;
    color: #1e3a8a;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    width: 100%;
    padding: 12px;
}

.stButton > button:hover {
    background-color: #dbeafe;
    color: #1e40af;
}

.stDownloadButton > button {
    background-color: white;
    color: #1e3a8a;
    border-radius: 10px;
    font-weight: 600;
    width: 100%;
}

</style>
""", unsafe_allow_html=True)

# Main heading
st.title("CleanDataKit")

st.caption(
    "Inspect, clean and export tabular data."
)

# File upload
f = st.file_uploader(
    "Upload CSV or XLSX",
    type=["csv", "xlsx"]
)

if f:

    try:

        # Reset previous results when a new file is uploaded
        file_signature = hashlib.sha256(f.getvalue()).hexdigest()

        if st.session_state.get("file_signature") != file_signature:
            st.session_state["file_signature"] = file_signature
            st.session_state.pop("clean_result", None)

        # Read uploaded file
        if f.name.lower().endswith(".xlsx"):
            df = pd.read_excel(f)
        else:
            df = pd.read_csv(f)

        # Original data
        st.subheader("Original Data")

        st.dataframe(
            df.head(100),
            use_container_width=True
        )

        # Cleaning options
        st.subheader("Cleaning Options")

        dup = st.checkbox(
            "Remove duplicate rows",
            value=True
        )

        missing = st.checkbox(
            "Fill missing values (median / mode)",
            value=False
        )

        fmt = st.checkbox(
            "Trim text and treat empty strings as missing",
            value=True
        )

        # Numeric column validation
        cols = st.multiselect(
            "Numeric columns to validate",
            list(df.select_dtypes(include="number").columns)
        )

        ranges = {}

        for c in cols:

            col1, col2 = st.columns(2)

            with col1:
                minimum = st.number_input(
                    f"{c}: Minimum",
                    value=0.0,
                    key=f"min_{c}"
                )

            with col2:
                maximum = st.number_input(
                    f"{c}: Maximum",
                    value=100.0,
                    key=f"max_{c}"
                )

            ranges[c] = (minimum, maximum)

        # Clean data
        if st.button("Clean Data"):

            st.session_state.pop("clean_result", None)

            if any(low > high for low, high in ranges.values()):

                st.error(
                    "Minimum value cannot be greater than maximum value."
                )

            else:

                with st.spinner("Cleaning your dataset..."):

                    result = DataCleaner(df).auto_clean(
                        dup,
                        missing,
                        fmt,
                        ranges
                    )

                    st.session_state["clean_result"] = result

        # Display cleaning results
        if "clean_result" in st.session_state:

            result = st.session_state["clean_result"]

            st.success("Data cleaning completed successfully!")

            st.subheader("Cleaned Data")

            st.dataframe(
                result.data.head(100),
                use_container_width=True
            )

            # Cleaning report
            st.subheader("Cleaning Report")

            st.json(result.report)

            # Download buttons
            st.subheader("Download Cleaned Dataset")

            col1, col2 = st.columns(2)

            with col1:

                st.download_button(
                    label="Download CSV",
                    data=result.data.to_csv(index=False),
                    file_name="cleaned.csv",
                    mime="text/csv"
                )

            with col2:

                buf = BytesIO()

                result.data.to_excel(
                    buf,
                    index=False
                )

                st.download_button(
                    label="Download Excel",
                    data=buf.getvalue(),
                    file_name="cleaned.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

    except Exception as exc:

        st.error(str(exc))

else:

    st.session_state.pop("clean_result", None)
    st.session_state.pop("file_signature", None)
