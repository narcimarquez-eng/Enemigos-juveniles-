"""La cobradora de la marea (demonio_nutria): cuerpo más esbelto, alforjas y collar de monedas, y animaciones de nutria por IK.
Lee medio.json, movil.json y juego.json (leer.mjs) y escribe nuevo.json, que monta montar.mjs. Los huesos H0..H33 son los de siempre, ahora encadenados."""
import json,os,numpy as np
from scipy.interpolate import PchipInterpolator as Pc
from scipy.spatial.transform import Rotation as Ro
from scipy.spatial import cKDTree
D=np.pi/180;un=lambda v:np.asarray(v,float)/np.linalg.norm(v);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def R(p=0,y=0,r=0):return Ro.from_euler('YXZ',[y,p,r],degrees=True).as_matrix()      # p>0 baja el morro, y>0 gira a su izquierda
def mix(a,b,k):return a@Ro.from_rotvec(Ro.from_matrix(a.T@b).as_rotvec()*k).as_matrix()
def bis(d,h):d=un(d);h=un(h-d*(np.asarray(h)@d));return np.stack([d,h,np.cross(d,h)],1)
MOD={k:json.load(open(k+'.json')) for k in('medio','movil','juego') if os.path.exists(k+'.json')}
o=MOD['medio'];nm=['H%d'%i for i in range(34)]+['Moneda'];NB=len(nm);Q=np.zeros((NB,3))
for n in o['nodes']:
  if n['n'] in nm:Q[nm.index(n['n'])]=n['t']
Q[34]=[0,.60,1.15]
par=[-1,0,1,2,3,4,4,4,4,4,0]+list(range(10,17))+[2,18,19,20,2,22,23,24,0,26,27,28,0,30,31,32,2];REL=np.array([Q[i]-(Q[par[i]] if par[i]>=0 else 0) for i in range(NB)])
# --- talle: menos barril y más nutria. Las patas no se tocan
TRON=[0,1,2,3,10,11,12,13]
def talla(P,N,J,W):
  sh=np.where(np.isin(J,TRON),W,0).sum(1);z=P[:,2];kx=np.interp(z,[-2.6,-1.9,-1.2,-.75,-.1,.45,.95,1.2],[1,.90,.80,.90,.74,.86,.74,1]);kb=np.interp(z,[-2.6,-1.9,-1.2,-.75,-.1,.45,.95,1.2],[1,.90,.80,.84,.66,.80,.74,1])
  kx=1+(kx-1)*sh;yc=.80;b=P[:,1]<yc;ky=np.where(b,1+(kb-1)*sh,1+(.93-1)*sh*np.interp(z,[-2,-1.2,1,1.2],[0,1,1,0]));A=P.copy();A[:,0]*=kx;A[:,1]=yc+(P[:,1]-yc)*ky;n=N.copy();n[:,0]/=kx;n[:,1]/=ky;return A,n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
piel={}
for k,m in MOD.items():
  P,N,J,W=(np.concatenate([np.array(p[c]).reshape(-1,d) for p in m['prims']]) for c,d in(('POSITION',3),('NORMAL',3),('JOINTS_0',4),('WEIGHTS_0',4)));J=J.astype(int);W=W/W.sum(1,keepdims=True);A,n=talla(P,N,J,W);piel[k]=(A,n,J,W)
P,N_,J,W=piel['medio'];dom=J[np.arange(len(J)),W.argmax(1)]
# --- arreos: una cincha con dos alforjas y un collar de monedas
CUERO,OSCURO,ORO=(.30,.135,.058),(.145,.066,.032),(.92,.56,.11);aP,aN,aC,aJ,aW,aI=[],[],[],[],[],[];k0=0;tor=np.isin(dom,[0,1,2,3]);arbol=cKDTree(P[tor]);tw,tj=W[tor],J[tor]
def mete(V,F,c,pes=None):
  global k0
  V=np.array(V,float);F=np.array(F);v=V[F].reshape(-1,3);n=np.repeat(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),3,0);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
  # caras suaves salvo en las aristas vivas
  cl=np.round(v,4);_,g=np.unique(cl,axis=0,return_inverse=True);g=g.ravel();s=n.copy()
  for q in range(g.max()+1):
    i=np.where(g==q)[0];c_=n[i]@n[i].T;s[i]=np.stack([n[i][c_[a]>.55].sum(0) for a in range(len(i))])
  n=s/np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-9)
  if pes is None:i=arbol.query(v)[1];j_,w_=tj[i],tw[i]
  else:j_=np.tile(pes[0],(len(v),1));w_=np.tile(pes[1],(len(v),1))
  aP.append(v);aN.append(n);aC.append(np.tile(np.append(c,1),(len(v),1)));aJ.append(j_);aW.append(w_);aI.append(np.arange(len(v))+k0);k0+=len(v)
