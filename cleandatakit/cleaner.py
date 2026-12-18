from pathlib import Path
import pandas as pd

class DataCleaner:
    def __init__(self, source):
        self.data = source.copy() if isinstance(source, pd.DataFrame) else (pd.read_excel(source) if Path(source).suffix.lower() == '.xlsx' else pd.read_csv(source))
        self.report = {}

    def auto_clean(self, duplicates=True, missing=True, formatting=True, invalid_ranges=None):
        df = self.data.copy()
        self.report = {'input_rows': len(df)}
        if formatting:
            for col in df.select_dtypes(include=['object','string']):
                df[col] = df[col].map(lambda x: x.strip() if isinstance(x,str) else x).replace('', pd.NA)
        if duplicates:
            before = len(df)
            df = df.drop_duplicates().copy()
            self.report['duplicates_removed'] = before-len(df)
        for col, (low, high) in (invalid_ranges or {}).items():
            if low > high: raise ValueError('Minimum exceeds maximum')
            values = pd.to_numeric(df[col], errors='coerce')
            mask = values.notna() & ~values.between(low, high)
            self.report[f'{col}_out_of_range'] = int(mask.sum())
            df[col] = values.mask(mask)
        if missing:
            before = int(df.isna().sum().sum())
            for col in df:
                s = df[col]
                if pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s):
                    if s.notna().any(): df[col] = s.fillna(s.median())
                else:
                    mode = s.mode()
                    if not mode.empty: df[col] = s.fillna(mode.iloc[0])
            self.report['missing_filled'] = before-int(df.isna().sum().sum())
        self.report['remaining_missing'] = int(df.isna().sum().sum())
        self.report['output_rows'] = len(df)
        self.data = df.reset_index(drop=True)
        return self

    def export(self, path):
        if Path(path).suffix.lower() == '.xlsx': self.data.to_excel(path,index=False)
        else: self.data.to_csv(path,index=False)
