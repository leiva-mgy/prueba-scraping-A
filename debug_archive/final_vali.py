
import pandas as pd
import os

file_path = "resultados_anonima.xlsx"
if os.path.exists(file_path):
    df = pd.read_excel(file_path)
    
    # Check specific columns
    na_visa = df['p_visa_12'].isna().sum() + (df['p_visa_12'] == 'N/A').sum()
    na_master = df['p_master_12'].isna().sum() + (df['p_master_12'] == 'N/A').sum()
    na_naranja = df['p_naranja_12'].isna().sum() + (df['p_naranja_12'] == 'N/A').sum()
    na_anonima = df['p_la_anonima_12'].isna().sum() + (df['p_la_anonima_12'] == 'N/A').sum()
    
    print(f"Final Report:")
    print(f"N/A in Visa: {na_visa}")
    print(f"N/A in Master: {na_master}")
    print(f"N/A in Naranja: {na_naranja}")
    print(f"N/A in Anonima: {na_anonima}")

else:
    print("File not found.")
