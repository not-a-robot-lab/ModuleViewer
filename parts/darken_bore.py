# Adds a dark lining to the bore of the jack, so it doesn't look like a white cone. Run once after step_to_part.py.
import json,math
f='pj398sm.json';d=json.load(open(f));d['mesh']=[m for m in d['mesh'] if m['color']!=[.045,.045,.05,0]];t=[];N=36;p=lambda i,z:[1.78*math.cos(i*2*math.pi/N),-6.48+1.78*math.sin(i*2*math.pi/N),z]
for i in range(N):
    a,b,c,e=p(i,4),p(i+1,4),p(i+1,13.7),p(i,13.7);t+=[a,b,c,a,c,e,a,[0,-6.48,4],b]
d['mesh'].append({'color':[.045,.045,.05,0],'tri':[round(v,3) for q in t for v in q]});json.dump(d,open(f,'w'),separators=(',',':'))
