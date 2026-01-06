import pandas as pd

df = pd.read_excel('resultados_anonima.xlsx')

print('\n' + '='*60)
print('ESTADO FINAL DE LA EXTRACCIÓN')
print('='*60)

# Count non-N/A values
visa_ok = ((~df['p_visa_12'].isna()) & (df['p_visa_12'] != 'N/A')).sum()
master_ok = ((~df['p_master_12'].isna()) & (df['p_master_12'] != 'N/A')).sum()
naranja_ok = ((~df['p_naranja_12'].isna()) & (df['p_naranja_12'] != 'N/A')).sum()
anonima_ok = ((~df['p_la_anonima_12'].isna()) & (df['p_la_anonima_12'] != 'N/A')).sum()

print(f'\n[OK] Visa 12:      {visa_ok}/10 ({visa_ok*10}%)')
print(f'[OK] Master 12:    {master_ok}/10 ({master_ok*10}%)')
print(f'[OK] Naranja 12:   {naranja_ok}/10 ({naranja_ok*10}%)')
print(f'[OK] Anónima 12:   {anonima_ok}/10 ({anonima_ok*10}%)')

total = visa_ok + master_ok + naranja_ok + anonima_ok
print(f'\n[TOTAL] {total}/40 campos ({total/40*100:.1f}%)')

if total == 40:
    print('\n*** PERFECTO! Todos los datos fueron extraídos exitosamente. ***')
else:
    print(f'\n[!] Faltan {40-total} campos.')
    print('\nProductos con datos faltantes:')
    
    for idx, row in df.iterrows():
        missing = []
        if pd.isna(row['p_visa_12']) or row['p_visa_12'] == 'N/A':
            missing.append('Visa')
        if pd.isna(row['p_master_12']) or row['p_master_12'] == 'N/A':
            missing.append('Master')
        if pd.isna(row['p_naranja_12']) or row['p_naranja_12'] == 'N/A':
            missing.append('Naranja')
        if pd.isna(row['p_la_anonima_12']) or row['p_la_anonima_12'] == 'N/A':
            missing.append('Anónima')
        
        if missing:
            print(f'\n  • {row["nombre"]}')
            print(f'    Faltantes: {", ".join(missing)}')

print('\n' + '='*60)
