"""Rebuild the R_* body tables in index.html from the mods' own cfg files.

Sources (clone into tools/src/ or set KSP_SRC):
  curl -L https://raw.githubusercontent.com/alexmoon/ksp/gh-pages/src/celestialbodies.coffee -o stock.coffee
  git clone --depth 1 https://github.com/Poodmund/Outer-Planets-Mod
  git clone --depth 1 https://github.com/ExosLab/Minor-Planets-Expansion MPE
  git clone --depth 1 https://github.com/KSP-RO/RealSolarSystem
  git clone --depth 1 --filter=blob:limit=1m https://github.com/Galileo88/JNSQ   (large repo)
  curl -L https://raw.githubusercontent.com/meyerweb/ksp-resonant-orbit-data/main/systems.js -o mw.js
    (stock body colours "chosen based on the in-game appearance"; mod bodies use their cfg Orbit color)

Usage:  python3 tools/gen_systems.py {stock|opmmpe|rss|jnsq|jnsq1} [-v]
Prints a JS array of rows [name,parent,R,mu,a,e,i,LAN,AoP,M0(rad),epoch,atmTop,SOI,colour]
to paste over the matching const R_* in index.html.  -v prints a summary instead.
"""
import os,sys,re,glob,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kop import bodies,info
D=os.environ.get('KSP_SRC',os.path.join(os.path.dirname(os.path.abspath(__file__)),'src'))+'/'
G0=9.80665
# ---- stock (alexmoon/ksp src/celestialbodies.coffee: mass, radius, orbit(ref,a,e,i,LAN,AoP,M0 rad)) ----
GS=6.674e-11
stock={}
for m in re.finditer(r'CelestialBody\.(\w+) = \w+ = new CelestialBody\(([^,]+),\s*([^,]+),\s*([^,]+),\s*(null|new Orbit\((\w+),\s*([^)]*)\))',open(D+'stock.coffee').read()):
    n=m.group(1);mass=float(m.group(2));R=float(m.group(3))
    d={'name':n,'R':R,'mu':GS*mass,'parent':None}
    if m.group(6):
        a,e,i,O,w,M0=[float(x) for x in m.group(7).split(',')]
        d.update(parent=m.group(6),a=a,e=e,i=i,O=O,w=w,M0=M0,ep=0)
    stock[n]=d
stock['Kerbol']['name']='Sun'
for d in stock.values():
    if d['parent']=='Kerbol':d['parent']='Sun'
stock={('Sun' if k=='Kerbol' else k):v for k,v in stock.items()}
stock['Kerbin']['atm']=70000
def hexc(v):
    v=v.strip()
    if v.startswith('#'):
        h=v[1:];h=''.join(c*2 for c in h) if len(h)==3 else h[:6];return '#'+h.lower()
    m=re.match(r'RGBA?\(([^)]*)\)',v)
    if m:return '#'+''.join('%02x'%int(float(x)) for x in m.group(1).split(',')[:3])
    return '#'+''.join('%02x'%round(min(1,max(0,float(x)))*255) for x in v.split(',')[:3])
MW=open(D+'mw.js',encoding='utf-8').read()
def mwcolors(section):
    i=MW.index('"'+section+'"');j=MW.find('\n\t"',i+5);blk=MW[i:j if j>0 else None]
    return {n:hexc(c) for n,c in re.findall(r'"([^"]+)"\s*:\s*\{[^{}]*?"color":\s*"([^"]+)"',blk)}
STOCKC=mwcolors('KSP Stock');RSSC=mwcolors('Real Solar System')
for k,v in stock.items():v['color']=STOCKC.get('Kerbol' if k=='Sun' else k)
def kop(files,base,patches=()):
    out={k:dict(v) for k,v in base.items()}
    raw=[]
    for f in files:
        for nm,b in bodies(f): raw.append(info(nm,b))
    for p in patches:
        for nm,b in bodies(p): raw.append(info(nm,b))
    for d in raw:
        n=d.get('cfgname')
        if not n or n.startswith(('@','!')):continue
        n=n.replace("'","")
        if d['patch'] and n not in out: continue
        cur=out.get(n)
        if cur is None or not d['patch']:
            t=d.get('template');tpl=dict(stock.get(t,{})) if t else {}
            if n in out and not d['patch']: tpl=dict(out[n]) if t==n else tpl
            cur=tpl;cur['name']=n;cur.pop('atm',None) if t!=n else None
        def f(k):return float(d[k])
        if 'radius' in d:cur['R']=f('radius')
        if 'gravParameter' in d:cur['mu']=f('gravParameter')
        elif 'geeASL' in d:cur['mu']=f('geeASL')*G0*cur['R']**2
        elif 'radius' in d and 'mass' not in d and n in stock and not d['patch']: pass
        if 'referenceBody' in d:cur['parent']=d['referenceBody']
        for k,kk in [('semiMajorAxis','a'),('eccentricity','e'),('inclination','i'),('longitudeOfAscendingNode','O'),('argumentOfPeriapsis','w'),('epoch','ep')]:
            if k in d and not d[k].startswith('#'):cur[kk]=f(k)
        # ModuleManager '@key' edits only keys that exist, so a patch keeps the original form (rad / D=deg)
        if 'meanAnomalyAtEpochD' in d and (not d['patch'] or cur.get('_mk')=='D'):cur['M0']=math.radians(f('meanAnomalyAtEpochD'));cur['_mk']='D'
        elif 'meanAnomalyAtEpoch' in d and (not d['patch'] or cur.get('_mk')!='D'):cur['M0']=f('meanAnomalyAtEpoch');cur['_mk']='R'
        if 'atm' in d:cur['atm']=f('atm')
        if d.get('color'):cur['color']=hexc(d['color'])
        if 'sphereOfInfluence' in d:cur['soi']=f('sphereOfInfluence')
        if 'rotationPeriod' in d and not d['rotationPeriod'].startswith('#'):cur['rot']=f('rotationPeriod')
        if 'initialRotation' in d:cur['initRot']=f('initialRotation')
        cur.setdefault('ep',0)
        out[n]=cur
    return out
