
import pandas as pd

try:
    df = pd.read_excel('categorias.xlsx')
    print("COLUMNS_START")
    for col in df.columns:
        print(col)
    print("COLUMNS_END")
except Exception as e:
    print(f"Error reading excel: {e}")
