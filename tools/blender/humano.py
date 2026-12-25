# Cuerpo y rostro humanos a partir de los datos CC0 de MakeHuman. Todo en metros, y arriba, mirando a +Z.
import numpy as np
from pack import pack
M,B=pack('base.pack');TM,TA=pack('targets.pack')
D=[None]*3
def _dec(lo,hi):
    return (lo.astype('u2')|(hi.astype('u2')<<8))
RX=[_dec(TA[c+'lo'],TA[c+'hi']) for c in'xyz']
def target(n):
    a,c,s=TM['targets'][n]; d=np.stack([np.cumsum(r[a:a+c].astype('i8')).astype('u2').astype('i2') for r in RX],1)*s
    return np.cumsum(TA['idx'][a:a+c].astype(int)),d
BASE=B['positions'].reshape(-1,3).astype('f8')
FV=B['faceVerts'].reshape(-1,4).astype(int);FU=B['faceUVs'].reshape(-1,4).astype(int);UV=B['uvs'].reshape(-1,2).astype('f8')
BN=[b['name'] for b in M['bones']];BP=[BN.index(b['parent']) if b.get('parent') else -1 for b in M['bones']]
W=np.zeros((19158,len(BN)))
for v in range(19158):
    a,b=B['wOff'][v],B['wOff'][v+1];np.add.at(W[v],B['wBone'][a:b],B['wVal'][a:b])
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def eje(k,t):
    k=np.asarray(k,float);k=k/np.linalg.norm(k);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
class Humano:
    def __init__(s,formas,alto):
        V=BASE.copy()
        for n,w in formas.items():
            i,d=target(n);np.add.at(V,i,d*w)
        s.mh=V;s.joint=lambda n,V=V:V[M['joints'][n]].mean(0)
        cuerpo=np.unique(FV);y0,y1=V[cuerpo,1].min(),V[cuerpo,1].max();s.k=alto/(y1-y0);s.V=(V-[0,y0,0])*s.k
        s.H=np.array([(V[M['joints'][b['head']]].mean(0)-[0,y0,0])*s.k for b in M['bones']]);s.T=np.array([(V[M['joints'][b['tail']]].mean(0)-[0,y0,0])*s.k for b in M['bones']])
    def b(s,n): return BN.index(n)
    def posa(s,giros):
        """giros: {hueso: matriz de giro global alrededor de su cabeza}, heredado por los hijos."""
        n=len(BN);R=[None]*n;P=[None]*n;orden=[]
        def f(i):
            if R[i] is not None:return
            p=BP[i]
            if p<0:R[i]=np.eye(3);P[i]=s.H[i].copy()
            else:f(p);R[i]=R[p];P[i]=P[p]+R[p]@(s.H[i]-s.H[p])
            if BN[i] in giros:R[i]=giros[BN[i]]@R[i]
        for i in range(n):f(i)
        R=np.array(R);P=np.array(P);O=np.zeros_like(s.V);
        for i in range(n):
            w=W[:,i]
            q=w>0
            if q.any():O[q]+=w[q,None]*((s.V[q]-s.H[i])@R[i].T+P[i])
        T=np.array([P[i]+R[i]@(s.T[i]-s.H[i]) for i in range(n)]);s.V=O;s.H=P;s.T=T
    def bruto(s,f,alto,marca=0):
        """Cuerpo de monstruo: cada hueso se estira y engorda. f: {prefijo: (largo, ancho)} o (x,y,z) en el tronco."""
        n=len(BN);S=[None]*n;P=[None]*n
        def g(i):
            if S[i] is not None:return
            p=BP[i];k=next((v for q,v in f.items() if BN[i].startswith(q)),None)
            if p<0:P[i]=s.H[i].copy()
            else:g(p);P[i]=P[p]+S[p]@(s.H[i]-s.H[p])
            if k is None:S[i]=np.eye(3) if p<0 else S[p]
            elif len(k)==3:S[i]=np.diag(k).astype(float)
            else:a=s.T[i]-s.H[i];a=a/np.linalg.norm(a);S[i]=np.eye(3)*k[1]+np.outer(a,a)*(k[0]-k[1])
        for i in range(n):g(i)
        O=np.zeros_like(s.V)
        for i in range(n):
            w=W[:,i];q=w>0
            if q.any():O[q]+=w[q,None]*((s.V[q]-s.H[i])@S[i].T+P[i])
        # definición muscular: exagera el relieve de brazos y tronco respecto a su versión alisada
        if marca:
            F=FV[(FV<13380).all(1)];e=np.concatenate([F[:,[k,(k+1)%4]] for k in range(4)]);e=np.concatenate([e,e[:,::-1]]);X=O[:13380].copy();c=np.maximum(np.bincount(e[:,0],minlength=13380),1)[:,None]
            for _ in range(14):
                Y=np.zeros_like(X);np.add.at(Y,e[:,0],X[e[:,1]]);X=X*.4+.6*Y/c
            m=sum(W[:13380,i] for i in range(n) if BN[i].startswith(('upperarm','lowerarm')))+.7*sum(W[:13380,i] for i in range(n) if BN[i].startswith(('spine','breast','clavicle','shoulder')));O[:13380]+=(O[:13380]-X)*marca*m[:,None]
        T=np.array([P[i]+S[i]@(s.T[i]-s.H[i]) for i in range(n)]);P=np.array(P);c=O[np.unique(FV)][:,1];k=alto/(c.max()-c.min());d=np.array([0,c.min(),0]);s.V=(O-d)*k;s.H=(P-d)*k;s.T=(T-d)*k;s.k*=k
    def proxy(s,f):
        m,a=pack('proxies/'+f+'.pack');nv=m['vertexCount'];r=a['refs'].reshape(nv,3).astype(int);w=a['weights'].reshape(nv,3);o=a['offsets'].reshape(nv,3).astype('f8')
        sc=np.ones(3)
        if m.get('scale'):sc=np.array([abs(s.mh[a0][k]-s.mh[b0][k])/d for k,(a0,b0,d) in enumerate(m['scale'])])
        # el desplazamiento sigue el giro del hueso dominante (cabeza, manos) para que no se descoloque
        V=(s.V[r]*w[...,None]).sum(1)+o*sc*s.k
        SW=(W[r]*w[...,None]).sum(1);SW=np.maximum(SW,0);SW/=SW.sum(1,keepdims=True)
        n=int(a['faceSizes'][0]);assert (a['faceSizes']==n).all()
        return dict(V=V,F=a['faceVerts'].reshape(-1,n).astype(int),FU=a['faceUVs'].reshape(-1,n).astype(int),UV=a['uvs'].reshape(-1,2).astype('f8'),W=SW,m=m)
