# Script to fix auth.html by removing duplicate content
with open('templates/auth.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find where the duplicate starts (look for second occurrence of <!DOCTYPE html>)
first_doctype = -1
second_doctype = -1

for i, line in enumerate(lines):
    if '<!DOCTYPE html>' in line:
        if first_doctype == -1:
            first_doctype = i
        else:
            second_doctype = i
            break

if second_doctype > 0:
    # Keep only the first part (before the duplicate)
    lines = lines[:second_doctype]
    
# Write back
with open('templates/auth.html', 'w', encoding='utf-8') as f:
    f.writelines(lines)
    
print(f"Fixed! Removed duplicate content starting at line {second_doctype}")
print(f"File now has {len(lines)} lines")
