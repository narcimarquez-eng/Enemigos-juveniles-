# Cabezas de animal modeladas con volúmenes que se funden (campo de distancias -> malla).
# Unidad: media altura de la cabeza humana; origen a la altura de los ojos, en el centro del cráneo. x lado, y arriba, z delante.
# Vista previa sin Blender: python cabezas.py out.png anhur horakh ...
import numpy as np
from skimage.measure import marching_cubes
A=lambda *a:np.array(a,float)
def E(c,r,k=.18,m=0,resta=0):return('E',A(*c),np.broadcast_to(np.array(r,float),3),k,m,resta)
def C(a,b,r0,r1,k=.18,q=(1,1,1),m=0,resta=0):return('C',(A(*a),A(*b),r0,r1,A(*q)),None,k,m,resta)
def _d(p,P):
    if p[0]=='E':
        q=(P-p[1])/p[2];k0=np.linalg.norm(q,axis=-1);k1=np.linalg.norm(q/p[2],axis=-1);return k0*(k0-1)/np.maximum(k1,1e-6)
    a,b,r0,r1,q=p[1];X=(P-a)/q;ab=(b-a)/q;t=np.clip((X@ab)/(ab@ab),0,1);return (np.linalg.norm(X-t[...,None]*ab,axis=-1)-(r0+(r1-r0)*t))*q.min()
def campo(L,P):
    D=np.full(P.shape[:-1],9.)
    for p in L:
        for sg in((1,-1) if p[4] else (1,)):
            d=_d(p,P*[sg,1,1]);k=p[3]
            if p[5]:d=-d;h=np.maximum(k-np.abs(D-d),0)/k;D=np.maximum(D,d)+h*h*k/4
            else:h=np.maximum(k-np.abs(D-d),0)/k;D=np.minimum(D,d)-h*h*k/4
    return D
def malla(L,paso=.035,lim=None,rel=None):
    """rel(P): relieve fino que se suma al campo."""
    a=[];b=[]
    for p in L:
        if p[5]:continue
        if p[0]=='E':a.append(p[1]-p[2]);b.append(p[1]+p[2])
        else:u,v,r0,r1,q=p[1];r=max(r0,r1)*q;a.append(np.minimum(u,v)-r);b.append(np.maximum(u,v)+r)
        if p[4]:x=max(abs(a[-1][0]),abs(b[-1][0]));a[-1]=np.array([-x,*a[-1][1:]]);b[-1]=np.array([x,*b[-1][1:]])
    a=np.min(a,0)-.12;b=np.max(b,0)+.12;G=[np.arange(a[i],b[i]+paso,paso) for i in range(3)];P=np.stack(np.meshgrid(*G,indexing='ij'),-1);D=np.concatenate([campo(L,s) for s in np.array_split(P,8)])
    if rel is not None:D=D+rel(P)*(np.abs(D)<.2)
    V,F,_,_=marching_cubes(D,0,spacing=(paso,)*3);V=V+a;n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);c=V[F].mean(1);sale=campo(L,c+n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]*.02).mean()>campo(L,c).mean();return V,(F if sale else F[:,::-1])
def curva(P,r,n=9,k=.1,q=(1,1,1)):
    P=np.array(P,float);t=np.linspace(0,1,len(P));T=np.linspace(0,1,n);Q=np.stack([np.interp(T,t,P[:,i]) for i in range(3)],1)
    for _ in range(2):Q[1:-1]=.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    R=np.interp(T,np.linspace(0,1,len(r)),r);return[C(Q[i],Q[i+1],R[i],R[i+1],k,q) for i in range(n-1)]
CUELLO=lambda r=.62,z=-.30:[C((0,-.1,z),(0,-1.12,z+.08),r,r*1.0,.3)]
# --------------------------------------------------- cada cabeza: (cráneo, mandíbula, ojos)
def anhur():
    q=[E((0,.32,-.05),(.70,.66,.84)),C((0,.0,.45),(0,-.27,1.95),.44,.19,.3,(.86,1,1)),C((.10,.05,.5),(.10,-.16,1.85),.24,.13,.2,m=1),C((.20,.40,.62),(.56,.36,.22),.13,.15,.22,m=1),E((.45,-.10,.25),(.33,.42,.5),.3,1),E((0,-.12,2.08),(.17,.13,.15),.1),
       C((.40,.70,-.12),(.62,2.35,-.2),.36,.03,.2,(1,1,.55),1),C((.44,.95,.10),(.62,2.15,-.02),.24,.03,.08,(1,1,.75),1,1),E((.44,.17,.68),(.17,.10,.16),.10,1,1),E((.10,-.12,2.22),(.055,.045,.08),.05,1,1)]+CUELLO()
    return q,[C((0,-.42,.1),(0,-.47,1.72),.34,.13,.15,(.80,.75,1)),E((0,-.40,.2),(.42,.28,.45),.3)],[((.43,.165,.60),.125)]
