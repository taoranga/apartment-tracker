c = open('static/index.html', 'r', encoding='utf-8').read()

# 1. Make # column sortable
old_hdr = '<TableCell width={30}>#</TableCell>'
new_hdr = '<TableCell width={30} sx={{cursor:"pointer",userSelect:"none"}} onClick={()=>toggleSort("_idx")}># {sortIcon("_idx")}</TableCell>'
c = c.replace(old_hdr, new_hdr, 1)

# 2. Add _idx to items before sorting
old_sort = '{[...list].sort((a,b)=>{'
new_sort = '{[...list].map((x,idx)=>({...x,_idx:idx+1})).sort((a,b)=>{'
c = c.replace(old_sort, new_sort, 1)

# 3. Display a._idx instead of i+1
if ">{i+1}" in c:
    old_cell = "<TableCell sx={{color:'#999'}}>{i+1}"
    new_cell = "<TableCell sx={{color:'#999'}}>{a._idx}"
    c = c.replace(old_cell, new_cell, 1)
    print('Changed i+1 to a._idx')

# 4. Add _idx to sort comparison
old_logic = "if(!sortBy)return 0;"
new_logic = "if(!sortBy)return 0;\n                if(sortBy==='_idx')return sortDir==='asc'?a._idx-b._idx:b._idx-a._idx;"
if '_idx' not in c[c.find('if(!sortBy)'):c.find('if(!sortBy)')+200]:
    c = c.replace(old_logic, new_logic, 1)
    print('Added _idx sort logic')

open('static/index.html', 'w', encoding='utf-8', errors='xmlcharrefreplace').write(c)
print('Done. Length:', len(c))
