import base64,datetime as dt,html,json,os,pathlib,sys,urllib.request
from calendar_source import public_calendar,select_calendar
root=pathlib.Path(__file__).resolve().parents[1]
assets=root/'assets'
cache=root/'data/dashboard.json'
user='komalmore24'
names=['mountaincar-dueling-dqn', 'emotion-playlists', 'stock-volatility-forecasting', 'quantum-encoding-medical-imaging']
def fetch():
    q="""query($u:String!){user(login:$u){
    followers{totalCount}
    contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}
    repositories(first:100,privacy:PUBLIC,ownerAffiliations:[OWNER]){
    totalCount nodes{name pushedAt stargazerCount}}}}"""
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=q,variables=dict(u=user))).encode(),{'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as f: result=json.load(f)
    if result.get('errors'): raise ValueError(result['errors'])
    u=result['data']['user']
    repos=u['repositories']
    if repos['totalCount']>100:
        raise ValueError('Repository count exceeds this profile’s 100-repository limit')
    api=[a for w in u['contributionsCollection']['contributionCalendar']['weeks'] for a in w['contributionDays']]
    labels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    old=json.loads(cache.read_text()) if cache.exists() else {}
    previous=old.get('days',{}) if old.get('mode')=='Contributions' else {}
    try:
        days,total=public_calendar(user)
        days,total,source=select_calendar(previous,days,total,'Public GitHub calendar')
    except (OSError,ValueError,KeyError) as exc:
        print('::warning::Public calendar unavailable or stale. Using API.',type(exc).__name__)
        days={x['date']:labels.index(x['contributionLevel']) for x in api}
        total=sum(x['contributionCount'] for x in api)
        days,total,source=select_calendar(previous,days,total,'API-visible activity')
    print(source,min(days),max(days),'active days',sum(bool(x) for x in days.values()),'total',total)
    return dict(updated=dt.datetime.now(dt.timezone.utc).date().isoformat(),days=days,total=total,source=source,mode='Contributions',repos=repos['totalCount'],followers=u['followers']['totalCount'],stars=sum(r['stargazerCount'] for r in repos['nodes']),updates={r['name']:r['pushedAt'][:10] for r in repos['nodes'] if r['name'] in names and r['pushedAt']})
src=root/'source'
d=json.loads(cache.read_text()) if '--offline' in sys.argv else fetch()
days=d['days']
live=d['mode']=='Contributions'
total=d['total']
def enc(p):return base64.b64encode((src/p).read_bytes()).decode()
blue='#1e90ff'
teal='#1abc9c'
red='#FC427B'
royal='#3742fa'
fg='#edf1fa'
muted='#aab4c7'
edge='#303950'
bg='#11141b'
def box(x,y,w,h,c,r=0,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>'
def text(x,y,s,size=19,c=fg,t=.1,bold=False,anchor='start'):
    s=html.escape(str(s))
    a=f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{600 if bold else 400}" text-anchor="{anchor}">{s}</text>'
    if t is None:return a
    return f'<g style="animation:write {max(.2,len(s)*.017):.3f}s steps({len(s)},end) {t}s both">{a}</g>'
def save(file,h,a,color=bg):
    heading='' if file!='profile' else "@font-face{font-family:Neon;font-weight:700;src:url(data:font/otf;base64,"+enc('neon-bold.otf')+") format('opentype')}"
    out=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1060" height="{h}" viewBox="0 0 1060 {h}">
<style>@font-face{{font-family:Neon;src:url(data:font/otf;base64,{enc('neon.otf')}) format('opentype')}}{heading}
text{{font-family:Neon,'Monaspace Neon',monospace;letter-spacing:-.5px}}
g{{transform-box:fill-box}}
@keyframes write{{from{{clip-path:inset(0 100% 0 0) fill-box}}to{{clip-path:inset(0 0 0 0) fill-box}}}}
@keyframes settle{{0%,35%{{opacity:0}}52%{{opacity:.6;transform:translate(6px,0)}}62%{{transform:translate(-4px,0)}}80%,100%{{opacity:1;transform:none}}}}
@keyframes drop{{0%{{opacity:0;transform:translateY(-175px)}}27%,59%{{opacity:.9}}100%{{opacity:0;transform:translateY(164px)}}}}
@keyframes pop{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.matrix{{display:none}}}}
</style>
<rect x="1" y="1" width="1058" height="{h-2}" rx="13" fill="{color}" stroke="{edge}" stroke-width="2"/>{a}</svg>'''
    (assets/(file+'.svg')).write_text(out,encoding='utf-8')
def bar(cmd,tag):
    a=box(2,2,1056,46,'#161d2e',11)+box(2,34,1056,15,'#161d2e')+box(2,49,1056,1,edge)
    for i,c in enumerate([red,royal,teal]):a+=f'<circle cx="{24+18*i}" cy="25" r="5.5" fill="{c}"/>'
    return a+text(89,32,'komal@github:~$',18,fg,0,True)+text(260,32,cmd,18,blue,.28,True)+text(1034,31,tag,16,muted,.5,False,'end')
a=bar('whoami --verbose','README.md')
a+=text(24,82,'PORTRAIT / ASCII',16,blue)+text(397,82,'1960 × 1960',15,muted,.18,False,'end')+box(416,67,1,453,edge)
a+=f'<image x="15" y="103" width="390" height="390" style="animation:settle 1.45s both" xlink:href="data:image/png;base64,{enc("portrait.png")}"/>'
import random
rng=random.Random(977)
a+='<clipPath id="mask"><rect x="19" y="98" width="383" height="392"/></clipPath><g clip-path="url(#mask)" class="matrix">'
for i in range(27):
    a+=f'<g opacity="0" style="animation:drop .95s {rng.random()*.45:.3f}s both">'
    for j in range(10):
        a+=text(21+i*14,151+j*24,rng.choice('01:tsc+/#'),15,['#444','#666','#999','#ccc'][j//3],None)
    a+='</g>'
a+='</g>'+text(24,515,'github.com/komalmore24',18,muted,1.4)
a+=text(441,82,'SYSTEM.INFO',16,blue)+text(1034,82,'@komalmore24',17,muted,.3,False,'end')
a+='''<g style="animation:write .86s steps(10) .28s both"><text x="439" y="141" fill="#fff" style="font-family:Neon,'Monaspace Neon',monospace;font-size:59px;font-weight:700;letter-spacing:1px;stroke:white;stroke-width:1.05px">KOMAL MORE</text></g>'''
a+=box(441,158,592,1,edge)
for i,(key,val) in enumerate([('Role', 'AI Engineer & Data Analyst'), ('Degree', 'M.S. in Artificial Intelligence'), ('School', 'Dakota State University'), ('Research', 'LLM safety · RAG security'), ('Location', 'Madison, South Dakota'), ('Tools', 'Python · PyTorch · SQL · Jupyter'), ('Focus', 'AI agents · Language models · Analytics')]):
    y=187+i*32
    a+=text(441,y,key,19,'#62afff',.7+i*.19,True)+text(539,y,':',18,muted,None)+text(564,y,val,18.2,fg,.84+i*.19)
a+=box(441,399,592,1,edge)+text(441,428,'GITHUB.STATS',16,blue,1.8)+text(1034,428,d.get("updated",max(days)),16,muted,1.9,False,'end')
for i,(k,v,c) in enumerate([('PUBLIC REPOS',d['repos'],teal),('FOLLOWERS',d['followers'],royal),('REPO STARS',d['stars'],red) ] if live else [('TOOLS SHOWN',8,teal),('PROJECTS SHOWN',4,royal),('PAPERS',2,red)]):
    x=441+201*i
    a+=box(x,446,3,64,c)+text(x+16,486,v,36,fg,2+i*.12,True)+text(x+16,510,k,16,muted,2.05+i*.12)
save('profile',536,a)
for i,(name,desc,line,stack) in enumerate([
('MountainCar','How can a car climb a hill when its engine is too weak to drive straight up?', 'I trained a Dueling Double DQN agent to build momentum in MountainCar-v0.','PyTorch · DQN'),
('Emotion Playlists','Can a model recognize facial expressions across images?', 'My EfficientNet-B2 model reached 86% validation accuracy. I exported it to ONNX.','EfficientNet-B2 · ONNX'),
('Stock Volatility Forecasting','How does model choice affect volatility forecasts?', 'I compared RNNs, LSTMs and Transformers across 27 configurations.','PyTorch · Time series'),
('Quantum Medical Imaging','How does data encoding affect medical image classification?', 'I benchmarked amplitude, angle and hybrid encodings using PennyLane.','PennyLane · QML')]):
    c=[blue,royal,red,royal][i]
    a=box(20,20,4,134,c)+text(44,43,'0'+str(i+1)+' /',18,('#8791ff' if c==royal else c),.1,True)+text(114,44,name,25,fg,.23,True)
    a+=text(1018,42,stack+'   ↗',18,muted,.4,False,'end')+text(44,82,desc,20,'#85bdff',.5)+text(44,114,line,19,fg,.8)
    a+=text(44,151,names[i]+('   /   Last push  '+d['updates'][names[i]] if names[i] in d['updates'] else ''),16,muted,1.25)
    save('project'+str(i),174,a)
a=bar('ls ~/toolbox','LANGUAGES + TOOLS')
for i,(file,label) in enumerate(zip('python pytorch jupyter numpy pandas fastapi postgresql git'.split(),'Python PyTorch Jupyter NumPy pandas FastAPI PostgreSQL Git'.split())):
    x=82+i*128
    a+=f'<g style="animation:pop .32s {i*.075:.3f}s both">'+box(x-31,73,62,62,'#d5dedc' if file in ('pandas','jupyter','numpy') else '#21292e',12)
    a+=f'<image x="{x-23}" y="81" height="46" width="46" xlink:href="data:image/svg+xml;base64,{enc("icons/"+file+".svg")}"/></g>'
    a+=text(x,160,label,16,fg,.34+i*.075,False,'middle')
save('tools',184,a)
a=bar('cat ~/research/papers.md','RESEARCH')
a+=text(28,93,'LLM safety & retrieval-augmented generation',27,fg,.28,True)+text(28,129,'IEEE ICAIC 2026  /  Two co-authored papers',19,blue,.5)
a+=text(28,167,'Mid-Generation Jailbreaks in Open-Source LLMs Using a Pause-and-Edit Attack',18.5,fg,.85)+text(28,199,'Zero-Shot Tokenizer Transfer for Targeted Attacks on Retrieval-Augmented Generation',18.5,fg,1.15)
save('research',226,a)
a=bar('cat ~/experience.log','EXPERIENCE')
for i,(topic,line) in enumerate([('Cupule Technology', 'Agentic AI Engineer · May–Oct 2026'), ('Dakota State University', 'Graduate Research Assistant · CyberAg AI Research Assistant'), ('Amazon', 'CAP Associate · 2023–2024'), ('Solapur University', 'Data Analyst · 2020–2022')]):
    a+=text(26,87+35*i,topic,18.5,'#62afff',.3+i*.22,True)+text(317,87+35*i,line,18.5,fg,.6+i*.22)
save('learning',221,a)
# A streak counts consecutive dates in the displayed UTC window.
run=best=0
for k in sorted(days):
    run=run+1 if days[k]>0 else 0
    best=max(run,best)
a=box(2,2,1056,43,'#2a2b2c',10)+box(2,32,1056,14,'#2a2b2c')
a+=box(19,13,28,21,'#3742fa',3)+text(21,29,'>_',17,fg,None,True)+text(530,30,'Windows PowerShell',17,fg,0,False,'middle')+text(946,29,'–   □   ×',17,muted,None)
prompt=r'C:\GitHub\komalmore24>'
def ps(y,t):
    return text(24,y,'PS',17,'#FC427B',t)+text(56,y,prompt,17,blue,t+.07)
a+=ps(80,.1)+text(300,80,'./activity --user komalmore24 --year',17,fg,.5)
a+=text(24,113,'[OK] '+d['source'] if live else 'Waiting for first GitHub refresh',17,'#1abc9c',1)+text(1034,113,min(days)+'  →  '+max(days),17,muted,1,False,'end')
colors=['#1c252e','#64213e','#A82D59','#FC427B','#FF9AB9']
start=dt.date.fromisoformat(min(days))
start-=dt.timedelta(days=(start.weekday()+1)%7)
for j,label in enumerate('Sun Mon Tue Wed Thu Fri Sat'.split()):
    a+=text(24,175+j*20,label,15,fg,.9)
prev=-4
for k,v in sorted(days.items()):
    date=dt.date.fromisoformat(k)
    w,j=divmod((date-start).days,7)
    x=78+w*min(18,945//max(1,(dt.date.fromisoformat(max(days))-start).days//7))
    if date.day==1 and w-prev>=3 and w<=51:
        a+=text(x,146,date.strftime('%b'),15,fg,1)
        prev=w
    level=v
    a+=box(x,163+j*20,13,13,colors[level],2,f'style="animation:pop .24s {1+w*.018:.3f}s both;transform-box:fill-box"')
if live: a+=text(24,335,(f'{total} contributions  ·  ' if total is not None else '')+f'{sum(v>0 for v in days.values())} active days',18,fg,1.55)
a+=text(764,334,'Less',16,muted,1.55)+text(988,334,'More',16,muted,1.55)
for i,c in enumerate(colors):a+=box(828+i*28,321,15,15,c,2)
if not live: a+=text(24,335,'Activity will appear after sync',18,fg,1.55)
a+=text(24,366,'' if not live else f'Streak ending {max(days)}   {run}d     /     Longest in window   {best}d',17,'#FC427B',1.75)+ps(404,2.1)+box(300,389,10,19,fg,0,'style="animation:blink 1.1s steps(2) infinite"')
save('activity',426,a,'#0c0c0c')
cache.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