def cinto(z,an,gr,c,n=28,incl=0,hol=.012,tope=.46):
  """cincha pegada al cuerpo a la altura z; devuelve su radio en cada ángulo"""
  th=np.arange(n)/n*2*np.pi;q=P[tor];cy=.74;an_=np.arctan2(q[:,1]-cy,q[:,0]);ra=np.hypot(q[:,0],q[:,1]-cy);r=[]
  for t in th:
    y_=np.sin(t);m=(np.abs(q[:,2]-(z+incl*y_))<.11)&(np.abs((an_-t+np.pi)%(2*np.pi)-np.pi)<.20);r.append(np.percentile(ra[m],88) if m.sum()>2 else np.nan)
  r=np.array(r);i=np.arange(n);ok=~np.isnan(r);r=np.interp(i,i[ok],r[ok]);r=np.minimum(r,tope);r=(np.roll(r,1)+2*r+np.roll(r,-1))/4+hol;V=[]
  for t,x in zip(th,r):
    d=np.array([np.cos(t),np.sin(t),0]);b=np.array([0,cy,z+incl*np.sin(t)])
    V+=[b+d*(x-.02)-[0,0,an],b+d*(x+gr)-[0,0,an*.8],b+d*(x+gr)+[0,0,an*.8],b+d*(x-.02)+[0,0,an]]
  F=[]
  for a in range(n):
    b=(a+1)%n
    for e in range(3):F+=[(a*4+e,b*4+e,b*4+e+1),(a*4+e,b*4+e+1,a*4+e+1)]
  V=np.array(V);F=np.array(F);cen=V[F].mean(1);nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);
  if ((cen-[0,cy,0])*nn)[:,:2].sum()<0:F=F[:,::-1]
  mete(V,F,c);return th,r,cy
def bulto(c,h,exp,col,pes,nu=14,nv=9,rot=np.eye(3)):
  """caja abombada (superelipsoide)"""
  f=lambda x,e:np.sign(x)*np.abs(x)**e;V=[];F=[]
  for a in range(nv+1):
    for b in range(nu):
      v_,u_=-np.pi/2+np.pi*a/nv,2*np.pi*b/nu;V.append(np.array(c)+rot@(np.array(h)*[f(np.cos(v_),exp)*f(np.cos(u_),exp),f(np.sin(v_),exp),f(np.cos(v_),exp)*f(np.sin(u_),exp)]))
  for a in range(nv):
    for b in range(nu):
      i,j=a*nu+b,a*nu+(b+1)%nu;F+=[(i,i+nu,j+nu),(i,j+nu,j)]
  mete(V,F,col,pes)
def disco(c,nor,r,g,col,pes,n=12):
  B=bis(nor,[0,1,.01]);V=[np.array(c)+B@[s*g,0,0] for s in(-1,1)];F=[]
  for s in(-1,1):V+=[np.array(c)+B@[s*g,r*np.cos(t),r*np.sin(t)] for t in np.arange(n)/n*2*np.pi]
  for i in range(n):
    j=(i+1)%n;F+=[(0,2+j,2+i),(1,2+n+i,2+n+j),(2+i,2+j,2+n+j),(2+i,2+n+j,2+n+i)]
  mete(V,F,col,pes)
LOM=([1,2,0,0],[.75,.25,0,0]);PES_CU=([3,2,0,0],[.7,.3,0,0]);ZB=.08
th,rr,cy=cinto(ZB,.055,.016,OSCURO);rx=np.interp(0,[-.2,0,.2],[rr[-1],rr[0],rr[1]])
for s in(1,-1):
  B=R(0,0,s*7);c=np.array([s*(rx+.075),.66,ZB]);bulto(c,(.085,.17,.19),.55,CUERO,LOM,rot=B);bulto(c+B@[s*.012,.075,0],(.088,.105,.200),.45,OSCURO,LOM,rot=B);disco(c+B@[s*.104,-.02,0],B@[s,0,0],.034,.012,ORO,LOM)
  bulto(c+B@[0,.17,0],(.055,.03,.12),.6,ORO,LOM,nu=10,nv=5,rot=B)               # las monedas asoman por la boca
