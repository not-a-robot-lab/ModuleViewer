# Puts the viewer and one model together in a single web page, for sharing a module without the viewer.
#   python3 make_page.py 3d.json module_3d.html
import sys,os
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');v=open(H+'/index.html').read();w='<script src="wood.js"></script>';assert w in v;v=v.replace(w,'<script>'+open(H+'/wood.js').read()+'</script>');m=open(sys.argv[1]).read().replace('</','<\\/');k='<script id="model" type="application/json">';i=v.index(k)+len(k)
open(sys.argv[2],'w').write(v[:i]+m+v[i:]);print((len(v)+len(m))//1024,'kB')
