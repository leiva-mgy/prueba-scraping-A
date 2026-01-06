
import pandas as pd

df = pd.read_excel("resultados_anonima.xlsx")

# Find rows with N/A
problematic = df[(df['p_visa_12'].isna()) | (df['p_visa_12'] == 'N/A')]

if not problematic.empty:
    for idx, row in problematic.iterrows():
        print(f"URL: {row['url']}")
        print(f"Visa: {row['p_visa_12']}")
        print(f"Master: {row['p_master_12']}")
        print(f"Naranja: {row['p_naranja_12']}")
        print(f"Anonima: {row['p_la_anonima_12']}")
        print("-" * 80)