th,rr,cy=cinto(.93,.035,.018,OSCURO,incl=.10,tope=.42)
for a in(-90,-62,-118,-36,-144):
  r=np.interp(a%360,np.append(th/D,360),np.append(rr,rr[0]));d=np.array([np.cos(a*D),np.sin(a*D),0]);disco(np.array([0,cy,.93+.10*np.sin(a*D)+.055])+d*(r+.045),d*[1,1,0]+[0,0,.9],.056 if a==-90 else .046,.010,ORO,PES_CU)
disco(Q[34],[0,0,1],.075,.012,ORO,([34,0,0,0],[1,0,0,0]),n=16)
arreo=dict(P=np.concatenate(aP),N=np.concatenate(aN),C=np.concatenate(aC),J=np.concatenate(aJ),W=np.concatenate(aW),I=np.concatenate(aI));print('arreos',len(arreo['I'])//3,'triángulos')
XV=np.concatenate([P,arreo['P'][:-1]]);XJ=np.concatenate([J,arreo['J'][:-1]]);XW=np.concatenate([W,arreo['W'][:-1]]);SIN=~np.concatenate([np.zeros(len(P),bool),arreo['J'][:-1,0]==34])
def skin(G,T,m=slice(None)):
  v,j,w=XV[m],XJ[m],XW[m];return sum(w[:,k,None]*(np.einsum('vij,vj->vi',G[j[:,k]],v-Q[j[:,k]])+T[j[:,k]]) for k in range(4))
# --- esqueleto
PAT=dict(DI=(18,19,20,21),DD=(22,23,24,25),TI=(26,27,28,29),TD=(30,31,32,33));PIV=np.array([0,-.028,.075])
def pie(n,x=None,z=None,h=0,p=0,y=0):
  """pata en el suelo: sitio de la punta, altura, talón alzado (p) y giro"""
  f=PAT[n];q=Q[f[3]]+PIV;sg=1 if n[1]=='I' else -1;x=abs(q[0]) if x is None else x;z=q[2] if z is None else z;A=R(p,sg*y);return dict(t=np.array([sg*x,h,z])-A@PIV,A=A)
def solve(f,nota=None):
  G=[np.eye(3)]*NB;T=[np.zeros(3)]*NB;ca,me,pe,cu,cz=f['ejes'];G[0],G[1],G[2],G[3],G[4]=ca,me,pe,cu,cz
  for i in range(1,5):T[i]=T[i-1]+G[i-1]@REL[i]
  an,pt=f['en'];d=np.array(pt)-T[an]
  for i in range(5):T[i]=T[i]+d
  def hijo(i,g):G[i]=g;T[i]=T[par[i]]+G[par[i]]@REL[i]
  o_=f.get('orejas',0)
  for i,s in((5,1),(6,-1)):hijo(i,cz@R(-o_*.4,0,-s*o_))
  for i in(7,8):hijo(i,cz)
  hijo(9,cz@R(f.get('boca',0)))
  # cola: rumbo propio en el mundo, y nunca bajo tierra
  q=f['cola'];rad=[.17,.17,.165,.155,.14,.12,.09,.05]
  for k in range(8):
    p_,y_=q(k);i=10+k;T[i]=T[par[i]]+G[par[i]]@REL[i];L=.25;sue=rad[min(k+1,7)]*.92
    g=R(p_,y_);b=mix(ca,g,min(1,.35+.3*k)) if k<3 else g
    dy=(T[i]+b@[0,0,-L])[1]
    if dy<sue:                                    # alza el tramo hasta que apoye
      s_=np.clip((sue-T[i][1])/L,-.95,.95);v=b@[0,0,-1];h_=un(v*[1,0,1]);b=bis(h_*np.sqrt(1-s_*s_)+[0,s_,0],[0,1,0])@bis([0,0,-1],[0,1,0]).T
    G[i]=b
  for n,(a,b,c,e) in PAT.items():
    de=n[0]=='D';sg=1 if n[1]=='I' else -1;Gp=G[par[a]];m=f['pies'][n];ti=T[par[a]]+Gp@REL[a];F=np.array(m['t'],float);A=m['A'];ta=F+A@(-REL[e]);l1,l2=np.linalg.norm(REL[b]),np.linalg.norm(REL[c])
    sl=(F-A@[0,0,0])-(ti+(Q[e]-Q[a]));sl=np.clip(sl*.30,-.11,.11)*(1 if de else .6)*f.get('omo',1);ti=ti+sl          # la paletilla resbala con el paso
    po=m.get('codo');po=Gp@np.array(po,float) if po is not None else Gp@np.array([sg*.25,.1,-1.] if de else [sg*.25,-.35,1.]);d=ta-ti
    if m.get('alza',1):                           # si no llega, levanta el talón sin mover la punta
      pt=F+A@PIV;A0=A
      for g in range(0,66,1):
        A=A0@R(g);F=pt-A@PIV;ta=F+A@(-REL[e]);d=ta-ti
        if np.linalg.norm(d)<=(l1+l2)*.985:break
    L=np.linalg.norm(d);l_=np.clip(L,.12,(l1+l2)*.995);u=d/L;po=un(po-u*(po@u));ca_=np.clip((l1*l1+l_*l_-l2*l2)/(2*l1*l_),-1,1);mid=ti+u*l1*ca_+po*l1*np.sqrt(1-ca_*ca_);w=ti+u*l_
    dr=Q[c]-Q[a];ur=un(dr);pr=un((Q[b]-Q[a])-ur*((Q[b]-Q[a])@ur));hr=np.cross(ur,pr);hz=np.cross(u,po)
    if nota is not None:nota[n]=max(nota.get(n,0),(L-l_)*100)
    T[a]=ti;G[a]=bis(mid-ti,hz)@bis(REL[b],hr).T;T[b]=mid;G[b]=bis(w-mid,hz)@bis(REL[c],hr).T;T[c]=w;G[c]=A;T[e]=w+A@REL[e];G[e]=A@R(m.get('dedo',0))
  T[34]=np.array(f['moneda'][0]) if 'moneda' in f else T[2]+G[2]@REL[34];G[34]=f['moneda'][1] if 'moneda' in f else np.eye(3)
  return np.array(G),np.array(T)
S=lambda ph,k=1,d=0.:np.sin(2*np.pi*(k*ph-d));C=lambda ph,k=1,d=0.:np.cos(2*np.pi*(k*ph-d))
def curva(t,*k):return Pc([a[0] for a in k],np.array([a[1] for a in k],float))(np.clip(t,k[0][0],k[-1][0]))
def bump(t,a,b,c,d):return ss(a,b,t)*(1-ss(c,d,t))
CL={};Y1=.680
def lazo(T,fn):n=round(T*(60 if T<.7 else 24));f=[fn(i/n) for i in range(n)];return T,f+[f[0]]
def una(T,fn,fps=40):n=round(T*fps);return T,[fn(i*T/n) for i in range(n+1)]
def col(p=-9,y=0,on=0,ph=0,vo=0,cu=0):return lambda k:(p+vo*np.sin(2*np.pi*(ph-.10*k))*(.4+.12*k)+cu*k,y*(.25+.15*k)+on*np.sin(2*np.pi*(ph-.11*k))*(.35+.14*k))
PIES=lambda **k:{n:pie(n,**k.get(n,{})) for n in PAT}
# --- quieta: respira, olisquea y menea la cola
def idle(ph):
  t=ph*3.6;r=S(ph,2);ol=bump(t,1.9,2.1,2.7,3.0);ola=ol*np.sin(2*np.pi*5*t);y=14*bump(t,.5,.8,1.4,1.8)-10*ol
  return dict(en=(1,(.012*S(ph),Y1+.008*r,0)),ejes=(R(2+.5*r,2*S(ph),0),R(1,0,S(ph)),R(3-.6*r,-2*S(ph)+y*.1,0),R(-2-6*ol,y*.45,0),R(4-10*ol+1.6*ola,y,3*S(ph))),boca=3+2.5*ol*(1+ola),orejas=10*bump(t,1.0,1.06,1.1,1.2)+8*ol,cola=col(-10,0,13,ph,3),pies=PIES())
CL['Idle']=lazo(3.6,idle)
def paso(n,ph,d,L,z0,lift,x,tal=34):
  ph%=1
  if ph<d:q=ph/d;return pie(n,x,z0+L*(.5-q),0,tal*ss(.62,1,q))
  q=(ph-d)/(1-d);k=L*(1-d)/d;a,b=z0-L/2,z0+L/2;h=2*q**3-3*q*q+1;z=a*h+b*(1-h)-k*.5*(q**3-2*q*q+q)-k*.5*(q**3-q*q);return pie(n,x,z,lift*np.sin(np.pi*q**.85),tal*(1-ss(0,.35,q))+30*np.sin(np.pi*q)-14*ss(.6,.95,q)*(1-ss(.95,1,q)))
V=dict(Walk=1.94,Run=6.8)
def walk(ph):
  # paso de nutria: baja, ondulando de la nariz a la cola
  T=.62;d=.60;L=V['Walk']*T*d;pa=dict(TI=0,DI=.22,TD=.5,DD=.72);cy_,py=-C(ph,1,.02),-C(ph,1,.24)
  return dict(en=(1,(.018*S(ph,1,.1),Y1-.012+.010*C(ph,2,.1),0)),ejes=(R(2+1.5*C(ph,2),11*cy_,-4*S(ph,1,.05)),R(0,0,0),R(6-1.5*C(ph,2,.2),11*py,4*S(ph,1,.25)),R(-4,3*py,0),R(3+1.5*C(ph,2,.3),1.5*S(ph),0)),boca=2,cola=col(-10,0,20,ph,2),
    pies={n:paso(n,ph-pa[n],d,L,(.80 if n[0]=='D' else -.70),.11 if n[0]=='D' else .10,.235) for n in PAT})
CL['Walk']=lazo(.62,walk)
def run(ph):
  # galope a saltos: se encoge como un muelle, empuja con las dos de atrás y se estira en el aire
  T=.46;d=.25;L=V['Run']*T*d;a=C(ph,1,.90);ca=-6*C(ph,1,.17);y=Y1-.01+.065*C(ph,2,2*.36);pa=dict(TI=.02,TD=-.03,DI=.50,DD=.56)
  return dict(en=(1,(0,y+.115*a,-.03*a)),ejes=(R(-21*a+ca+2),R(ca+2*a),R(24*a+ca+3),R(8*a+ca*.4-4),R(-5*a+2)),boca=5+2*a,orejas=22,cola=col(-4+8*a,0,3,ph,13),
    pies={n:paso(n,ph-pa[n],d,L,(.74 if n[0]=='D' else -.60),.17 if n[0]=='D' else .20,.20 if n[0]=='D' else .25,46) for n in PAT})
CL['Run']=lazo(.46,run)
g0=idle(0);E0=g0['ejes']
def rc(t,k):
  ts=np.array([a[0] for a in k]);t=np.clip(t,ts[0],ts[-1]);i=min(np.searchsorted(ts,t,'right')-1,len(k)-2);i=max(i,0);return mix(k[i][1],k[i+1][1],ss(0,1,(t-ts[i])/(ts[i+1]-ts[i])))
def bocado(t,im=.47,fin=.95):
  """se recoge, salta estirándose y muerde sacudiendo la cabeza"""
  s=t-im;c=lambda *k:curva(s,*k);e=lambda i,*k:rc(s,[(-im,E0[i])]+[(a,b) for a,b in k]+[(fin-im,E0[i])]);sac=bump(s,.02,.06,.16,.26)*np.sin(2*np.pi*s/.09);zd=.34*(ss(-.20,-.02,s)-ss(.22,.42,s));hd=.17*np.sin(np.pi*np.clip((s+.20)/.19,0,1))+.06*np.sin(np.pi*np.clip((s-.22)/.2,0,1))
  return dict(en=(1,c((-im,(0,Y1,0)),(-.24,(0,Y1-.08,-.22)),(-.10,(0,Y1+.05,.02)),(.02,(0,Y1-.03,.22)),(.16,(0,Y1-.05,.21)),(fin-im,(0,Y1,0)))),
   ejes=(e(0,(-.24,R(-22)),(-.08,R(-12)),(.02,R(4)),(.18,R(2))),e(1,(-.24,R(2)),(-.08,R(-12)),(.02,R(0)),(.18,R(2))),e(2,(-.24,R(20)),(-.10,R(-20)),(.02,R(8)),(.18,R(12))),e(3,(-.24,R(-14)),(-.10,R(-26)),(.02,R(10)),(.18,R(12,7*sac))),e(4,(-.24,R(-4)),(-.09,R(-34)),(.02,R(16)),(.18,R(10,15*sac,14*sac)))),
   boca=c((-im,3),(-.24,8),(-.08,44),(-.02,40),(.02,2),(.2,3),(fin-im,3)),orejas=26*bump(s,-.3,-.2,.15,.35),cola=col(c((-im,-10),(-.22,-2),(-.02,16),(.2,-6),(fin-im,-10)),8*sac,13*(1-bump(s,-im,-.3,.2,fin-im)),0,3),
   pies=PIES(DI=dict(z=Q[21][2]+.075+zd,h=hd,p=26*bump(s,-.22,-.16,-.12,-.04)),DD=dict(z=Q[25][2]+.075+zd*.9,h=hd*.9,p=26*bump(s,-.22,-.16,-.12,-.04)),TI=dict(p=38*bump(s,-.16,-.02,.16,.36)),TD=dict(p=38*bump(s,-.16,-.02,.16,.36))))
CL['Attack']=una(.95,bocado,60)
def hit(t):
  k=bump(t,0,.07,.10,.40);r=np.sin(2*np.pi*t/.2)*k
  return dict(en=(1,(-.05*k,Y1-.07*k,-.13*k)),ejes=(R(2+4*k,8*k,0),R(1-4*k,-8*k,5*k),R(3-10*k,-14*k,8*k),R(-2-14*k,-24*k,10*k),R(4-18*k,-34*k+8*r,20*k)),boca=3+24*k,orejas=30*k,cola=col(-10+16*k,10*k,0,0,0),pies=PIES())
CL['Hit']=una(.40,hit,60)
def torbellino(t):
  """da una vuelta entera barriendo con la cola a ras de suelo"""
  a=curva(t,(0,0),(.55,-28),(.75,-30),(1.35,190),(1.75,345),(1.95,365),(2.2,360),(2.5,360));e=bump(t,.6,.9,1.6,2.0);A=R(0,a);u=np.clip((t-.70)/1.15,0,1);f=dict(en=(1,(0,Y1-.09*bump(t,.2,.6,1.7,2.3)+.03*e,0)),
   ejes=tuple(A@x for x in(mix(E0[0],R(-3,-16,-4),e),mix(E0[1],R(0,0,-4),e),mix(E0[2],R(4,18,-6),e),mix(E0[3],R(0,30,-4),e),mix(E0[4],R(4,40,-4),e))),boca=3+22*e,orejas=24*e,cola=None,pies={})
  y_=a-curva(t,(0,0),(.6,30),(1.0,-34),(1.6,-26),(1.95,24),(2.5,0));g=col(-10+4*e,0,13*(1-e),t/2.5,3);f['cola']=lambda k:(g(k)[0],a+(g(k)[1] if e<1e-3 else g(k)[1]*(1-e)+(y_-a)*(.25+.12*k)*(1 if e>0 else 0)))
  for n,fa in(('DI',0),('TD',0),('DD',.5),('TI',.5)):
    w=(u*3+fa)%1;q=pie(n,h=.08*abs(np.sin(np.pi*w))*(0<u<1),p=20*abs(np.sin(np.pi*w))*(0<u<1));f['pies'][n]=dict(t=A@q['t'],A=A@q['A'])
  return f
CL['SpecialSkill']=una(2.5,torbellino,30)
def muere(t):
  """se le doblan las patas, rueda de costado y queda tendida"""
  c=lambda *k:curva(t,*k);ro=c((0,0),(.18,-8),(.42,4),(.80,74),(.95,86),(1.10,82),(1.3,83));y=c((0,Y1),(.12,Y1+.03),(.42,.42),(.62,.46),(.86,.36),(1.0,.375),(1.3,.37));x=c((0,0),(.42,0),(.86,-.20),(1.3,-.22));k=ss(.05,.45,t);v=ss(.45,.85,t)
  B=lambda p,y_,r:R(0,y_)@Ro.from_euler('Z',ro*r,degrees=True).as_matrix()@R(p)
  f=dict(en=(1,(x,y,-.05*k)),ejes=(B(2-9*v,8*v,1),B(1,0,1),B(3+6*k-10*v,-10*v,1),B(-2-16*bump(t,0,.12,.2,.4)+10*v,-20*v,.98),B(4-24*bump(t,0,.12,.2,.4)+14*v,-26*v,.95)),boca=c((0,3),(.12,34),(.4,10),(.9,16),(1.3,13)),orejas=20*k,cola=lambda q:(-10-6*k,(20+7*q)*v*.8),pies={},omo=1-v)
  G=B(0,0,1)
  for n in PAT:
    sg=1 if n[1]=='I' else -1;p0=pie(n,x=abs(Q[PAT[n][3]][0])+.10*k,z=Q[PAT[n][3]][2]+PIV[2]+(.12 if n[0]=='D' else -.10)*k);an=T_=np.array([x,y,-.05*k])
    # tendida: las patas quedan sueltas hacia el vientre, la de arriba vencida
    lo=an+G@(np.array([Q[PAT[n][3]][0]*(.45 if sg<0 else .75),-.66,(.80 if n[0]=='D' else -.80)+.12*sg])-[0,0,0]);lo[1]=max(lo[1],.06)
    g_=G@R(48);f['pies'][n]=dict(t=p0['t']*(1-v)+lo*v+[0,.05*np.sin(np.pi*v),0],A=mix(p0['A'],g_,v))
  return f
CL['Death']=una(1.3,muere,40)
# --- erguida sobre los cuartos traseros, como se plantan las nutrias
def erguida(r=0,yaw=0,cab=(0,0,0),lad=0,manos=None,boca=2,moneda=None,cola=0,baj=0):
  cd=(0,ALT+.004*r,-.62);ca,me,pe=R(-58,yaw*.10,lad*.5),R(-74+.6*r+baj*.4,yaw*.30,lad),R(-80+1.2*r+baj,yaw*.45,lad);f=dict(en=(0,cd),ejes=(ca,me,pe,R(-40+cab[0]*.4+baj*.5,yaw*.7+cab[1]*.4,lad+cab[2]*.4),R(6+cab[0],yaw+cab[1],cab[2])),boca=boca,cola=lambda k:(-12,cola*(.3+.16*k)),
   pies=dict(TI=pie('TI',.33,-.16,y=14),TD=pie('TD',.33,-.16,y=14)));T1=np.array(cd)+ca@REL[1];T2=T1+me@REL[2];f['pecho']=(pe,T2)
  for n,sg in(('DI',1),('DD',-1)):
    w=(manos or {}).get(n);p=np.array([sg*.13,-.44,.02+.01*r]) if w is None else np.array(w[0],float);A=pe@R(118 if w is None else w[1],-sg*(20 if w is None else w[2]),0);f['pies'][n]=dict(t=T2+pe@p,A=A,codo=(sg*.75,.1,-.8),dedo=25,alza=0)
  if moneda is not None:f['moneda']=(T2+pe@np.array(moneda[0],float),pe@moneda[1])
  f['omo']=.4;return f
ALT=.45;f_=erguida();G,T=solve(f_);m_=np.isin(dom,[0,10,11]);ALT-=skin(G,T,np.where(m_)[0])[:,1].min()+.012;print('sentada a',round(ALT,3))
CL['Sentada']=lazo(4.8,lambda ph:erguida(S(ph,2),5*S(ph),(3*bump(ph*4.8,2.6,2.8,3.1,3.4),10*bump(ph*4.8,.6,.8,1.6,1.9)-12*bump(ph*4.8,2.4,2.6,3.6,3.9),8*bump(ph*4.8,2.4,2.6,3.6,3.9)),cola=16*S(ph)))
def vigila(ph):
  t=ph*4.4;y=38*bump(t,.3,.65,1.5,1.9)-38*bump(t,1.9,2.4,3.3,3.9);ol=bump(t,.8,.95,1.3,1.5)+bump(t,2.6,2.75,3.1,3.3);return erguida(S(ph,3),y,(-5*ol+1.5*ol*np.sin(t*34),y*.35,0),boca=2+3*ol,cola=-y*.4)
CL['Vigila']=lazo(4.4,vigila)
def cuenta(ph):
  """cobra: mira la moneda por las dos caras, la muerde, te mira y la guarda en el collar; y saca otra"""
  ph=ph%1;t=ph*6.0;mo=bump(t,1.5,1.85,2.35,2.7);gu=bump(t,3.6,4.0,4.4,4.9);mi=bump(t,2.6,2.9,3.4,3.7);fr=S(ph,8)*bump(t,.1,.4,1.2,1.5)
  ce=np.array([0,-.47,.10])+np.array([0,.02,.30])*mo+np.array([0,.17,.12])*gu;ce[2]+=.012*fr;giro=180*ss(.5,.9,t)+180*ss(1.0,1.35,t);ve=ss(4.02,4.12,t)*(1-ss(4.3,4.4,t))
  f=erguida(S(ph,2),0,(26-22*mi-16*mo+6*gu+3*bump(t,2.0,2.06,2.1,2.2),10*mi,12*mi-6*bump(t,.4,.6,1.2,1.4)),manos=dict(DI=(ce+[.085,-.01,.0],112,-34),DD=(ce+[-.085,-.01,.0],112,-34)),boca=2+24*bump(t,1.6,1.8,1.95,2.02)+4*mi,moneda=(ce+[0,-.04,.05],R(70)@R(0,giro)),cola=14*S(ph));f['ve']=1-ve;return f
CL['Cuenta']=lazo(6.0,cuenta)
# --- hornea y mide
out=[]
for name,(T_,fr) in CL.items():
  nota={};rot=[];pos=[];hom=[];ve=[];lo=[];pa=[]
  if name in('Attack','Death','SpecialSkill','Hit'):          # el vientre no entra en la tierra
    for f in fr:
      G,T=solve(f);v=skin(G,T,SIN if False else np.where(~np.isin(XJ[np.arange(len(XJ)),XW.argmax(1)],[21,25,29,33,20,24,28,32]))[0])[:,1].min()
      if v<0:f['en']=(f['en'][0],np.array(f['en'][1],float)+[0,-v,0])
  for f in fr:
    G,T=solve(f,nota);X=skin(G,T);lo.append(X[:,1].min());rot.append([Ro.from_matrix(G[i] if par[i]<0 else G[par[i]].T@G[i]).as_quat() for i in range(NB)]);pos.append(T[0]);hom.append([G[par[i]].T@(T[i]-T[par[i]]) for i in(18,22,26,30,34)]);ve.append(f.get('ve',1 if 'moneda' in f else 0));pa.append(T[[21,25,29,33]])
  q=np.array(rot)
  for k in range(1,len(q)):q[k]*=np.where((q[k]*q[k-1]).sum(1)<0,-1,1)[:,None]
  dq=2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(2)),0,1))/D/(T_/(len(q)-1));mx=np.unravel_index(dq.argmax(),dq.shape);print(name,T_,len(fr),'suelo',round(min(lo),3),round(lo[0],3),'le falta (cm)',{k:round(v,1) for k,v in nota.items()},'giro',nm[mx[1]],round(dq.max()),'en',round(mx[0]*T_/(len(q)-1),2))
  out.append(dict(name=name,t=np.linspace(0,T_,len(fr)).tolist(),rot=q.transpose(1,0,2).reshape(NB,-1).tolist(),pos=np.array(pos).ravel().tolist(),hom=np.array(hom).transpose(1,0,2).reshape(5,-1).tolist(),ve=np.maximum(np.repeat(ve,3),.001).tolist()))
json.dump(dict(huesos=[dict(n=nm[i],p=nm[par[i]] if par[i]>=0 else None,t=REL[i].tolist(),q=Q[i].tolist()) for i in range(NB)],hom=['H18','H22','H26','H30','Moneda'],piel={k:dict(P=v[0].ravel().tolist(),N=v[1].ravel().tolist()) for k,v in piel.items()},arreo={k:np.round(v,5).ravel().tolist() for k,v in arreo.items()},anims=out),open('nuevo.json','w'))
