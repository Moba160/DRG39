import os
import re
import shutil

base_dir = r"c:\Users\Frank\Meine Ablage\Eisenbahn\Franky\PlatformIO\DRG39\data\rollmaterial"
f_csv_path = os.path.join(base_dir, "fahrzeuge.csv")

encoding = 'cp1252'

with open(f_csv_path, 'r', encoding=encoding, newline='') as f:
    content = f.read()

out_lines = []
rows = content.split('\n')

merged_rows = []
current_row = ""
for row in rows:
    current_row += row
    if current_row.count('"') % 2 == 1:
        current_row += '\n'
    else:
        merged_rows.append(current_row)
        current_row = ""

header_idx = -1
for i, row in enumerate(merged_rows):
    if 'Gattungsbezirk' in row and 'ID' in row.upper():
        header_idx = i
        break

if header_idx == -1:
    print("Header not found")
else:
    for i in range(header_idx + 1):
        out_lines.append(merged_rows[i])
        
    header_parts = merged_rows[header_idx].split('\t')
    gb_idx = header_parts.index('Gattungsbezirk')
    gat_idx = header_parts.index('Gattung')
    
    for row in merged_rows[header_idx+1:]:
        if not row.strip():
            out_lines.append(row)
            continue
            
        if row.startswith(';') and not '\t' in row:
            out_lines.append(row)
            continue
            
        parts = row.split('\t')
        
        val_id_raw = parts[0]
        if '\n' in val_id_raw:
            val_id = val_id_raw.split('\n')[-1].strip('"').strip()
        else:
            val_id = val_id_raw.strip('"').strip()
            
        if val_id.startswith('L'):
            # Move from Gattungsbezirk to Gattung
            if len(parts) > gb_idx:
                gb_val = parts[gb_idx]
                parts[gat_idx] = gb_val
                parts[gb_idx] = '' # Clear Gattungsbezirk
                
        out_lines.append('\t'.join(parts))

    shutil.copy2(f_csv_path, f_csv_path + '.bak4')
    
    with open(f_csv_path, 'w', encoding=encoding, newline='') as f:
        f.write('\n'.join(out_lines))
        
    print("Updated fahrzeuge.csv for Loks successfully")