def horakh():
    q=[E((0,.32,-.02),(.74,.72,.84)),E((0,.05,.35),(.55,.50,.60),.3),C((.20,.42,.74),(.62,.36,.15),.10,.14,.16,m=1),E((.50,-.22,.25),(.30,.35,.42),.3,1),E((.50,.13,.52),(.20,.16,.16),.1,1,1)]+CUELLO(.66)
    return q,[C((0,-.42,.3),(0,-.36,.85),.30,.14,.2,(1,.7,1))],[((.47,.14,.44),.165)]
def pico_halcon():return curva([(0,.10,.70),(0,.10,1.05),(0,-.05,1.38),(0,-.38,1.50),(0,-.66,1.42)],[.36,.33,.25,.13,.02],12,.1,(.82,1,1)),[C((0,-.36,.62),(0,-.36,1.15),.24,.09,.1,(1,.55,1))]
def karasu():
    q=[E((0,.32,-.05),(.70,.70,.84)),E((0,.05,.4),(.50,.48,.55),.3),C((.20,.38,.72),(.60,.34,.18),.09,.13,.16,m=1),E((.45,-.15,.25),(.32,.38,.42),.3,1),E((.47,.14,.54),(.17,.13,.15),.09,1,1)]+CUELLO(.66)
    return q,[C((0,-.38,.3),(0,-.34,.80),.30,.18,.2,(1,.7,1))],[((.44,.15,.48),.13)]
def pico_cuervo():return curva([(0,.05,.68),(0,.10,1.15),(0,.02,1.70),(0,-.20,2.20)],[.34,.27,.17,.02],11,.1,(.75,1,1)),curva([(0,-.30,.62),(0,-.26,1.2),(0,-.24,1.95)],[.22,.13,.02],7,.1,(.9,.6,1))
def airavan():
    q=[E((0,.30,-.15),(.98,.92,.95),.3),E((.38,.88,-.05),(.52,.45,.60),.35,1),E((0,-.05,.55),(.62,.72,.55),.4),E((.62,-.25,.25),(.36,.50,.45),.35,1),C((.34,.46,.80),(.80,.36,.35),.13,.13,.25,m=1),C((.36,-.45,.62),(.44,-.72,1.0),.24,.22,.18,m=1),E((.68,.18,.66),(.17,.10,.15),.10,1,1)]+CUELLO(.85)
    t=curva([(0,.05,.95),(0,-.55,1.40),(0,-1.4,1.62),(0,-2.3,1.85),(0,-2.95,2.35),(0,-2.95,2.95),(0,-2.60,3.15)],[.50,.42,.34,.27,.22,.19,.16],22,.12);return q+t,[C((0,-.75,.2),(0,-1.0,.95),.42,.16,.2,(1,.8,1))],[((.66,.17,.58),.105)]
def varn():
    q=[C((0,.10,-.55),(0,.24,1.85),.92,.14,.3,(1.10,.92,1)),E((0,.20,.6),(.86,.52,.95),.3),C((.64,-.36,-.15),(.34,-.20,1.05),.22,.13,.3,m=1),C((.34,-.20,1.05),(0,-.14,1.28),.13,.13,.3,m=1),E((0,-.62,.55),(.56,.42,.72),.12,0,1),E((.92,.22,.55),(.12,.10,.12),.08,1,1)]
    q+=[E((1.0,-.05,-.30-.17*i),(.35,.42,.030),.05,1,1) for i in range(4)]+CUELLO(.80,-.25)
    return q,[C((.62,-.72,-.20),(.36,-.94,.78),.20,.11,.25,m=1),C((.36,-.94,.78),(0,-.94,1.02),.11,.11,.25,m=1),E((0,-1.0,.25),(.55,.16,.62),.25),E((0,-1.0,-.35),(.70,.40,.45),.35)],[((.86,.22,.53),.115)]
def hrogar():
    q=[E((0,.25,-.05),(.80,.76,.90)),C((0,-.02,.4),(0,-.30,1.62),.56,.33,.3),E((0,-.30,1.80),(.38,.34,.13),.10),E((.52,-.28,.25),(.42,.48,.52),.3,1),C((.22,.42,.68),(.62,.34,.28),.14,.15,.22,m=1),E((.36,-.42,1.18),(.20,.17,.32),.18,1),
       C((.55,.70,-.12),(1.02,1.42,.02),.30,.04,.18,(1,1,.55),1),C((.64,.84,.06),(1.0,1.30,.14),.19,.03,.06,(1,1,.7),1,1),E((.14,-.26,1.95),(.075,.11,.10),.05,1,1),E((.45,.17,.70),(.15,.09,.14),.09,1,1)]+CUELLO(.78)
    return q,[C((0,-.66,.1),(0,-.70,1.45),.40,.20,.2,(1,.75,1)),E((.34,-.58,1.10),(.16,.16,.20),.15,1)],[((.43,.165,.63),.10)]
