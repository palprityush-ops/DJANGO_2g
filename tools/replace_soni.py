#!/usr/bin/env python3
import os
import re
import sqlite3

ROOT = os.path.dirname(os.path.dirname(__file__))
DB_PATH = os.path.join(ROOT, 'db.sqlite3')

# File extensions to process
TEXT_EXTS = {'.py', '.html', '.txt', '.md', '.json', '.yml', '.yaml', '.ini', '.cfg', '.css', '.js'}

re_soni = re.compile(r'soni', flags=re.IGNORECASE)

replacements = [('soni', 'pal')]

changed_files = []

for dirpath, dirnames, filenames in os.walk(ROOT):
    # skip virtualenv and media and staticfiles
    if '/.venv/' in dirpath.replace('\\','/') or '/.venv' in dirpath.replace('\\','/'):
        continue
    if '/media/' in dirpath.replace('\\','/') or '/staticfiles/' in dirpath.replace('\\','/'):
        continue
    for fn in filenames:
        # skip db and binary files
        if fn == 'db.sqlite3':
            continue
        name, ext = os.path.splitext(fn)
        if ext.lower() in TEXT_EXTS:
            path = os.path.join(dirpath, fn)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    s = f.read()
            except Exception:
                continue
            if re_soni.search(s):
                new = re_soni.sub(lambda m: 'pal' if m.group(0).islower() else ('Pal' if m.group(0)[0].isupper() else 'PAL'), s)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(new)
                changed_files.append(path)

print('Modified files:')
for p in changed_files:
    print(' -', p)

# Now update sqlite3 text fields
if os.path.exists(DB_PATH):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    updated = []
    for tbl_row in c.execute("SELECT name FROM sqlite_master WHERE type='table'"):
        tbl = tbl_row[0]
        cols = [row[1] for row in c.execute(f"PRAGMA table_info('{tbl}')")]
        for col in cols:
            try:
                # find rows where column contains 'soni' case-insensitive
                c.execute(f"SELECT rowid, {col} FROM '{tbl}' WHERE LOWER({col}) LIKE '%soni%'")
                rows = c.fetchall()
                for row in rows:
                    rowid, val = row
                    if not isinstance(val, str):
                        continue
                    newval = re_soni.sub(lambda m: 'pal' if m.group(0).islower() else ('Pal' if m.group(0)[0].isupper() else 'PAL'), val)
                    if newval != val:
                        c.execute(f"UPDATE '{tbl}' SET {col} = ? WHERE rowid = ?", (newval, rowid))
                        updated.append((tbl, col, rowid))
            except Exception:
                continue
    conn.commit()
    conn.close()
    print('DB updates:', len(updated))
    for u in updated:
        print(' -', u)
else:
    print('No database found at', DB_PATH)
