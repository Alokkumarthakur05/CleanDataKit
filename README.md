# CleanDataKit

A starter open-source Python toolkit and Streamlit interface for cleaning CSV and Excel data.

## Quick start (Windows / VS Code)

Open this folder in VS Code and run in the terminal:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Upload `examples/customers.csv`. Select duplicate removal, optional missing-value imputation, and optionally validate age between 0 and 120. Review the report and export your data.

## Python API

```python
from cleandatakit import DataCleaner
c = DataCleaner('examples/customers.csv')
c.auto_clean(invalid_ranges={'age': (0,120)})
print(c.report)
c.export('cleaned.csv')
```

Numeric missing values use the median; other columns use the mode. Entirely missing columns remain missing. Range validation is explicitly configured; the tool does not infer domain rules. Imputation can distort data, so review results before use. The original input is not overwritten unless you explicitly export to the same path.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

## Publish

Create a GitHub repository and upload the contents of this folder. Review the code and license first. This is a starter project, not an established package; PyPI name availability has not been checked and no publication or user adoption is claimed.

## Application Screenshots

### 1. Data Upload and Original Dataset

![Homepage](Screenshots/Homepage.png.webp)

### 2. Data Cleaning and Validation

![Cleaning Options](Screenshots/Cleaning-options.png.webp)

### 3. Cleaning Report and Export

![Cleaning Report](Screenshots/Cleaning-report.png.webp)
