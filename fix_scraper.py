import re

with open(r'C:\Users\shpele\apartment-app\scraper.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Clean location - replace the first occurrence of "result.location = loc ||" with cleanup code
old_loc = "result.location = loc || "
new_loc = """// Clean location - take only last line if multiline
    if (loc && loc.includes('\\n')) loc = loc.split('\\n').pop().trim();
    result.location = loc || """
content = content.replace(old_loc, new_loc, 1)

# Fix 2: Clean notes - the notes have junk lines with navigation text
content = content.replace(
    ".trim().substring(0, 300);",
    ".split('\\n').filter(l=>l.trim().length>0).join(' ').replace(/פרטים נוספים/g,'').trim().substring(0, 300);",
    1
)

with open(r'C:\Users\shpele\apartment-app\scraper.js', 'w', encoding='utf-8') as f:
    f.write(content)

print('scraper.js fixed')
