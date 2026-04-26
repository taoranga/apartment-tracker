c = open('static/index.html', 'r', encoding='utf-8').read()

# Find the notes TextField and add a key prop
old = '<TextField size="small" multiline fullWidth variant="standard" defaultValue={a.notes||\'\'}'
new = '<TextField key={a.id+\'-\'+(a.notes||\'\').length} size="small" multiline fullWidth variant="standard" defaultValue={a.notes||\'\'}'

if old in c:
    c = c.replace(old, new, 1)
    print('Fixed notes TextField with key prop')
else:
    print('Pattern not found, searching...')
    idx = c.find('defaultValue={a.notes')
    if idx >= 0:
        print(f'Found at {idx}:', repr(c[idx-60:idx+40]))

open('static/index.html', 'w', encoding='utf-8', errors='xmlcharrefreplace').write(c)
print('Done. Length:', len(c))
