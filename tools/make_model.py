# Makes the 3D model file of one module from its KiCad board and its laser-cut panel. Run with KiCad 7's Python.
#   python3 make_model.py module.json 3d.json [folder with KiCad's 3dmodels]
# module.json is described in the README.
import sys,re,json,base64,math,io,subprocess,os,tempfile
import numpy as np,pcbnew
from PIL import Image,ImageChops
cf=json.load(open(sys.argv[1]));here=os.path.dirname(os.path.abspath(sys.argv[1]));LIB=sys.argv[3] if len(sys.argv)>3 else '/usr/share/kicad/3dmodels'
at=lambda p:os.path.join(here,p)
mm=pcbnew.ToMM
# one board, or "boards": a list of them behind the same panel, which can have the same board more than once
MANY='boards' in cf;BOARDS=cf.get('boards') or [{'board':cf['board'],'place':cf['place']}]
def load(c):
    "the board and where it sits: a turn and a shift from board (right, up, out of the front) to module (right, up, forward; z = 0 is the back of the panel)"
    global b,T,OX,OY,BW,BH,B2W,SH,FILE
    FILE=at(c['board']);b=pcbnew.LoadBoard(FILE);T=mm(b.GetDesignSettings().GetBoardThickness());lines=[d for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]
    xs=[mm(p.x) for d in lines for p in(d.GetStart(),d.GetEnd())];ys=[mm(p.y) for d in lines for p in(d.GetStart(),d.GetEnd())]
    OX,OY=min(xs),min(ys);BW,BH=max(xs)-OX,max(ys)-OY;place=c['place'];B2W=np.array(place.get('turn',[[1,0,0],[0,1,0],[0,0,1]]),float);SH=np.array(place['shift'],float)
def wrl(fn):
    s=re.sub(r'#.*','',open(fn).read());defs={};out={}
    for x in re.split(r'\bShape\b',s):
        m=re.search(r'material\s+(?:DEF\s+(\S+)\s+)?Material\s*\{(.*?)\}',x,re.S);u=re.search(r'material\s+USE\s+(\S+)',x)
        def rd(t):
            q=re.search(r'diffuseColor\s+([\d.eE+ -]+)',t);d=[float(v) for v in q[1].split()[:3]] if q else [.2]*3
            return tuple(round(v,3) for v in d)+(1 if min(d)>.6 else 0,)
        if m:
            c=rd(m[2])
            if m[1]:defs[m[1]]=c
        p=re.search(r'\bpoint\s*\[(.*?)\]',x,re.S);f=re.search(r'coordIndex\s*\[(.*?)\]',x,re.S)
        if not(p and f):continue
        if u:c=defs[u[1]]
        P=np.array(re.findall(r'-?\d*\.?\d+(?:[eE][-+]?\d+)?',p[1]),float).reshape(-1,3)*2.54;q=[]
        for t in map(int,re.findall(r'-?\d+',f[1])):
            if t<0:
                for i in range(1,len(q)-1):out.setdefault(c,[]).append(P[[q[0],q[i],q[i+1]]])
                q=[]
            else:q.append(t)
    return {c:np.array(t) for c,t in out.items()}
