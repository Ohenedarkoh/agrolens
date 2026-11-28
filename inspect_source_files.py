import pandas as pd
from pathlib import Path



files = {
    "SRID":Path("data/Commodity prices _04.11.25.csv"),
    "FAOSTAT":Path("data/FAOSTAT_data_en_11-23-2026 .csv"),
    "WFP":Path("data/wfp_food_prices_gha.csv"),
}


for source,file_path in files.items():
    df=pd.read_csv(file_path)


    print(f"\n{'=' * 50}")
    print(f"Source: {source}")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Column names: {df.columns.tolist()}")