opm=sorted(glob.glob(D+'Outer-Planets-Mod/GameData/OPM/KopernicusConfigs/**/*.cfg',recursive=True))
mpe=sorted(glob.glob(D+'MPE/Gamedata/MPE/KopConfigs/*.cfg'))
opmmpe=kop(opm+mpe,stock,[D+'MPE/Gamedata/MPE/Patches/PlanetMods/MPE_OPM.cfg'])
rssf=[f for f in sorted(glob.glob(D+'RealSolarSystem/GameData/RealSolarSystem/RSSKopernicus/**/*.cfg',recursive=True)) if 'Oblate' not in f and 'Asteroids' not in f]
rss=kop(rssf,{})
ren={'Kerbin':'Earth'}
rss={ren.get(k,k):v for k,v in rss.items()}
for v in rss.values():
    v['name']=ren.get(v['name'],v['name'])
    if v.get('parent') in ren:v['parent']=ren[v['parent']]
    if v.get('parent'):v['ep']=-31542641.784
rss['Sun']['color']=RSSC['Sun']
def emit(sysd,root):
    order=[];
    def rec(n):
        order.append(n)
        kids=sorted([k for k,v in sysd.items() if v.get('parent')==n],key=lambda k:sysd[k]['a'])
        for k in kids:rec(k)
    rec(root)
    missing=set(sysd)-set(order)
    assert not missing,missing
    rows=[]
    for n in order:
        v=sysd[n]
        if v.get('parent'):
            soi=v.get('soi') or v['a']*(v['mu']/sysd[v['parent']]['mu'])**0.4
            r=[n,v['parent'],v['R'],v['mu'],v['a'],v['e'],v['i'],v['O'],v['w'],round(v['M0'],6),v.get('ep',0),v.get('atm',0),round(soi),v.get('color') or '#888888']
        else: r=[n,None,v['R'],v['mu'],v.get('color') or '#ffee99']
        rows.append(r)
    def g(x):
        if isinstance(x,float):
            s=('%.12g'%x)
            return s
        return json.dumps(x)
    return '[\n'+',\n'.join(' ['+','.join(g(x) for x in r)+']' for r in rows)+']'
# ---- JNSQ: base cfgs + Optional Mods/JNSQ_Rescale/Rescale_1X patches ----
from kop import parse,kids,val,ops
J=D+'JNSQ/'
jn=kop(sorted(glob.glob(J+'GameData/JNSQ/JNSQ_Bodies/*.cfg')),{})
for v in jn.values():
    for k in ('_mk',):v.pop(k,None)
jn['Kerbin']['initRot']=jn['Kerbin'].get('initRot',0)+180   # JNSQ_Configs/OffsetTime.cfg
def apply_ops(x,lst):
    for op,v in lst:
        x={'*':x*v,'/':x/v,'+':x+v,'-':x-v}[op]
    return x
def rescale(base):
    out={k:dict(v) for k,v in base.items()}
    for f in sorted(glob.glob(J+'Optional Mods/JNSQ_Rescale/Rescale_1X/GameData/JNSQ_Rescale/JNSQ_Bodies/*.cfg')):
        r=parse(open(f,encoding='utf-8-sig',errors='ignore').read())
        for top in r['_k']:
            if not isinstance(top,dict):continue
            for b in top['_k']:
                if not isinstance(b,dict):continue
                m=re.match(r'@Body\[(.*?)\]',b['_name'])
                if not m or m.group(1) not in out:continue
                v=out[m.group(1)];R0=v['R']
                for p in kids(b,'Properties'):
                    v['R']=apply_ops(v['R'],ops(p,'radius'))
                    if 'rot' in v:v['rot']=apply_ops(v['rot'],ops(p,'rotationPeriod'))
                for o in kids(b,'Orbit'):
                    if 'a' in v:v['a']=apply_ops(v['a'],ops(o,'semiMajorAxis'))
                for a in kids(b,'Atmosphere'):
                    x=val(a,'altitude')
                    if x:v['atm']=float(x)
                v['mu']*= (v['R']/R0)**2      # Kopernicus mu = geeASL*g0*R^2, geeASL unchanged
    return out
jnsq1=rescale(jn)
def fixj(d):
    d={('Jool' if k=='Jool2' else k):v for k,v in d.items()}
    for v in d.values():
        if v.get('parent')=='Jool2':v['parent']='Jool'
        v.pop('soi',None) if False else None
    return d
jn=fixj(jn);jnsq1=fixj(jnsq1)
for x in (jn,jnsq1):x['Sun']['color']=STOCKC['Kerbol']   # JNSQ Sun.cfg has no orbit colour
if __name__=='__main__':
    which=sys.argv[1]
    S={'stock':stock,'opmmpe':opmmpe,'rss':rss,'jnsq':jn,'jnsq1':jnsq1}[which]
    if '-v' in sys.argv:
        for k,v in S.items():print(k,{x:v.get(x) for x in ('R','a','rot','atm','initRot')})
    else:print(emit(S,'Sun'))
