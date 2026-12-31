# Draws the RK097N pot and writes rk097n.json: sizes from the Alps RK097 datasheet, looks like the common turquoise one.
#   python3 rk097n.py          (15 mm shaft, 5 mm thread; for another one change L and LB: 20 and 7, or 25 and 10)
import json,math
L,LB=15,5                                                                    # shaft and thread, both measured from the top of the body
UP=2.95                                                                      # it stands on its wide feet, with the body against a panel 10 mm from the board (Thonkiconn)
H=UP+7.05;SX,SY=7.5,-2.5                                                     # top of the body; the shaft, seen from pin 1 of the footprint
steel,base,dark,brass,shaft,pin=(.74,.74,.75,1),(.04,.56,.55,0),(.12,.12,.12,0),(.8,.8,.81,1),(.84,.84,.85,1),(.8,.8,.78,1);G={}
def tri(c,*p):G.setdefault(c,[]).extend(v for q in p for v in q)
def quad(c,a,b,d,e):tri(c,a,b,d);tri(c,a,d,e)
def box(c,x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    for q in([0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]):quad(c,*(v[i] for i in q))
def turn(c,prof,n=36,tooth=0):
    "a turned shape from (radius, height) points; tooth makes knurling"
    r=lambda q,i:q-(tooth if q>2 and i%2 else 0);P=lambda q,z,i:(SX+r(q,i%n)*math.cos(2*math.pi*i/n),SY+r(q,i%n)*math.sin(2*math.pi*i/n),z)
    for (a,z0),(b,z1) in zip(prof,prof[1:]):
        for i in range(n):quad(c,P(a,z0,i),P(a,z0,i+1),P(b,z1,i+1),P(b,z1,i))
x0,x1,y0,y1=SX-6.5,SX+4.85,SY-4.75,SY+4.75
box(base,x0+.15,x1-.15,y0+.15,y1-.15,UP,H-2.6);box(steel,x0,x1,y0,y1,H-2.6,H-.9);box(steel,x0+.35,x1-.35,y0+.35,y1-.35,H-.9,H)
turn(steel,[(4.3,H),(4.3,H+.2),(3.4,H+.2)])
for s in(-1,1):box(steel,5.9,8.1,min(SY+s*4.6,SY+s*4.95),max(SY+s*4.6,SY+s*4.95),0,H-2);box(steel,6.4,7.6,SY+s*4.6-.2,SY+s*4.6+.2,-3,0)
for y in(0,-2.5,-5):box(pin,x0-.35,x0+.15,y-.75,y+.75,UP+.6,UP+3);box(pin,-.2,x0,y-.75,y+.75,UP+.6,UP+1);box(pin,-.2,.2,y-.75,y+.75,0,UP+1);box(pin,-.2,.2,y-.4,y+.4,-3,0)
p=[(3.05,H)];z=H
while z<H+LB-.9:p+=[(3.5,z+.1),(3.5,z+.3),(3.2,z+.55),(3.5,z+.75)];z+=.75       # M7 x 0.75
p=[(3.5,H)]+p[1:]+[(3.5,H+LB-.3),(3.2,H+LB),(3.05,H+LB)];turn(brass,p)
K=H+LB+.9;turn(shaft,[(2.7,H+LB-1),(2.7,K)]);turn(shaft,[(0,K),(3,K),(3,H+L-.5),(2.6,H+L),(0,H+L)],36,.35);box(dark,SX-2.8,SX+2.8,SY-.35,SY+.35,H+L-.6,H+L+.015)
json.dump({'by':['Pot: RK097N, drawn from the datasheet sizes','MIT','https://github.com/not-a-robot-lab/ModuleViewer'],'nut':{'at':[SX,SY,H],'r':3.5,'hex':True},'mesh':[{'color':list(c),'tri':[round(v,3) for v in t]} for c,t in G.items()]},open('rk097n.json','w'),separators=(',',':'))
print({c:len(t)//9 for c,t in G.items()},'top',max(max(t[2::3]) for t in G.values()))
