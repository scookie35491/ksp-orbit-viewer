import re,sys,json,glob,math
def parse(txt):
    txt=re.sub(r'//[^\n]*','',txt)
    toks=re.findall(r'\{|\}|[^\n{}]+',txt)
    root={'_k':[]};st=[root];pend=None
    for t in toks:
        if t=='{':
            n={'_name':(pend or '').strip(),'_k':[]};st[-1]['_k'].append(n);st.append(n);pend=None
        elif t=='}':
            st.pop();pend=None
        else:
            t=t.strip()
            if not t: continue
            if '=' in t:
                k,v=t.split('=',1);st[-1]['_k'].append((k.strip(),v.strip()));pend=None
            else: pend=t
    return root
def kids(n,name): return [c for c in n['_k'] if isinstance(c,dict) and re.sub(r'[:\[].*','',c['_name'].lstrip('@%')) == name]
KEYRE=re.compile(r'([^:\s*/+-]+)(?::NEEDS\[([^\]]*)\])?\s*([*/+-]?)$')
def _m(c,k):
    m=KEYRE.match(c[0].lstrip('@%'))
    if not m or m.group(1)!=k: return None
    if m.group(2) and not m.group(2).startswith('!'): return None   # skip Principia-only variants
    return m
def val(n,k):
    for c in n['_k']:
        if isinstance(c,tuple):
            m=_m(c,k)
            if m and not m.group(3): return c[1]
def ops(n,k):
    return [(m.group(3),float(c[1])) for c in n['_k'] if isinstance(c,tuple) for m in [_m(c,k)] if m and m.group(3)]
def bodies(path):
    out=[]
    r=parse(open(path,encoding='utf-8-sig',errors='ignore').read())
    def walk(n):
        for c in n['_k']:
            if isinstance(c,dict):
                nm=c['_name'];base=re.sub(r'[:\[].*','',nm.lstrip('@%'))
                if base=='Body': out.append((nm,c))
                else: walk(c)
    walk(r);return out
def info(nm,b):
    d={'cfgname':val(b,'name') or re.search(r'\[(.*?)\]',nm).group(1) if '[' in nm else val(b,'name'),'patch':nm.startswith('@')}
    d['later']=val(b,'cbNameLater')
    for t in kids(b,'Template'): d['template']=val(t,'name')
    for o in kids(b,'Orbit'):
        for k in ['color','referenceBody','semiMajorAxis','eccentricity','inclination','longitudeOfAscendingNode','argumentOfPeriapsis','meanAnomalyAtEpoch','meanAnomalyAtEpochD','epoch']:
            v=val(o,k)
            if v is not None:d[k]=v
    for p in kids(b,'Properties'):
        for k in ['radius','geeASL','gravParameter','mass','rotationPeriod','initialRotation','tidallyLocked','displayName','isHomeWorld','sphereOfInfluence']:
            v=val(p,k)
            if v is not None:d[k]=v
    for a in kids(b,'Atmosphere'):
        v=val(a,'maxAltitude') or val(a,'altitude')
        if v: d['atm']=v
    return d
if __name__=='__main__':
    for f in sys.argv[1:]:
        for nm,b in bodies(f): print(json.dumps(info(nm,b)),'#',f.split('/')[-1])
