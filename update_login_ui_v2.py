c = open('static/index.html', 'r', encoding='utf-8').read()

# 1. Add user state after existing state declarations
old_state = "const [err,setErr]=React.useState('');"
new_state = """const [err,setErr]=React.useState('');
  const [user,setUser]=React.useState(null);
  const [authMode,setAuthMode]=React.useState('login');
  const [authForm,setAuthForm]=React.useState({email:'',password:'',first_name:'',last_name:''});
  const [authLoading,setAuthLoading]=React.useState(true);
  const [authErr,setAuthErr]=React.useState('');"""
c = c.replace(old_state, new_state, 1)

# 2. Add auth check on mount - modify existing useEffect
old_effect = "const load=async()=>{setApts(await(await fetch('/api/apartments')).json())};\n  React.useEffect(()=>{load()},[]);"
new_effect = """const load=async()=>{
    const r=await fetch('/api/apartments');
    if(r.status===401){setUser(null);setAuthLoading(false);return}
    setApts(await r.json());
  };
  const checkAuth=async()=>{
    try{const r=await fetch('/api/me');if(r.ok){setUser(await r.json());await load()}else{setUser(null)}}
    catch(e){setUser(null)}
    finally{setAuthLoading(false)}
  };
  const doLogin=async()=>{
    setAuthErr('');
    const r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:authForm.email,password:authForm.password})});
    const d=await r.json();
    if(!r.ok){setAuthErr(d.error);return}
    setUser(d);await load();
  };
  const doRegister=async()=>{
    setAuthErr('');
    if(!authForm.first_name||!authForm.last_name){setAuthErr('\u05de\u05dc\u05d0 \u05e9\u05dd \u05e4\u05e8\u05d8\u05d9 \u05d5\u05de\u05e9\u05e4\u05d7\u05d4');return}
    if(authForm.password.length<6){setAuthErr('\u05e1\u05d9\u05e1\u05de\u05d4 \u05de\u05d9\u05e0\u05d9\u05de\u05d5\u05dd 6 \u05ea\u05d5\u05d5\u05d9\u05dd');return}
    const r=await fetch('/api/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(authForm)});
    const d=await r.json();
    if(!r.ok){setAuthErr(d.error);return}
    setUser(d);await load();
  };
  const doLogout=async()=>{
    await fetch('/api/logout',{method:'POST'});
    setUser(null);setApts([]);
  };
  React.useEffect(()=>{checkAuth()},[]);"""
c = c.replace(old_effect, new_effect, 1)

# 3. Add login screen - insert right after <CssBaseline/>
old_baseline = "<CssBaseline/>\n    <AppBar"
login_screen = """<CssBaseline/>
    {authLoading?<Box sx={{display:'flex',justifyContent:'center',mt:10}}><Typography>\u05d8\u05d5\u05e2\u05df...</Typography></Box>:
    !user?(
      <Container maxWidth="xs" sx={{mt:8}}>
        <Paper sx={{p:4,textAlign:'center'}}>
          <Typography variant="h5" sx={{mb:3,color:'#1565c0'}}>\ud83c\udfe0 \u05e9\u05de\u05d5\u05dc\u05d9\u05e7 \u05d5\u05d7\u05df</Typography>
          <Typography variant="body2" color="text.secondary" sx={{mb:3}}>{authMode==='login'?'\u05d4\u05ea\u05d7\u05d1\u05e8\u05d5\u05ea':'\u05d4\u05e8\u05e9\u05de\u05d4'}</Typography>
          {authMode==='register'&&<><TextField label="\u05e9\u05dd \u05e4\u05e8\u05d8\u05d9" size="small" fullWidth sx={{mb:1.5}} value={authForm.first_name} onChange={e=>setAuthForm({...authForm,first_name:e.target.value})}/><TextField label="\u05e9\u05dd \u05de\u05e9\u05e4\u05d7\u05d4" size="small" fullWidth sx={{mb:1.5}} value={authForm.last_name} onChange={e=>setAuthForm({...authForm,last_name:e.target.value})}/></>}
          <TextField label="\u05d0\u05d9\u05de\u05d9\u05d9\u05dc" size="small" fullWidth sx={{mb:1.5}} value={authForm.email} onChange={e=>setAuthForm({...authForm,email:e.target.value})} InputProps={{dir:'ltr'}}/>
          <TextField label="\u05e1\u05d9\u05e1\u05de\u05d4" size="small" fullWidth type="password" sx={{mb:2}} value={authForm.password} onChange={e=>setAuthForm({...authForm,password:e.target.value})} onKeyDown={e=>e.key==='Enter'&&(authMode==='login'?doLogin():doRegister())} InputProps={{dir:'ltr'}}/>
          {authErr&&<Alert severity="error" sx={{mb:2,fontSize:'0.85rem'}}>{authErr}</Alert>}
          <Button variant="contained" fullWidth onClick={authMode==='login'?doLogin:doRegister} sx={{mb:1.5}}>
            {authMode==='login'?'\u05db\u05e0\u05d9\u05e1\u05d4':'\u05d4\u05e8\u05e9\u05de\u05d4'}
          </Button>
          <Button size="small" onClick={()=>{setAuthMode(authMode==='login'?'register':'login');setAuthErr('')}}>
            {authMode==='login'?'\u05d0\u05d9\u05df \u05dc\u05da \u05d7\u05e9\u05d1\u05d5\u05df? \u05d4\u05d9\u05e8\u05e9\u05dd':'\u05d9\u05e9 \u05dc\u05da \u05d7\u05e9\u05d1\u05d5\u05df? \u05d4\u05ea\u05d7\u05d1\u05e8'}
          </Button>
        </Paper>
      </Container>
    ):(
    <><AppBar"""
c = c.replace(old_baseline, login_screen, 1)

# 4. Add user name and logout to AppBar
old_appbar_title = """<Typography variant="h6" sx={{color:'#1565c0'}}>&#x1f3e0; \u05e9\u05de\u05d5\u05dc\u05d9\u05e7 \u05d5\u05d7\u05df \u2014 \u05d8\u05e8\u05e7\u05e8 \u05d3\u05d9\u05e8\u05d5\u05ea</Typography>"""
new_appbar_title = """<Typography variant="h6" sx={{color:'#1565c0',flexGrow:1}}>&#x1f3e0; \u05e9\u05de\u05d5\u05dc\u05d9\u05e7 \u05d5\u05d7\u05df \u2014 \u05d8\u05e8\u05e7\u05e8 \u05d3\u05d9\u05e8\u05d5\u05ea</Typography>
          <Typography variant="body2" sx={{color:'#666',mr:1}}>\u05e9\u05dc\u05d5\u05dd {user.first_name}</Typography>
          <Button size="small" onClick={doLogout} sx={{color:'#999'}}>\u05d9\u05e6\u05d9\u05d0\u05d4</Button>"""
c = c.replace(old_appbar_title, new_appbar_title, 1)

# 5. Close the conditional rendering - add </> before the last </ThemeProvider>
old_end = "  </ThemeProvider>);"
new_end = "  </></>)}</ThemeProvider>);"
c = c.replace(old_end, new_end, 1)

open('static/index.html', 'w', encoding='utf-8', errors='xmlcharrefreplace').write(c)
print('Login UI added')
