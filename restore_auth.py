# Fix auth.html - restore from backup and get first 381 lines (original length)
with open('templates/auth.html.bak', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# The original file should be 381 lines, take first 381 lines
original_lines = lines[:381]

with open('templates/auth_original.html', 'w', encoding='utf-8') as f:
    f.writelines(original_lines)

print(f"Created auth_original.html with {len(original_lines)} lines")