SHARED={'PJ398SM':'pj398sm','PJ-316M':'pj316m','RK09K':'rk09k','RK097_Dual_Horizontal':'rk097dual','PinHeader_2x03_P2.54mm_BoardEdge':'edge2x03','PinHeader_2x05_P2.54mm_BoardEdge':'edge2x05'}   # footprints that get a model from the parts folder instead of KiCad's
SHARED.update(cf.get('use',{}))                                              # a module can pick another part for a footprint, like {"RK09K": "rk097n"}
def shared(k,f=None):
    p=json.load(open(f or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','parts',k+'.json')));return {tuple(m['color']):np.array(m['tri']).reshape(-1,3,3) for m in p['mesh']},p
def pack(tri):
    "16-bit points in 1/1000 mm and corner normals, smoothed over edges below 35 degrees"
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);a=np.linalg.norm(n,axis=1);tri=tri[a>1e-9];n=n[a>1e-9];u=n/np.linalg.norm(n,axis=1)[:,None];near={}
    for i,t in enumerate(tri):
        for v in t:near.setdefault(tuple(np.round(v,3)),[]).append(i)
    N=np.zeros_like(tri)
    for i,t in enumerate(tri):
        for k,v in enumerate(t):
            j=near[tuple(np.round(v,3))];w=n[j]*np.where(np.abs(u[j]@u[i])>.82,np.sign(u[j]@u[i]),0)[:,None];s=w.sum(0);N[i,k]=s/(np.linalg.norm(s) or 1)
    e=lambda x:base64.b64encode(x.tobytes()).decode();return [e(np.round(tri.reshape(-1,3)*1000).astype('<i2')),e(np.round(N.reshape(-1,3)*127).astype('i1'))]
Rz=lambda t:np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
FLIP=np.diag([1.,-1,-1])                                                     # parts on the back
r3=lambda v:[round(float(x),4) for x in v]
D={'format':1,'name':cf['name'],'about':cf.get('about',''),'credits':[],'m':{},'parts':[],'leds':[],'nuts':[]}
out=lambda v:B2W@np.array(v,float)                                           # a direction on the board, seen from the module
info={}
name=lambda f:str(f.GetFPID().GetLibItemName());led=lambda f:name(f).startswith(('LED_D3.0mm','LED_3mm_edge'));sh=lambda f:next((v for k,v in SHARED.items() if k in name(f)),None)
for num,c in enumerate(BOARDS):
    load(c);N=len(D['parts'])
    front,back=out([0,0,1]),out([0,0,-1])
    fps=sorted([f for f in b.GetFootprints() if f.Models().size() or led(f) or sh(f)],key=lambda f:(f.GetPosition().y,f.GetPosition().x))
    big=[f for f in fps if sh(f)];small=[f for f in fps if not(led(f) or sh(f) or 'Header' in name(f))]
    for f in fps:
        x,y=mm(f.GetPosition().x)-OX,-(mm(f.GetPosition().y)-OY);fl=f.IsFlipped()
        if led(f):
            q=[(mm(p.GetPosition().x)-OX,-(mm(p.GetPosition().y)-OY)) for p in f.Pads()];cx,cy=np.mean(q,0);i=len(D['leds']);s=[.6+.012*i,.7+.012*i]
            if 'edge' in name(f):                                                # it lies in a notch in the edge of the board, with its short legs flat on pads
                o=B2W@np.array([x,y,-T if fl else 0.])+SH;w=back if fl else front;c=o+w*.4;c[2]=0;p=[B2W@np.array([a,e,-T if fl else 0.])+SH for a,e in q]
                D['leds'].append({'r':f.GetReference(),'o':r3(c),'legs':[r3((a-o)[:2]) for a in p],'len':6.3,'ex':r3(w*30),'s':s,'solder':[r3(a-c) for a in p],'n':r3(w)});continue
            o=B2W@np.array([cx,cy,0])+SH;o[2]=0
            D['leds'].append({'r':f.GetReference(),'o':r3(o),'legs':[r3((B2W@np.array([a-cx,c-cy,0]))[:2]) for a,c in q],'len':round(-(SH[2]-T-1),2),'ex':r3(front*34),'s':s});continue
        k=sh(f) or os.path.basename(f.Models()[0].m_Filename)[:-4]
        if k not in D['m']:
            if sh(f):g,info[k]=shared(k)
            else:g=wrl(os.path.join(LIB,f.Models()[0].m_Filename.split('}/')[-1]))
            D['m'][k]=[[list(c)]+pack(t) for c,t in g.items()]
        R=Rz(math.radians(f.GetOrientationDegrees()))
        if fl:R=R@FLIP
        o=B2W@np.array([x,y,-T if fl else 0.])+SH;side=back if fl else front
        if sh(f):
            s=.42+.15*big.index(f)/len(big);ex=B2W@R@np.array(info[k]['slide'],float)*30 if info[k].get('slide') else side*30
            if info[k]['nut']:n=info[k]['nut'];c=B2W@(np.array([x,y,-T if fl else 0.])+R@np.array(n['at'],float))+SH;D['nuts'].append([*r3(c[:2]),n['r'],'hex' if n.get('hex') else ''])
        elif f in small:s=.02+.22*small.index(f)/len(small);ex=side*32
        else:s=.3;ex=side*46
        D['parts'].append({'r':f.GetReference(),'v':f.GetValue(),'m':k,'R':r3((B2W@R).flatten()),'o':r3(o),'ex':r3(ex),'s':[round(s,3),round(s+.1,3)]})
        if sh(f) and info[k].get('knob'):D['parts'][-1]['knob']=r3(B2W@(np.array([x,y,-T if fl else 0.])+R@np.array(info[k]['knob'],float))+SH)
    if MANY:                                                                 # there is less room next to a board, and the boards come together after their parts
        for p in D['parts'][N:]:p.update(b=num,ex=r3(np.array(p['ex'])*.6),s=[round(v*.75,3) for v in p['s']])
D['credits']=[{'text':f'{a} ({l})','link':u} for a,l,u in(i['by'] for i in info.values() if i['by'])]+[{'text':'Other parts: KiCad libraries (CC-BY-SA 4.0)','link':'https://www.kicad.org/libraries/license/'}]+cf.get('credits',[])
# parts that are on no board, like a ribbon: "extra": [{"part": "plug.json", "name": "Ribbon", "at": [10, -80, 0]}], made like the ones in the parts folder
for x in cf.get('extra',[]):
    k=x['part'][:-5]
    if k not in D['m']:D['m'][k]=[[list(c)]+pack(t) for c,t in shared(k,at(x['part']))[0].items()]
    D['parts'].append({'r':x['name'],'v':'','m':k,'R':[1,0,0,0,1,0,0,0,1],'o':x['at'],'ex':x.get('ex',[0,0,-45]),'s':x.get('s',[.63,.73])})
# the board: its outline, holes and a picture of both sides from the real layers
def plate():
    ps=pcbnew.SHAPE_POLY_SET();b.GetBoardPolygonOutlines(ps);o=ps.Outline(0);poly=[[round(mm(o.CPoint(i).x)-OX,3),round(-(mm(o.CPoint(i).y)-OY),3)] for i in range(o.PointCount())]
    holes=[[round(mm(p.GetPosition().x)-OX,3),round(-(mm(p.GetPosition().y)-OY),3),round(mm(p.GetDrillSize().x),3),round(mm(p.GetDrillSize().y),3)] for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSize().x]
    PX=cf.get('pixels_per_mm',22);tmp=tempfile.mkdtemp()
    def layer(l):
        s,g=f'{tmp}/l.svg',f'{tmp}/l.png';subprocess.run(['kicad-cli','pcb','export','svg',FILE,'-o',s,'--layers',l,'--black-and-white','--page-size-mode','0','--exclude-drawing-sheet'],capture_output=True)
        t=open(s).read();t=re.sub(r'<svg([^>]*?)width="[^"]*"([^>]*?)height="[^"]*"([^>]*?)viewBox="[^"]*"',lambda m:f'<svg{m[1]}width="{BW*PX}"{m[2]}height="{BH*PX}"{m[3]}viewBox="{OX} {OY} {BW} {BH}"',t,count=1,flags=re.S);open(s,'w').write(t)
        subprocess.run(['rsvg-convert','-b','white',s,'-o',g],check=True);return ImageChops.invert(Image.open(g).convert('L'))
    B={'poly':poly,'holes':holes,'size':[round(BW,3),round(BH,3)],'t':round(T,3),'R':r3(B2W.flatten()),'o':r3(SH)}
    for side in 'FB':
        cu,ma,si=(layer(f'{side}.{l}') for l in('Cu','Mask','SilkS'));i=Image.new('RGB',cu.size,(14,66,42));i.paste((24,98,62),mask=cu);i.paste((205,205,200),mask=ImageChops.multiply(ma,cu));i.paste((240,240,235),mask=si)
        q=io.BytesIO();i.save(q,'JPEG',quality=82);B['img'+side]='data:image/jpeg;base64,'+base64.b64encode(q.getvalue()).decode()
    return B
if MANY:                                                                     # every different board once, and where each of them goes
    D['plates'],D['boards'],seen=[],[],{}
    for n,c in enumerate(BOARDS):
        load(c);B=None
        if FILE not in seen:B=plate();seen[FILE]=len(D['plates']);D['plates'].append({k:v for k,v in B.items() if k not in 'Ro'})
        D['boards'].append({'name':c.get('name',''),'plate':seen[FILE],'R':r3(B2W.flatten()),'o':r3(SH),'ex':r3([(n-(len(BOARDS)-1)/2)*cf.get('spread',32),0,0]),'s':[.52,.63]})
else:load(BOARDS[0]);D['board']=plate()
# the panel, from the laser file: red outline and circles are cut, black paths are engraved
s=open(at(cf['panel'])).read();x0,y0,w,h=map(float,re.search(r'viewBox="(-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+)"',s).groups());w+=2*x0;h+=2*y0      # a margin around the panel is fine
# circles in a group called engrave are dots, not holes
dots=lambda m:re.sub(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"[^>]*>',lambda c:'<path d="M%.3f,%sa%s,%s 0 1 0 %.3f,0a%s,%s 0 1 0 -%.3f,0Z"/>'%(float(c[1])-float(c[3]),c[2],c[3],c[3],2*float(c[3]),c[3],c[3],2*float(c[3])),m[0])
s=re.sub(r'<g id="engrave">.*?</g>',dots,s,flags=re.S)
cut=[[float(v) for v in c] for c in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"',s)]+[[round(float(x)+float(r),3),float(y),float(r)] for x,y,r in re.findall(r'"M([\d.]+) ([\d.]+)a([\d.]+) [\d.]+ 0 1 0 ',s)]+[[round((float(a)+float(e))/2,3),float(y),float(r)] for a,y,r,e in re.findall(r'M([\d.]+) ([\d.]+)A([\d.]+) [\d.]+ 0 1 0 ([\d.]+)',s)]
eng=[]
for g,body in re.findall(r'<g([^>]*)>(.*?)</g>',s,re.S):
    if re.search(r'stroke="#(f00|ff0000)"',g):continue
    for t in re.findall(r'<path([^>]*)>',body):
        w0=re.search(r'stroke-width="([\d.]+)"',t);d=re.search(r'\bd="([^"]+)"',t)[1];eng.append([d,float(w0[1])] if w0 else d)
if not eng:eng=re.findall(r'<path[^>]*\bd="([^"]+)"',s)
D['panel']={'size':[w,h],'t':cf.get('panel_thickness',2),'cut':cut,'eng':eng}
# photos of wood for the panel, as tall as the panel: "woods": [{"name": "Birch", "photo": "birch.jpg"}]. Without them the viewer draws the grain
if cf.get('woods'):D['panel']['woods']=[{'name':w['name'],'img':'data:image/jpeg;base64,'+base64.b64encode(open(at(w['photo']),'rb').read()).decode()} for w in cf['woods']]
D['views']=cf['views']
if cf.get('knobs'):D['knobs']=cf['knobs']                                         # {"RV1": 15}: this pot gets the 15 mm knob
t=json.dumps(D,separators=(',',':'));open(sys.argv[2],'w').write(t);print(len(t)//1024,'kB',len(D['parts']),'parts',len(D['leds']),'LEDs',{k:sum(len(g[1])//24 for g in v) for k,v in D['m'].items()})
