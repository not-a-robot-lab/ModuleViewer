# Draws the RK097 double pot that lies on the board, with its shaft out over the edge, and writes rk097dual.json.
# Sizes from KiCad's footprint for it and the Alps RK097 datasheet; same look, shaft (15 mm) and thread (5 mm) as rk097n.py. Pin 1 is the origin.
import json,math
L,LB=15,5;F,BK,SY,SZ=-5,4.55,-2.5,6.5                                        # front and back of the body, middle of the shaft
steel,base,dark,brass,shaft,pin=(.74,.74,.75,1),(.04,.56,.55,0),(.12,.12,.12,0),(.8,.8,.81,1),(.84,.84,.85,1),(.8,.8,.78,1);G={}
def quad(c,a,b,d,e):G.setdefault(c,[]).extend(v for q in(a,b,d,a,d,e) for v in q)
def box(c,x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    for q in([0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]):quad(c,*(v[i] for i in q))
def turn(c,prof,n=36,tooth=0):
    "a shape turned around the shaft, from (radius, distance in front of the body) points; tooth makes knurling"
    r=lambda q,i:q-(tooth if q>2 and i%2 else 0);P=lambda q,h,i:(F-h,SY+r(q,i%n)*math.cos(2*math.pi*i/n),SZ+r(q,i%n)*math.sin(2*math.pi*i/n))
    for (a,z0),(b,z1) in zip(prof,prof[1:]):
        for i in range(n):quad(c,P(a,z0,i),P(a,z0,i+1),P(b,z1,i+1),P(b,z1,i))
y0,y1,z0,z1=SY-4.75,SY+4.75,.5,SZ+4.85
box(steel,F,F+.35,y0+.35,y1-.35,z0+.8,z1-.35);box(steel,F+.35,F+1.6,y0,y1,z0+.5,z1)                  # front plate
for a,b in((F+1.6,-.35),(.85,BK-.5)):box(base,a,b,y0+.15,y1-.15,z0,z1-.15)                            # the two pots
box(steel,-.35,.85,y0,y1,z0+.5,z1);box(steel,BK-.5,BK,y0+.5,y1-.5,z0+.5,z1-.5)
for s in(-1,1):box(steel,F+.4,BK-.3,*sorted((SY+s*4.75,SY+s*4.95)),5.6,7.6)                           # the straps that hold it together
for x in(0,2.5):
    for y in(0,-2.5,-5):box(pin,x-.15,x+.15,y-.75,y+.75,0,z0+.6);box(pin,x-.15,x+.15,y-.4,y+.4,-3,0)
turn(steel,[(4.3,0),(4.3,.2),(3.4,.2)])
p=[(3.5,0)];z=0
while z<LB-.9:p+=[(3.5,z+.1),(3.5,z+.3),(3.2,z+.55),(3.5,z+.75)];z+=.75                               # M7 x 0.75
turn(brass,p+[(3.5,LB-.3),(3.2,LB),(3.05,LB)])
K=LB+.9;turn(shaft,[(2.7,LB-1),(2.7,K)]);turn(shaft,[(0,K),(3,K),(3,L-.5),(2.6,L),(0,L)],36,.35);box(dark,F-L-.015,F-L+.6,SY-2.8,SY+2.8,SZ-.35,SZ+.35)
json.dump({'by':['Pot: RK097 double, drawn from the datasheet sizes','MIT','https://github.com/not-a-robot-lab/ModuleViewer'],'nut':{'at':[F,SY,SZ],'r':3.5,'hex':True},'knob':[F-5.2,SY,SZ],
 'mesh':[{'color':list(c),'tri':[round(v,3) for v in t]} for c,t in G.items()]},open('rk097dual.json','w'),separators=(',',':'));print({c:len(t)//9 for c,t in G.items()})
