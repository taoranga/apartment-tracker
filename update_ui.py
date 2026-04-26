c = open('static/index.html', 'r', encoding='utf-8').read()

# 1. Add edit button before delete button
delete_tooltip = '<Tooltip title="\u05de\u05d7\u05e7" arrow>'
edit_plus_delete = '''<Tooltip key="edit" title="\u05e2\u05e8\u05d5\u05da" arrow>
                          <IconButton size="small" color="primary" onClick={()=>{setEid(a.id);setForm({location:a.location,price:a.price,details:a.details,condition:a.condition||'-',notes:a.notes||'',link:a.link||'',status:a.status});setDlg(true)}} sx={{p:0.4}}>
                            <Icon n="edit" s={16}/>
                          </IconButton>
                        </Tooltip>
                        <Tooltip title="\u05de\u05d7\u05e7" arrow>'''
c = c.replace(delete_tooltip, edit_plus_delete, 1)

# 2. Add "NEW" chip for recently added apartments (last 24 hours)
old_row_num = "<TableCell sx={{color:'#999'}}>{i+1}</TableCell>"
new_row_num = """<TableCell sx={{color:'#999'}}>{i+1}{a.created_at&&(Date.now()-new Date(a.created_at+'Z').getTime()<86400000)?<Chip label="\u05d7\u05d3\u05e9" size="small" color="success" sx={{ml:0.5,height:18,fontSize:'0.65rem'}}/>:null}</TableCell>"""
c = c.replace(old_row_num, new_row_num, 1)

open('static/index.html', 'w', encoding='utf-8').write(c)
print('Done: added edit button + NEW badge')