def zahrakan():
    q=[E((0,.12,.0),(.70,.46,.85),.25),C((0,.06,.5),(0,-.02,1.50),.46,.27,.3,(1.12,.72,1)),C((.26,.34,.85),(.62,.28,.10),.11,.13,.16,m=1),E((.52,-.10,.10),(.30,.28,.50),.25,1),E((.50,.13,.68),(.17,.12,.16),.09,1,1),E((.12,.10,1.76),(.05,.05,.08),.04,1,1)]+CUELLO(.55,-.4)
    return q,[C((0,-.50,.0),(0,-.62,1.35),.36,.20,.2,(1.15,.5,1)),E((0,-.42,-.1),(.52,.25,.45),.3)],[((.47,.14,.60),.13)]
def xul_thaar():
    q=[E((0,.10,.0),(.70,.72,.78),.3),E((0,.85,-.30),(.82,.85,.92),.4),E((0,1.45,-.75),(.62,.70,.75),.4),C((.12,.24,.80),(.64,.42,.35),.14,.15,.2,m=1),E((.45,-.28,.42),(.30,.32,.36),.25,1),E((0,-.35,.6),(.42,.32,.35),.25),E((.40,.10,.68),(.20,.12,.16),.10,1,1)]+[C((.30*np.sin(a),.75+.55*np.cos(a),.25),(.20*np.sin(a),1.5+.3*np.cos(a),-.45),.05,.03,.12,m=1) for a in(.8,2.2)]+CUELLO(.55)
    return q,[E((0,-.62,.35),(.38,.22,.40),.2)],[((.38,.10,.62),.135)]
def harrow():
    q=[E((0,.18,.0),(.84,1.0,.86),.3),E((.35,-.35,.25),(.45,.40,.45),.35,1),C((0,-.75,-.1),(0,-1.15,-.12),.42,.40,.25),C((0,-1.2,-.12),(0,-1.6,-.15),.40,.75,.12),E((.34,.12,.84),(.19,.17,.16),.07,1,1)]
    return q,None,[((.34,.12,.72),.10)]
def arrugas(P):
    x,y,z=P[...,0],P[...,1],P[...,2];a=np.arctan2(x,z);return .030*np.sin(a*9+2*np.sin(y*3))*np.clip((-y-.1)/.9,.15,1)+.018*np.sin(y*9+3*np.sin(a*2))
def trompa(P):y,z=P[...,1],P[...,2];return .014*np.sin((y*1.-z*.5)*26)*np.clip((z-1.05)*3,0,1)+.012*np.sin(y*11+np.sin(P[...,0]*5)*2)*(z<1.05)
RELIEVE={'harrow':arrugas,'airavan':trompa}
def capuchon():
    """Capuchón de cobra."""
    return [E((0,-.75,-.55),(1.75,1.65,.24),.3),E((0,.25,-.40),(1.05,.80,.30),.5),C((0,.1,-.45),(0,-1.9,-.42),.50,.56,.4,(1,1,.8)),E((.85,-.75,-.05),(.80,1.25,.36),.25,1,1)]
if __name__=='__main__':
    import sys;from PIL import Image,ImageDraw
    ids=sys.argv[2:];W=Image.new('RGB',(1500,500*len(ids)))
    for n,id in enumerate(ids):
        c,j,o=globals()[id]();M=[malla(c,.05,rel=RELIEVE.get(id))+((200,),)]
        if j:M.append(malla(j,.05)+((150,),))
        if id=='horakh':M+=[malla(x,.04)+((230,),) for x in pico_halcon()]
        if id=='karasu':M+=[malla(x,.04)+((230,),) for x in pico_cuervo()]
        if id=='zahrakan':M.append(malla(capuchon(),.06)+((170,),))
        T=[];B=[]
        for V,F,col in M:T.append(V[F]);B.append(np.full(len(F),col[0]))
        for (p,r) in o:
            for k in(1,-1):V,F=malla([E((p[0]*k,p[1],p[2]),r)],.05);T.append(V[F]);B.append(np.full(len(F),60))
        T=np.concatenate(T);B=np.concatenate(B);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;kz=105
        for jx,a in enumerate((0,.7,1.4)):
            R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);Q=T@R.T;M_=N@R.T;im=Image.new('RGB',(500,500),(70,80,90));d=ImageDraw.Draw(im)
            for i in np.argsort(Q[:,:,2].mean(1)):
                if M_[i,2]>0:g=int(B[i]*(.25+.75*max(0,M_[i]@[.35,.5,.79])));d.polygon([(250+(x-(.5 if jx else 0))*kz,240-y*kz) for x,y,_ in Q[i]],fill=(g,g,g))
            W.paste(im,(500*jx,500*n))
        print(id,len(T))
    W.save(sys.argv[1])
