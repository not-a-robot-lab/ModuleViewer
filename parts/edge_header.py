# Draws straight 2-row pin headers that sit on the edge of a 1.6 mm board: the board goes in between the rows and the short ends are soldered
# on both sides. Writes edge2x03.json and edge2x05.json. The origin is the middle of the board's edge, on the front; the long pins point to the right.
import json
black,pin,tin=(.07,.07,.075,0),(.83,.7,.36,1),(.74,.75,.77,1)
for n in(3,5):
    G={}
    def quad(c,a,b,d,e):G.setdefault(c,[]).extend(v for q in(a,b,d,a,d,e) for v in q)
    def block(c,A,B):                                                        # two quads (4 corners each) and the sides between them
        quad(c,*A);quad(c,*B[::-1])
        for i in range(4):j=(i+1)%4;quad(c,A[j],A[i],B[i],B[j])
    def box(c,x0,x1,y0,y1,z0,z1):block(c,[(x0,y0,z0),(x0,y1,z0),(x0,y1,z1),(x0,y0,z1)],[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)])
    for i in range(n):
        y=(i-(n-1)/2)*2.54;k=.45;h=1.27;o=lambda x:[(x,y-h+k,-.8-2.54),(x,y+h-k,-.8-2.54),(x,y+h,-.8-2.54+k),(x,y+h,-.8+2.54-k),(x,y+h-k,-.8+2.54),(x,y-h+k,-.8+2.54),(x,y-h,-.8+2.54-k),(x,y-h,-.8-2.54+k)]
        A,B=o(0),o(2.54)                                                     # a block of plastic with bevelled corners for every two pins
        for q in(A,B):quad(black,q[0],q[1],q[4],q[5]);quad(black,q[1],q[2],q[3],q[4]);quad(black,q[5],q[6],q[7],q[0])
        for a in range(8):b=(a+1)%8;quad(black,A[a],A[b],B[b],B[a])
        for s in(-1,1):
            z=-.8+s*1.27;box(pin,-3,8.3,y-.32,y+.32,z-.32,z+.32);t=lambda x,d:[(x,y-d-.25,-.8+s*.81),(x,y+d+.25,-.8+s*.81),(x,y+d,z+s*.1),(x,y-d,z+s*.1)]
            block(tin,t(-3.3,.3),t(-.5,.3))                                  # solder
    json.dump({'by':None,'nut':None,'slide':[1,0,0],'mesh':[{'color':list(c),'tri':[round(v,3) for v in t]} for c,t in G.items()]},open(f'edge2x{n:02}.json','w'),separators=(',',':'))
