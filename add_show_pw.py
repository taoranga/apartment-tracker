c = open('static/index.html', 'r', encoding='utf-8').read()

# 1. Add showPw state after authErr state
old_state = "const [authErr,setAuthErr]=React.useState('');"
new_state = "const [authErr,setAuthErr]=React.useState('');\n  const [showPw,setShowPw]=React.useState(false);"
c = c.replace(old_state, new_state, 1)

# 2. Replace password field to use showPw toggle
old_pw_field = """<TextField label="\u05e1\u05d9\u05e1\u05de\u05d4" size="small" fullWidth type="password" sx={{mb:2}} value={authForm.password} onChange={e=>setAuthForm({...authForm,password:e.target.value})} onKeyDown={e=>e.key==='Enter'&&(authMode==='login'?doLogin():doRegister())} InputProps={{dir:'ltr'}}/>"""

new_pw_field = """<TextField label="\u05e1\u05d9\u05e1\u05de\u05d4" size="small" fullWidth type={showPw?'text':'password'} sx={{mb:2}} value={authForm.password} onChange={e=>setAuthForm({...authForm,password:e.target.value})} onKeyDown={e=>e.key==='Enter'&&(authMode==='login'?doLogin():doRegister())} InputProps={{dir:'ltr',endAdornment:<InputAdornment position="end"><IconButton size="small" onClick={()=>setShowPw(!showPw)} sx={{p:0.3}}><Icon n={showPw?'visibility_off':'visibility'} s={18}/></IconButton></InputAdornment>}}/>"""

if old_pw_field in c:
    c = c.replace(old_pw_field, new_pw_field, 1)
    print('Replaced password field with toggle')
else:
    print('Password field pattern not found, trying partial match...')
    idx = c.find('type="password"')
    if idx >= 0:
        print(f'Found type="password" at position {idx}')
        print('Context:', repr(c[idx-50:idx+100]))
    else:
        print('No type="password" found at all')

open('static/index.html', 'w', encoding='utf-8', errors='xmlcharrefreplace').write(c)
print('Done. File length:', len(c))