JUEGO=['Pelvis_Chassis','Torso_Main','Neck_Assembly','Head_Helm_Assembly','Articulated_Lower_Jaw','Arm_Or_Foreleg_L','Elbow_Joint_L','Arm_Or_Foreleg_R','Elbow_Joint_R','Leg_L','Knee_Hock_L','Leg_R','Knee_Hock_R']
def _mapa():
    r=np.zeros(len(BN),int)
    for i,n in enumerate(BN):
        def anc(i,p):
            while i>=0:
                if BN[i].startswith(p):return True
                i=BP[i]
            return False
        s='L' if n.endswith('.L') else 'R'
        if anc(i,'lowerarm'):j='Elbow_Joint_'+s
        elif anc(i,'upperarm'):j='Arm_Or_Foreleg_'+s
        elif anc(i,'lowerleg'):j='Knee_Hock_'+s
        elif anc(i,'upperleg'):j='Leg_'+s
        elif anc(i,'jaw'):j='Articulated_Lower_Jaw'
        elif anc(i,'head'):j='Head_Helm_Assembly'
        elif anc(i,'neck'):j='Neck_Assembly'
        elif anc(i,'spine04'):j='Torso_Main'
        else:j='Pelvis_Chassis'
        r[i]=JUEGO.index(j)
    return r
MAPA=_mapa()
def pesos(W): 
    o=np.zeros((len(W),13));
    for i in range(W.shape[1]):o[:,MAPA[i]]+=W[:,i]
    return o
if __name__=='__main__':
    print([(b,BN[p] if p>=0 else '') for b,p in zip(BN,BP) if not b.startswith(('finger','toe','oculi','levator','orbic'))])
