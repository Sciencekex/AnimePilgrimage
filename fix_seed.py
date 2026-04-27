"""Fix seed data - remove SQL comments from Python dict"""
import re
path = r"c:\Users\22004\Desktop\project-idea\AnimePilgrimage\database\seed_data.py"
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Remove "-- ..." comments from lines inside dict (before }) 
# Strategy: strip comments from lines that have a key: value pattern followed by --
lines = content.split('\n')
fixed = []
for line in lines:
    # Only clean dict-embedded comment lines (indented + has key:val + has --)
    if line.strip().startswith('"') and '--' in line:
        # Keep only content before --
        clean = line.split('--')[0].rstrip()
        # Ensure trailing comma
        if not clean.rstrip().endswith(','):
            clean = clean.rstrip() + ','
        fixed.append(clean)
    else:
        fixed.append(line)

content = '\n'.join(fixed)
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print("Comments cleaned!")
