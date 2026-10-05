import csv
import sys
import os

def main():
    base_dir = r"c:\Users\Frank\Meine Ablage\Eisenbahn\Franky\PlatformIO\DRG39\data\rollmaterial"
    p_csv_path = os.path.join(base_dir, "p.csv")
    g_csv_path = os.path.join(base_dir, "g.csv")
    f_csv_path = os.path.join(base_dir, "fahrzeuge.csv")
    
    encoding = 'cp1252'
    
    # 1. Read p.csv and g.csv and build a dictionary of ID -> Gattung
    id_to_gattung = {}
    
    for filepath in [p_csv_path, g_csv_path]:
        with open(filepath, 'r', encoding=encoding) as f:
            lines = f.readlines()
            # Find header
            header_line_idx = -1
            for i, line in enumerate(lines):
                if 'Gattung' in line and 'Id' in line:
                    header_line_idx = i
                    break
            
            if header_line_idx == -1:
                print(f"Could not find header in {filepath}")
                continue
                
            header = lines[header_line_idx].strip('\n').split('\t')
            try:
                gattung_idx = header.index('Gattung')
                id_idx = header.index('Id')
            except ValueError:
                print(f"Gattung or Id not found in header of {filepath}")
                continue
                
            for line in lines[header_line_idx+1:]:
                if line.startswith(';') or line.strip() == '':
                    continue
                parts = line.strip('\n').split('\t')
                if len(parts) > max(gattung_idx, id_idx):
                    val_id = parts[id_idx].strip()
                    val_gattung = parts[gattung_idx].strip()
                    if val_id:
                        id_to_gattung[val_id] = val_gattung

    print(f"Loaded {len(id_to_gattung)} Gattung mappings.")

    # 2. Read fahrzeuge.csv and add Gattung column
    with open(f_csv_path, 'r', encoding=encoding) as f:
        lines = f.readlines()
        
    out_lines = []
    
    header_idx = -1
    for i, line in enumerate(lines):
        if 'Gattungsbezirk' in line and 'ID' in line.upper():
            header_idx = i
            break

    if header_idx == -1:
        print("Could not find header in fahrzeuge.csv")
        return

    # Process everything before header verbatim
    for i in range(header_idx):
        out_lines.append(lines[i])
        
    header_parts = lines[header_idx].strip('\n').split('\t')
    gb_idx = header_parts.index('Gattungsbezirk')
    
    # Check if Gattung already exists
    if 'Gattung' in header_parts:
        print("Gattung column already exists in fahrzeuge.csv")
        # We might need to update it, let's just error out for now
        return
        
    header_parts.insert(gb_idx, 'Gattung')
    out_lines.append('\t'.join(header_parts) + '\n')
    
    for line in lines[header_idx+1:]:
        if line.startswith(';'):
            # It's a comment or special line, handle it carefully
            if line.startswith('";'): # Like ";Dampfloks\nL1"
                # This needs careful splitting
                # Actually, fahrzeuge.csv has comments mixed with data?
                # The example showed:
                # ";Dampfloks
                # L1"	II	DRG	01^0-2	01 004 ...
                pass
            out_lines.append(line)
            continue
            
        parts = line.strip('\n').split('\t')
        
        # Handle special lines that start with quotes and newlines
        if parts[0].startswith('";'):
            # The ID might be in parts[0].split('\n')[-1].strip('"')
            parts0_split = parts[0].split('\n')
            if len(parts0_split) > 1:
                val_id = parts0_split[-1].strip('"')
            else:
                val_id = parts[0].strip('"')
        else:
            val_id = parts[0].strip('"')
            
        val_gattung = id_to_gattung.get(val_id, "")
        
        if len(parts) >= gb_idx:
            parts.insert(gb_idx, val_gattung)
        else:
            # Short line, just append empty strings up to gb_idx and then gattung
            while len(parts) < gb_idx:
                parts.append('')
            parts.append(val_gattung)
            
        out_lines.append('\t'.join(parts) + '\n')

    # Save a backup
    import shutil
    shutil.copy2(f_csv_path, f_csv_path + ".bak")

    with open(f_csv_path, 'w', encoding=encoding) as f:
        f.writelines(out_lines)
        
    print(f"Updated {f_csv_path}")

if __name__ == '__main__':
    main()
