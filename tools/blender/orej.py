# vista rápida de cabezas esculpidas, sin ropa: python orej.py out.png id...
import sys;out=sys.argv[1];ids=sys.argv[2:];sys.argv=sys.argv[:1]
import monstruos as m, cuerpos as c, numpy as np
from PIL import Image,ImageDraw
class Alto(Exception):pass
def S(id):raise Alto
m.Sastre=S;W=Image.new('RGB',(1500,500*len(ids)))
for n,id in enumerate(ids):
    try:getattr(m,'f_'+id)()
    except Alto:pass
    h=c.humano(id);h=h[0] if isinstance(h,tuple) else h;V=h.V;o=(h.H[h.b('eye.L')]+h.H[h.b('eye.R')])/2;F=c.FV[(c.FV<13380).all(1)];F=F[V[F].mean(1)[:,1]>o[1]-.22]
    for j,a in enumerate((0,.7,1.4)):
        R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);Q=(V-o)@R.T;P=Q[F];N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;im=Image.new('RGB',(500,500),(70,80,90));d=ImageDraw.Draw(im);k=1100/1.
        for i in np.argsort(P[:,:,2].mean(1)):
            if N[i,2]>0:g=int(40+200*max(0,N[i]@[.35,.5,.79]));d.polygon([(250+x*k,250-y*k) for x,y,_ in P[i]],fill=(g,g,g))
        W.paste(im,(500*j,500*n))
W.save(out)
