# Makes a part for the parts/ folder from a STEP file. Needs: pip install cadquery-ocp numpy
#   python3 step_to_part.py model.step parts/name.json "x,y,z shift" "turn in degrees" ["who made it" "license" "link"]
import sys,json,math,collections,numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFPrs import XCAFPrs_DocumentExplorer,XCAFPrs_DocumentExplorerFlags_OnlyLeafNodes
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorSurf,XCAFDoc_ColorGen,XCAFDoc_ShapeTool
from OCP.Quantity import Quantity_Color
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
d=TDocStd_Document(TCollection_ExtendedString('XmlOcaf'));r=STEPCAFControl_Reader();r.SetColorMode(True);r.ReadFile(sys.argv[1]);r.Transfer(d)
ct=XCAFDoc_DocumentTool.ColorTool_s(d.Main());ex=XCAFPrs_DocumentExplorer(d,XCAFPrs_DocumentExplorerFlags_OnlyLeafNodes);G=collections.defaultdict(list)
srgb=lambda v:12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
def find(lab,shp,node):
    c=Quantity_Color()
    for k in(XCAFDoc_ColorSurf,XCAFDoc_ColorGen):
        if ct.GetColor(shp,k,c):return c.Red(),c.Green(),c.Blue()
    for k in(XCAFDoc_ColorSurf,XCAFDoc_ColorGen):
        if lab is not None and ct.GetColor_s(lab,k,c):return c.Red(),c.Green(),c.Blue()
    if node.Style.IsSetColorSurf():
        c=node.Style.GetColorSurf();return c.Red(),c.Green(),c.Blue()
    return .3,.3,.3
while ex.More():
    n=ex.Current();lab=n.RefLabel;S=XCAFDoc_ShapeTool.GetShape_s(lab);BRepMesh_IncrementalMesh(S,.1,False,.6,True);T=n.Location.Transformation();base=find(lab,S,n);e=TopExp_Explorer(S,TopAbs_FACE)
    while e.More():
        f=getattr(TopoDS,"Face_s",None or getattr(TopoDS,"Face",None))(e.Current());c=find(None,f,n) if any(ct.GetColor(f,k,Quantity_Color()) for k in(XCAFDoc_ColorSurf,XCAFDoc_ColorGen)) else base;L=TopLoc_Location();t=BRep_Tool.Triangulation_s(f,L)
        if t:
            P=[t.Node(i+1).Transformed(L.Transformation()).Transformed(T) for i in range(t.NbNodes())];P=np.array([[p.X(),p.Y(),p.Z()] for p in P])
            for i in range(t.NbTriangles()):
                a=[v-1 for v in t.Triangle(i+1).Get()];a=a[::-1] if f.Orientation()==TopAbs_REVERSED else a;G[tuple(round(srgb(v),3) for v in c)].append(P[a])
        e.Next()
    ex.Next()
o=np.array([float(v) for v in sys.argv[3].split(',')]);a=math.radians(float(sys.argv[4]));R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
m=[]
for c,t in G.items():
    t=np.array(t)@R.T+o;m.append({'color':[*c,1 if min(c)>.6 else 0],'tri':[round(float(v),3) for v in t.reshape(-1)]});print(c,len(t),'from',t.reshape(-1,3).min(0).round(2),'to',t.reshape(-1,3).max(0).round(2))
json.dump({"by":sys.argv[5:],"nut":None,'mesh':m},open(sys.argv[2],'w'),separators=(',',':'))
