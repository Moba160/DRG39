import os

replacements = {
    # Double UTF-8 (from double conversion)
    b'\xc3\x83\xc2\xa4': b'\xc3\xa4', # ä
    b'\xc3\x83\xc2\xb6': b'\xc3\xb6', # ö
    b'\xc3\x83\xc2\xbc': b'\xc3\xbc', # ü
    b'\xc3\x83\x84': b'\xc3\x84', # Ä
    b'\xc3\x83\x96': b'\xc3\x96', # Ö
    b'\xc3\x83\x9c': b'\xc3\x9c', # Ü
    b'\xc3\x83\x9f': b'\xc3\x9f', # ß
    b'\xc3\x82\xc2\xb4': b'\xc2\xb4', # ´ (acute)
    b'\xc3\xa2\x82\xac': b'\xe2\x82\xac', # €
    
    # CP1252 -> UTF-8
    b'\xe4': b'\xc3\xa4', # ä
    b'\xf6': b'\xc3\xb6', # ö
    b'\xfc': b'\xc3\xbc', # ü
    b'\xc4': b'\xc3\x84', # Ä
    b'\xd6': b'\xc3\x96', # Ö
    b'\xdc': b'\xc3\x9c', # Ü
    b'\xdf': b'\xc3\x9f', # ß
    b'\xb4': b'\xc2\xb4', # ´
    b'\x80': b'\xe2\x82\xac', # €
    b'\xa7': b'\xc2\xa7', # §
    b'\xb0': b'\xc2\xb0', # °
}

def fix_file(filepath):
    print(f"Fixing {filepath}...")
    with open(filepath, 'rb') as f:
        data = f.read()
    
    import shutil
    shutil.copy2(filepath, filepath + '.bak_encoding')

    for old, new in replacements.items():
        data = data.replace(old, new)
        
    with open(filepath, 'wb') as f:
        f.write(data)
    print(f"Fixed {filepath}")

base_dir = r"c:\Users\Frank\Meine Ablage\Eisenbahn\Franky\PlatformIO\DRG39\data\rollmaterial"
fix_file(os.path.join(base_dir, "fahrzeuge.csv"))
fix_file(os.path.join(base_dir, "p.csv"))
fix_file(os.path.join(base_dir, "g.csv"))
