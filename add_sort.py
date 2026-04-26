c = open('static/index.html', 'r', encoding='utf-8').read()

# 1. Add sort state after showPw state
old_state = "const [showPw,setShowPw]=React.useState(false);"
new_state = """const [showPw,setShowPw]=React.useState(false);
  const [sortBy,setSortBy]=React.useState(null);
  const [sortDir,setSortDir]=React.useState('asc');
  const toggleSort=(col)=>{if(sortBy===col)setSortDir(d=>d==='asc'?'desc':'asc');else{setSortBy(col);setSortDir('asc')}};
  const sortIcon=(col)=>sortBy===col?(sortDir==='asc'?'\u25b2':'\u25bc'):'\u25bd';"""
c = c.replace(old_state, new_state, 1)

# 2. Sort the list before rendering
old_map = "{list.map((a,i)=>("
new_map = """{[...list].sort((a,b)=>{
                if(!sortBy)return 0;
                let va=a[sortBy]||'',vb=b[sortBy]||'';
                if(sortBy==='price'){va=parseFloat(va)||0;vb=parseFloat(vb)||0;return sortDir==='asc'?va-vb:vb-va}
                return sortDir==='asc'?va.localeCompare(vb,'he'):vb.localeCompare(va,'he');
              }).map((a,i)=>("""
c = c.replace(old_map, new_map, 1)

# 3. Make headers clickable
c = c.replace(
    '<TableCell>\u05de\u05d9\u05e7\u05d5\u05dd</TableCell>',
    '<TableCell sx={{cursor:"pointer",userSelect:"none"}} onClick={()=>toggleSort("location")}>\u05de\u05d9\u05e7\u05d5\u05dd {sortIcon("location")}</TableCell>'
)
c = c.replace(
    '<TableCell width={80}>\u05de\u05d7\u05d9\u05e8</TableCell>',
    '<TableCell width={80} sx={{cursor:"pointer",userSelect:"none"}} onClick={()=>toggleSort("price")}>\u05de\u05d7\u05d9\u05e8 {sortIcon("price")}</TableCell>'
)
c = c.replace(
    '<TableCell width={120}>\u05de\u05e6\u05d1</TableCell>',
    '<TableCell width={120} sx={{cursor:"pointer",userSelect:"none"}} onClick={()=>toggleSort("condition")}>\u05de\u05e6\u05d1 {sortIcon("condition")}</TableCell>'
)

open('static/index.html', 'w', encoding='utf-8', errors='xmlcharrefreplace').write(c)
print('Added sort. Length:', len(c))
