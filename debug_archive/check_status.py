
import pandas as pd

df = pd.read_excel("resultados_anonima.xlsx")

# Check status
na_visa = (df['p_visa_12'].isna() | (df['p_visa_12'] == 'N/A')).sum()
na_master = (df['p_master_12'].isna() | (df['p_master_12'] == 'N/A')).sum()
na_naranja = (df['p_naranja_12'].isna() | (df['p_naranja_12'] == 'N/A')).sum()
na_anonima = (df['p_la_anonima_12'].isna() | (df['p_la_anonima_12'] == 'N/A')).sum()

print("Estado actual de los datos:")
print(f"  Visa 12:      {10 - na_visa}/10 completos ({na_visa} N/A)")
print(f"  Master 12:    {10 - na_master}/10 completos ({na_master} N/A)")
print(f"  Naranja 12:   {10 - na_naranja}/10 completos ({na_naranja} N/A)")
print(f"  Anónima 12:   {10 - na_anonima}/10 completos ({na_anonima} N/A)")

total_na = na_visa + na_master + na_naranja + na_anonima
total_fields = 40
print(f"\nTotal: {total_fields - total_na}/{total_fields} campos completos ({(total_fields - total_na) / total_fields * 100:.1f}%)")

if na_visa > 0 or na_master > 0 or na_naranja > 0 or na_anonima > 0:
    print("\nProductos con datos faltantes:")
    problematic = df[(df['p_visa_12'].isna()) | (df['p_visa_12'] == 'N/A') |
                     (df['p_master_12'].isna()) | (df['p_master_12'] == 'N/A') |
                     (df['p_naranja_12'].isna()) | (df['p_naranja_12'] == 'N/A') |
                     (df['p_la_anonima_12'].isna()) | (df['p_la_anonima_12'] == 'N/A')]
    
    for idx, row in problematic.iterrows():
        print(f"\n  {row['nombre']}")
        print(f"    URL: {row['url']}")
        if pd.isna(row['p_visa_12']) or row['p_visa_12'] == 'N/A':
            print(f"    ❌ Visa: N/A")
        if pd.isna(row['p_master_12']) or row['p_master_12'] == 'N/A':
            print(f"    ❌ Master: N/A")
        if pd.isna(row['p_naranja_12']) or row['p_naranja_12'] == 'N/A':
            print(f"    ❌ Naranja: N/A")
        if pd.isna(row['p_la_anonima_12']) or row['p_la_anonima_12'] == 'N/A':
            print(f"    ❌ Anónima: N/A")
