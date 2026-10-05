import csv
import os

base_dir = r"c:\Users\Frank\Meine Ablage\Eisenbahn\Franky\PlatformIO\DRG39\data\rollmaterial"
p_csv_path = os.path.join(base_dir, "p.csv")
g_csv_path = os.path.join(base_dir, "g.csv")
f_csv_path = os.path.join(base_dir, "fahrzeuge.csv")

encoding = 'cp1252'

id_to_gattung = {}

# 1. Read p.csv and g.csv
for filepath in [p_csv_path, g_csv_path]:
    with open(filepath, 'r', encoding=encoding) as f:
        # Use csv reader to handle quoted multiline if any
        # But wait, original p.csv has ";Etc" lines. 
        lines = f.readlines()
        header = None
        for i, line in enumerate(lines):
            if 'Gattung' in line and 'Id' in line:
                header = line.strip('\n').split('\t')
                header_idx = i
                break
        if not header:
            continue
        gattung_idx = header.index('Gattung')
        id_idx = header.index('Id')
        
        for line in lines[header_idx+1:]:
            if line.startswith(';') or line.strip() == '':
                continue
            parts = line.strip('\n').split('\t')
            if len(parts) > max(gattung_idx, id_idx):
                val_id = parts[id_idx].strip()
                val_gattung = parts[gattung_idx].strip()
                if val_id:
                    id_to_gattung[val_id] = val_gattung

print(f"Loaded {len(id_to_gattung)} mappings")

# 2. Read fahrzeuge.csv and append Gattung
with open(f_csv_path, 'r', encoding=encoding, newline='') as f:
    # Read raw to avoid messing up formatting unnecessarily
    content = f.read()

# Using a simple parser for the CSV
import re

out_lines = []
rows = content.split('\n')
# Need to merge rows that are part of a quoted multiline field
merged_rows = []
in_quotes = False
current_row = ""
for row in rows:
    current_row += row
    quote_count = current_row.count('"')
    if quote_count % 2 == 1:
        current_row += '\n'
        in_quotes = True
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
    for i in range(header_idx):
        out_lines.append(merged_rows[i])
        
    header_parts = merged_rows[header_idx].split('\t')
    if 'Gattung' in header_parts:
        print("Gattung already in fahrzeuge.csv")
    else:
        gb_idx = header_parts.index('Gattungsbezirk')
        header_parts.insert(gb_idx, 'Gattung')
        out_lines.append('\t'.join(header_parts))
        
        for row in merged_rows[header_idx+1:]:
            if not row.strip():
                # End of file or empty line
                out_lines.append(row)
                continue
                
            # If the row is just a comment, don't try to parse it
            if row.startswith(';') and not '\t' in row:
                out_lines.append(row)
                continue
                
            parts = row.split('\t')
            
            # Extract ID from parts[0]
            val_id_raw = parts[0]
            if '\n' in val_id_raw:
                val_id = val_id_raw.split('\n')[-1].strip('"').strip()
            else:
                val_id = val_id_raw.strip('"').strip()
                
            gattung = id_to_gattung.get(val_id, "")
            
            if len(parts) >= gb_idx:
                parts.insert(gb_idx, gattung)
            else:
                while len(parts) < gb_idx:
                    parts.append('')
                parts.append(gattung)
            out_lines.append('\t'.join(parts))

    import shutil
    shutil.copy2(f_csv_path, f_csv_path + '.bak3')
    
    with open(f_csv_path, 'w', encoding=encoding, newline='') as f:
        # Join with '\n', avoiding extra newlines
        f.write('\n'.join(out_lines))
        
    print("Updated fahrzeuge.csv successfully")
