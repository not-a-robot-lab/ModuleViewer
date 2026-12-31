# Draws the PJ-316M jack (threaded, lies on its board and points out over the edge) from its main sizes and writes pj316m.json.
import json,math
Z=4.8;metal,black,dark=(.78,.78,.8,1),(.25,.25,.25,0),(.045,.045,.05,0);G={}
def quad(c,a,b,d,e):G.setdefault(c,[]).extend(v for q in(a,b,d,a,d,e) for v in q)
def box(c,x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    for q in([0,2,3,1],[4,5,7,6],[0,1,5,4],[2,6,7,3],[0,4,6,2],[1,3,7,5]):quad(c,*(v[i] for i in q))
def turn(c,prof,n=36):
    "a shape turned around the barrel, from (x, radius) points"
    P=lambda x,r,i:(x,r*math.cos(2*math.pi*i/n),Z+r*math.sin(2*math.pi*i/n))
    for (a,r0),(b,r1) in zip(prof,prof[1:]):
        for i in range(n):quad(c,P(a,r0,i),P(a,r0,i+1),P(b,r1,i+1),P(b,r1,i))
box(black,.2,12.7,-3.5,3.5,0,8.2);box(metal,0,.2,-3.5,3.5,.8,8.2)
p=[(0,3)];x=0
while x>-3.5:p+=[(x-.1,3),(x-.25,2.75),(x-.4,3)];x-=.5
turn(metal,p+[(-3.8,3),(-4,2.8),(-4,1.8),(-3.4,1.8)]);turn(dark,[(-3.9,1.79),(-.4,1.79),(-.4,0)])                # the bottom stays clear of the plate, or the two flicker
box(metal,0,.3,-1,1,0,.8);box(metal,0,1.65,-1,1,-.15,0)
for x in(1.5,7,11.5):box(metal,x-.15,x+.15,-1,1,-3.6,.1)
json.dump({'by':['Jack: PJ-316M, drawn from its main sizes','MIT','https://github.com/not-a-robot-lab/ModuleViewer'],'nut':{'at':[0,0,Z],'r':3},'mesh':[{'color':list(c),'tri':[round(v,3) for v in t]} for c,t in G.items()]},open('pj316m.json','w'),separators=(',',':'));print({c:len(t)//9 for c,t in G.items()})
