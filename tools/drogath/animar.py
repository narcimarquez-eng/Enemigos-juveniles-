"""Drogath: tobillos, puntas de los pies, muñecas, hacha, escudo y taparrabos con hueso propio, y animaciones por IK (pies apoyados, hacha dirigida).
Lee medio.json (LOD1), movil.json (LOD2) y, si está, juego.json: comparten esqueleto. Los pesos se deciden en el Medio y pasan a los otros por cercanía."""
import json,os,numpy as np
from scipy.interpolate import PchipInterpolator as Pc
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as gf
D=np.pi/180;AL=dict(Pelvis_Chassis='Hips',Torso_Main='Chest',Neck_Assembly='Neck',Head_Helm_Assembly='Head',Articulated_Lower_Jaw='Jaw')
for s,k in(('Left','L'),('Right','R')):AL.update({'Arm_Or_Foreleg_'+k:s+'Arm','Elbow_Joint_'+k:s+'ForeArm','Leg_'+k:s+'UpLeg','Knee_Hock_'+k:s+'Leg'})
F={k:json.load(open(k+'.json')) for k in('medio','movil','juego') if os.path.exists(k+'.json')};o=F['medio'];N=o['nodes']
IB=np.array(o['ibm']).reshape(-1,4,4).transpose(0,2,1);B=np.linalg.inv(IB);ori=[N[j]['n'] for j in o['joints']];nm=[AL[n] for n in ori];real=list(ori);ix=lambda n:nm.index(n)
BR=[b[:3,:3]/np.linalg.norm(b[:3,0]) for b in B];Q=[b[:3,3].copy() for b in B]
PAR={'Hips':None,'Chest':'Hips','Neck':'Chest','Head':'Neck','Jaw':'Head'}
for s in('Left','Right'):PAR.update({s+'Arm':'Chest',s+'ForeArm':s+'Arm',s+'UpLeg':'Hips',s+'Leg':s+'UpLeg'})
NUEVOS={}
for s,k,x in(('Left','L',1),('Right','R',-1)):
  NUEVOS[s+'Hand']=('Mano_'+k,s+'ForeArm',(x*.905,1.325,.425));NUEVOS[s+'Foot']=('Pie_'+k,s+'Leg',(x*.262,.125,.005));NUEVOS[s+'Toe']=('Punta_'+k,s+'Foot',(x*.285,.035,.215))
for s,k in(('Left','L'),('Right','R')):NUEVOS[s+'Hom']=('Hombro_'+k,'Chest',tuple(Q[ix(s+'Arm')]))
NUEVOS['Escudo']=('Escudo','LeftHand',NUEVOS['LeftHand'][2]);NUEVOS['Hacha']=('Hacha','RightHand',NUEVOS['RightHand'][2])
FALDA={'F':((0,1.24,.30),(0,.90,.31))};NUEVOS['Falda_F1']=('Taparrabos_1','Hips',FALDA['F'][0]);NUEVOS['Falda_F2']=('Taparrabos_2','Falda_F1',FALDA['F'][1])
for n,(r_,p,c) in NUEVOS.items():nm.append(n);real.append(r_);BR.append(np.eye(3));Q.append(np.array(c,float));PAR[n]=p
Q=np.array(Q);NB=len(nm);par=[ix(PAR[n]) if PAR[n] else -1 for n in nm];REL=np.array([Q[i]-(Q[par[i]] if par[i]>=0 else 0) for i in range(NB)])
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def une(o_):
  P=[];w=[];mt=[];uv=[];il=[]
  for k,p in enumerate(o_['prims']):
    a=np.array(p['POSITION']).reshape(-1,3);j=np.array(p['JOINTS_0']).reshape(-1,4);q=np.array(p['WEIGHTS_0']).reshape(-1,4);w_=np.zeros((len(a),NB));np.add.at(w_,(np.repeat(np.arange(len(a)),4),j.ravel()),q.ravel())
    u,inv=np.unique(a.round(4),axis=0,return_inverse=True);inv=inv.ravel();q=list(range(len(u)))
    def f_(x):
      while q[x]!=x:q[x]=q[q[x]];x=q[x]
      return x
    for t in inv[np.array(p['idx']).reshape(-1,3)]:
      for b in t[1:]:q[f_(b)]=f_(t[0])
    il.append(np.array([f_(i) for i in range(len(u))])[inv]+k*100000);P.append(a);w.append(w_/w_.sum(1,keepdims=True));mt.append(np.full(len(a),k));uv.append(np.array(p['TEXCOORD_0']).reshape(-1,2))
  return np.concatenate(P),np.concatenate(w),np.concatenate(mt),np.concatenate(uv),np.concatenate(il)
P,w,mt,uv,isla=une(o);W0=w.copy();XV=P;dom=w.argmax(1)
PIEL,ROPA,PELO=0,1,3
def pasa(m,de,a_):w[:,ix(a_)]+=w[:,ix(de)]*m;w[:,ix(de)]*=1-m
for s in('Left','Right'):
  e=Q[ix(s+'ForeArm')];ax=Q[ix(s+'Hand')]-e;l=np.linalg.norm(ax);ax/=l;t=(P-e)@ax;pasa(np.where(mt==PIEL,ss(l-.05,l+.03,t),0),s+'ForeArm',s+'Hand')
  f=1-ss(.10,.20,P[:,1]);pasa(f,s+'Leg',s+'Foot');pasa(ss(.17,.26,P[:,2]),s+'Foot',s+'Toe')
for s in('Left','Right'):   # el giro del brazo sobre sí mismo no arrastra la hombrera ni la piel de lobo, y en la carne se reparte
  a=Q[ix(s+'Arm')];ax=Q[ix(s+'ForeArm')]-a;l=np.linalg.norm(ax);t=(P-a)@ax/l/l;pasa(np.where(mt==PIEL,1-ss(.05,.85,t),1),s+'Arm',s+'Hom')
def suelto(h,otro):   # lo que se empuña: islas de ropa rígidas al codo que asoman más allá de la muñeca
  r=np.zeros(len(P),bool);e=Q[ix(h+'ForeArm')];ax=Q[ix(h+'Hand')]-e;ax/=np.linalg.norm(ax)
  for c in np.unique(isla[(mt==ROPA)&(dom==ix(h+'ForeArm'))]):
    m=isla==c;t=(P[m]-e)@ax
    if t.max()>.47:r|=m
  w[r]=0;w[r,ix(otro)]=1;return r
ESC=suelto('Left','Escudo');ARMA=suelto('Right','Hacha')
# el resto de las piezas del escudo y del hacha (remaches, correas): las que quedan pegadas a su plano o a su asta
E_=P[ESC];c0=E_.mean(0);N0=np.linalg.svd(E_-c0,full_matrices=False)[2][2];N0*=np.sign(N0[0])
for c in np.unique(isla[(mt==ROPA)&(w[:,ix('LeftForeArm')]>.5)]):
  m=isla==c;q=P[m]
  if np.linalg.norm(np.ptp(q,0))<.16 and ((q-c0)@N0).min()>-.09 and not ESC[m].any():w[m]=0;w[m,ix('Escudo')]=1;ESC|=m;print('remache',m.sum(),q.mean(0).round(2))
print('piezas sueltas en el antebrazo derecho',[(int((isla==c).sum()),P[isla==c].mean(0).round(2).tolist()) for c in np.unique(isla[(mt==ROPA)&(w[:,ix('RightForeArm')]>.5)])])
TELA=np.zeros(len(P),bool)
for c in np.unique(isla[mt==ROPA]):
  m=isla==c;lo,hi=P[m].min(0),P[m].max(0)
  if lo[1]<.6 and lo[1]>.4 and hi[1]>1.25 and hi[0]-lo[0]<.4:TELA|=m
y=P[:,1];t1=1-ss(1.10,1.27,y);t2=1-ss(.78,1.0,y);w[TELA]=0;w[TELA,ix('Hips')]=(1-t1)[TELA];w[TELA,ix('Falda_F1')]=(t1*(1-t2))[TELA];w[TELA,ix('Falda_F2')]=(t1*t2)[TELA]
print('escudo',ESC.sum(),'hacha',ARMA.sum(),'taparrabos',TELA.sum(),'normal',N0.round(2))
def cuatro(w):
  js=np.argsort(-w,1)[:,:4];ws=np.take_along_axis(w,js,1);return js,ws/ws.sum(1,keepdims=True)
js,ws=cuatro(w);dom=w.argmax(1);PESOS={'medio':(js,ws)};arb=cKDTree(np.c_[P,uv*2,mt*10,W0[:,:len(ori)]*.3])
for k in F:
  if k!='medio':
    P2,w2,m2,u2,_=une(F[k]);d,i=arb.query(np.c_[P2,u2*2,m2*10,w2[:,:len(ori)]*.3]);q_=w[i].copy()
    PESOS[k]=cuatro(q_);print(k,'distancia al vértice del Medio: media %.3f, máxima %.3f'%(d.mean(),d.max()))
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def R(p=0,y=0,r=0):return ry(y*D)@rx(p*D)@rz(r*D)      # p>0 se inclina adelante, y>0 gira a su izquierda
un=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def bis(d,h):d=un(d);h=un(h-d*(np.asarray(h)@d));return np.stack([d,h,np.cross(d,h)],1)
def mix(A,C,k):return A@Ro.from_rotvec(Ro.from_matrix(A.T@C).as_rotvec()*k).as_matrix()
A_=P[ARMA];c1=A_.mean(0);AST=max((isla==c for c in np.unique(isla[ARMA])),key=lambda m:np.linalg.norm(np.ptp(P[m],0)));cA=P[AST].mean(0);U0=np.linalg.svd(P[AST]-cA,full_matrices=False)[2][0];U0*=np.sign(U0[2])
r_=A_-c1-np.outer((A_-c1)@U0,U0);E0=un(np.linalg.svd(r_,full_matrices=False)[2][0]);E0=un(E0-U0*(E0@U0));AX0=np.stack([U0,E0,np.cross(U0,E0)],1);h_=Q[ix('Hacha')]
fa_=un(Q[ix('RightHand')]-Q[ix('RightForeArm')]);pu=h_+fa_*.10;_g=cA+U0*((pu-cA)@U0);_q=ix('Hacha');Q[_q]=_g;REL[_q]=_g-Q[par[_q]]   # el hacha gira donde la agarra el puño
print('asta',U0.round(2),'filo',E0.round(2),'de la mano',round(((A_-h_)@U0).min(),2),'a',round(((A_-h_)@U0).max(),2),'separada',((cA-h_)-U0*((cA-h_)@U0)).round(3),'escudo: centro',(c0-Q[ix('LeftHand')]).round(2),'saliente',round(((E_-c0)@N0).min(),3),round(((E_-c0)@N0).max(),3),'codo',round((Q[ix('LeftForeArm')]-c0)@N0,3),AST.sum())
SH0=bis(N0,[0,1,0])
def hacha(u,e):return bis(u,e)@AX0.T
def escudo(n,up=(0,1,0)):return bis(n,up)@SH0.T
NEU={s:np.eye(3) for s in('Left','Right')}
BO={s:tuple(np.unique((P[m]-Q[ix(s+'Foot')]).round(3),axis=0) for m in((w[:,ix(s+'Foot')]>.5),(w[:,ix(s+'Toe')]>.5))) for s in('Left','Right')}
def pie(s,x,zv,h=0,p=0,yw=0,ro=0):
  """pie en el suelo: con p>0 levanta el talón y dobla la punta, con p<0 apoya el talón; el punto de apoyo no se mueve"""
  A=ry(yw*D)@rx(p*D)@rz(ro*D);At=ry(yw*D)@rx((p if p<0 else p*.75*ss(.03,.16,h))*D)@rz(ro*D);A0=ry(yw*D);v,vt=BO[s];tq=REL[ix(s+'Toe')]
  b=np.array([0,-Q[ix(s+'Foot')][1],tq[2] if p>0 else -.10]);d=A0@b-A@b;lo=min((v@A.T)[:,1].min(),((vt-tq)@At.T+A@tq)[:,1].min())
  return dict(p=np.array([x+d[0],-lo+h,zv+d[2]]),A=A,At=At,yw=yw)
H0=Q[0][1]
def solve(f,nota=None,st=None):
  G=[None]*NB;T=[None]*NB
  def put(n,g,t=None):i=ix(n);G[i]=g;p=par[i];T[i]=(T[p]+G[p]@REL[i]) if t is None else np.asarray(t,float)
  h=f['hips'];put('Hips',h[1],np.array([0,H0,0])+h[0]);put('Chest',f['chest']);put('Neck',mix(f['chest'],f['head'],.45));put('Head',f['head']);put('Jaw',f['head']@rx(f.get('boca',0)*D))
  for s in('Left','Right'):
    sg=1 if s=='Left' else -1
    # pierna
    a,b,c=[ix(s+k) for k in('UpLeg','Leg','Foot')];T[a]=T[0]+G[0]@REL[a];ft=f['feet'][s];d=ft['p']-T[a];L=np.linalg.norm(d);l1,l2=np.linalg.norm(REL[b]),np.linalg.norm(REL[c]);lim=(l1+l2)*.997
    if L>lim:
      if nota is not None and f.get('mide',1):nota[s+'Pie']=max(nota.get(s+'Pie',0),L-lim)
      d=d*lim/L;L=lim
    uu=d/L;hx=mix(G[0],ry(ft['yw']*D),.6)[:,0]+np.array([0,0,-sg*f.get('abre',.16)]);pole=np.cross(hx,uu)*1.;pole=un(pole-uu*(pole@uu));pole*=1 if pole@(ry(ft['yw']*D)[:,2]+[0,.3,0])>0 else -1
    ca=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1);mid=T[a]+uu*l1*ca+pole*l1*np.sqrt(1-ca*ca);w_=T[a]+d;hz=np.cross(uu,pole);rh=np.cross([0,-1.,0],[0,0,1.])
    G[a]=bis(mid-T[a],hz)@bis(REL[b],rh).T;T[b]=mid;G[b]=bis(w_-mid,hz)@bis(REL[c],rh).T;T[c]=w_;G[c]=ft['A'];put(s+'Toe',ft['At'])
    # brazo: mano respecto al hombro, en el marco del pecho (o en el mundo)
    a,b,c=[ix(s+k) for k in('Arm','ForeArm','Hand')];Gc=G[ix('Chest')];T[a]=T[ix('Chest')]+Gc@(REL[a]+np.array(f.get('hombro',{}).get(s,(0,0,0))));m=f['hands'][s]
    tg=np.array(m['w'],float) if 'w' in m else T[a]+Gc@np.array(m['p'],float);d=tg-T[a];L=np.linalg.norm(d);l1,l2=np.linalg.norm(REL[b]),np.linalg.norm(REL[c]);l_=np.clip(L,.30,(l1+l2)*.985);d=d*l_/L;L=l_;uu=d/L
    pole=Gc@np.array(m.get('codo',(sg*.5,-.6,-.7)),float);pole=un(pole-uu*(pole@uu));ca=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1);mid=T[a]+uu*l1*ca+pole*l1*np.sqrt(1-ca*ca);w_=T[a]+d;hz=np.cross(uu,pole)
    b1=REL[b];b2=REL[c];rh=np.cross(b1,b2);rh=rh if np.linalg.norm(rh)>1e-3 else np.array([1.,0,0]);
    fa=un(w_-mid);G[a]=bis(mid-T[a],hz)@bis(b1,-rh).T;Fo=bis(fa,hz)@bis(b2,-rh).T;T[b]=mid
    H=m['R']
    if s=='Left':   # el antebrazo va siempre por detrás del escudo, con el puño en el hueco del umbo
      n=H@N0;q=fa@n;q1=np.clip(q,.05 if f.get('telaLocal') else .38,.55);n1=un(n-fa*q)*np.sqrt(1-q1*q1)+fa*q1;H=Ro.from_rotvec(un(np.cross(n,n1)+1e-9)*np.arccos(np.clip(n@n1,-1,1))).as_matrix()@H;ES=H
    rel=Ro.from_matrix(Fo.T@H@NEU[s].T).as_quat();ax=un(b2);tw=2*np.arctan2(rel[:3]@ax,rel[3]);ct=(st or {}).get(s,0);tw=(tw-ct+np.pi)%(2*np.pi)-np.pi+ct
    if s=='Right':   # el puño se cierra sobre el asta: gira libre alrededor de ella y la muñeca solo cede lo justo
      u=H@U0;a0=Fo@U0;pa=a0-fa*(a0@fa);pu=u-fa*(u@fa);tw=np.arctan2(np.cross(pa,pu)@fa,pa@pu);tw=(tw-ct+np.pi)%(2*np.pi)-np.pi+ct
    if 'tw' in f:tw=f['tw'][s]
    if nota is not None:nota[s+'Giro']=max(nota.get(s+'Giro',0),abs(tw)/D)
    if st is not None:st[s]=tw
    Fo=Fo@Ro.from_rotvec(ax*tw).as_matrix();G[a]=G[a]@Ro.from_rotvec(un(b1)*np.clip(tw*.25,-.6,.6)).as_matrix()
    G[b]=Fo;d0=Gc@un(b1);d1=un(mid-T[a]);put(s+'Hom',Ro.from_rotvec(un(np.cross(d0,d1)+1e-9)*np.arccos(np.clip(d0@d1,-1,1))).as_matrix()@Gc)
    if s=='Right':a0=Fo@U0;H=Ro.from_rotvec(un(np.cross(a0,u)+1e-9)*np.arccos(np.clip(a0@u,-1,1))).as_matrix()@Fo
    r=Ro.from_matrix(Fo.T@H@NEU[s].T).as_rotvec();an=np.linalg.norm(r);mx=m.get('mx',55 if s=='Right' else 45)*D
    if nota is not None:nota[s+'Muñeca']=max(nota.get(s+'Muñeca',0),an/D)
    if an>mx:r=r*mx/an
    if s=='Left':sale=.075*np.clip((an-mx)/(50*D),0,1)
    T[c]=w_;G[c]=Fo@Ro.from_rotvec(r).as_matrix()@NEU[s]
  put('Escudo',ES);T[ix('Escudo')]=T[ix('LeftHand')]+ES@N0*sale;put('Hacha',f['hands']['Right'].get('E',f['hands']['Right']['R']))
  tl=f.get('tela',{});g0=G[0]
  for k in FALDA:
    a1,b1,a2=tl.get(k,(0,0,0));base=ry(0) if f.get('telaLocal') else ry(np.arctan2(g0[0,2],g0[2,2]))
    put(f'Falda_{k}1',base@rx(-a1*D)@rz(b1*D));put(f'Falda_{k}2',base@rx(-a2*D)@rz(b1*D))
  return np.array(G),np.array(T)
def skin(G,T):
  t=T-np.einsum('bij,bj->bi',G,Q);r=0
  for k in range(4):q=js[:,k];r=r+ws[:,k,None]*(np.einsum('vij,vj->vi',G[q],XV)+t[q])
  return r
def curva(t,k):return Pc([a[0] for a in k],np.array([a[1] for a in k],float))(np.clip(t,k[0][0],k[-1][0]))
def rcurva(t,k):   # giros clave con interpolación esférica suave
  ts=[a[0] for a in k];i=int(np.clip(np.searchsorted(ts,t,side='right')-1,0,len(k)-2));s=np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1)
  # catmull-rom en espacio tangente: velocidad continua en las claves
  V_=[np.zeros(3)]
  A=k[i][1];lg=lambda M:Ro.from_matrix(A.T@M).as_rotvec();b=lg(k[i+1][1]);h=ts[i+1]-ts[i]
  a0=lg(k[i-1][1]) if i>0 else None;c0=lg(k[i+2][1]) if i+2<len(k) else None
  def lim(m,x,y_):return np.where(x*y_>0,np.sign(x)*np.minimum(np.abs(m),2.5*np.minimum(np.abs(x),np.abs(y_))),0)
  m0=lim((b-a0)/(ts[i+1]-ts[i-1]),-a0/(ts[i]-ts[i-1]),b/h) if a0 is not None else np.zeros(3)
  m1=lim(c0/(ts[i+2]-ts[i]),b/h,(c0-b)/(ts[i+2]-ts[i+1])) if c0 is not None else np.zeros(3)
  v=(s**3-2*s*s+s)*h*m0+(3*s*s-2*s**3)*b+(s**3-s*s)*h*m1;return A@Ro.from_rotvec(v).as_matrix()
S=lambda ph,k=1,o_=0:np.sin(2*np.pi*(k*ph+o_))
def bump(t,a,b,c,d):return ss(a,b,t)*(1-ss(c,d,t))
def telas(fr,dt,loop,viento=0,k=95,c=9):
  """faldones: péndulo con inercia. Los de delante no dejan pasar el muslo que avanza; los de detrás, la pierna que se queda"""
  n=len(fr);GT=[solve(f) for f in fr];hp=np.array([t[0] for _,t in GT]);yaw=np.array([np.arctan2(g[0][0,2],g[0][2,2]) for g,_ in GT])
  def ang(t,yw,a,b):v=t[ix(b)]-t[ix(a)];return np.arctan2(v@ry(yw)[:,2],-v[1])/D
  mu=np.array([[ang(t,yw,s+'UpLeg',s+'Leg') for s in('Left','Right')] for (g,t),yw in zip(GT,yaw)]);es=np.array([[ang(t,yw,s+'Leg',s+'Foot') for s in('Left','Right')] for (g,t),yw in zip(GT,yaw)])
  if loop:ac=(np.roll(hp,-1,0)-2*hp+np.roll(hp,1,0))/dt**2
  else:ac=np.gradient(np.gradient(hp,dt,axis=0),dt,axis=0)
  ac=np.clip(ac,-20,20);st={q:np.zeros((3,2)) for q in FALDA};sub=4;h=dt/sub
  def tope(s_,j,v,mayor):
    if (s_[j,0]<v) if mayor else (s_[j,0]>v):s_[j,0]=v;s_[j,1]=max(s_[j,1],0) if mayor else min(s_[j,1],0)
  for ci in range(6 if loop else 1):
    for i in range(n):
      tl={};R_=ry(yaw[i]);az=ac[i]@R_[:,2];axx=ac[i]@R_[:,0];pt=np.arcsin(np.clip(-GT[i][0][0][1,2],-1,1))/D
      for q_ in FALDA:
        s_=st[q_];l=0 if q_[0]=='L' else 1;m,e=(mu[i].max(),es[i][mu[i].argmax()]) if q_=='F' else (mu[i,l],es[i,l])
        for _ in range(sub):
          for j,(tg,dr) in enumerate(((-viento-pt*.3,-az*22),(0,-axx*10),(-viento*1.5,-az*34))):
            kk=k/(1 if j<2 else 1.8);s_[j,1]+=(kk*(tg-s_[j,0])+dr*4-c/(1 if j<2 else 1.3)*s_[j,1])*h;s_[j,0]+=s_[j,1]*h
          if q_=='F' or q_[1]=='D':tope(s_,0,m*(.92 if q_=='F' else 1.)+(0 if m>0 else -2),True);tope(s_,2,min(e,m)*.9+2 if e>0 else e*.35-4,True)
          else:tope(s_,0,min(4.,m*1.+3),False);tope(s_,2,min(7.,e*.62+6),False)
        s_[:,0]=np.clip(s_[:,0],-75,75);tl[q_]=(s_[0,0],s_[1,0],s_[2,0])
      fr[i]['tela']=tl
  return fr
def lazo(T,fn,**k):
  n=round(T*(60 if T<.6 else 30));fr=[fn(i/n) for i in range(n)];telas(fr,T/n,True,**k);return T,fr+[fr[0]]
def una(T,fn,fps=60,tela=True,**k):
  n=round(T*fps);fr=[fn(i*T/n) for i in range(n+1)]
  if tela:telas(fr,T/n,False,**k)
  return T,fr
V=dict(Walk=1.55,Run=3.1);CL={};XL,XR=.23,-.23;K=1.42;k_=lambda *v:np.array(v,float)*K
# guardia: agazapado tras el escudo, el hacha baja y lista; respira hondo, como quien ya ha peleado
GL=dict(L=(.25,.16,14),R=(-.27,-.18,-34))
def guardia(br=0,wx=0,mira=0,hom=0):
  return dict(hips=(np.array([.018*wx,-.075-.008*br,-.01]),R(4,-12+wx,wx*1.4)),chest=R(10-br*1.6,-13+wx*1.4+mira*.12,wx*1.0+hom*2),head=R(1+br*1.2,1+mira,hom*4),boca=2+3*max(0,br),
   feet=dict(Left=pie('Left',*GL['L'][:2],yw=GL['L'][2]),Right=pie('Right',*GL['R'][:2],yw=GL['R'][2])),hombro=dict(Left=(0,.012*br,0),Right=(0,.012*br+.02*hom,0)),
   hands=dict(Left=dict(p=(.12,-.46+.014*br,.40),codo=(.9,-.6,-.35),R=escudo((.42,-.04+.02*br,.92),(-.05,1,0))),
              Right=dict(p=(-.24,-.60+.014*br,.20),codo=(-.8,-.2,-.7),R=hacha((-.12+.02*wx,.42+.03*br,.88),(0,-.88,.42)))))
def idle(ph):t=ph*4.8;return guardia(S(ph,2),S(ph,1),20*bump(t,.7,1.1,1.8,2.3)-24*bump(t,2.9,3.3,4.0,4.5),bump(t,2.2,2.6,2.8,3.3))
CL['Idle']=lazo(4.8,idle)
def zancada(s,ph,d,Ls,x,z0,lift,push,yw,talon):
  ph%=1
  if ph<d:
    q_=ph/d;z_=z0+Ls*(.5-q_);p=talon*(1-ss(0,.16,q_))+push*ss(.60,1,q_)
    return pie(s,x,z_,0,p,yw)
  q_=(ph-d)/(1-d);k=Ls*(1-d)/d;a,b=z0-Ls/2,z0+Ls/2;h00=2*q_**3-3*q_*q_+1;zz=a*h00+b*(1-h00)-k*.5*(q_**3-2*q_*q_+q_)-k*.5*(q_**3-q_*q_)
  p=push*(1-ss(0,.45,q_))+push*.35*np.sin(np.pi*min(1,q_*1.6))*(q_<.625)+talon*ss(.55,.95,q_);return pie(s,x,zz,lift*np.sin(np.pi*q_**.8)**1.3,p,yw)
def walk(ph):
  # andar de bruto: la cadera cae a plomo sobre cada pierna y los hombros van en contra
  T,d=1.18,.62;Ls=V['Walk']*T*d;y_=S(ph,1,.25);sup=S(ph,1,-.06)
  return dict(hips=(np.array([.050*sup,-.085-.024*np.cos(4*np.pi*(ph-.06)),0]),R(5,-8*y_,-4.5*S(ph,1,.02))),chest=R(11+2*S(ph,2,.1),8*y_-3,3.2*S(ph,1,.02)),head=R(2-1.6*S(ph,2,.1),2*y_,-1.5*S(ph,1,.02)),boca=2,
   feet=dict(Left=zancada('Left',ph,d,Ls,XL*.90,.0,.11,38,9,-17),Right=zancada('Right',ph+.5,d,Ls,XR*.90,.0,.11,38,-11,-17)),
   hands=dict(Left=dict(p=(.15,-.50+.016*S(ph,2,.2),.36-.06*y_),codo=(.9,-.6,-.4),R=escudo((.55,-.05+.04*S(ph,2,.2),.84),(-.05,1,.04*S(ph,1)))),
     Right=dict(p=(-.24,-.70+.02*S(ph,2,.3),.06+.22*S(ph,1,.17)),codo=(-.6,-.1,-.9),R=hacha((-.12,.30+.15*S(ph,1,.12),.94),(0,-.94,.3)))))
CL['Walk']=lazo(1.18,walk,viento=2)
def carrera(s,ph,d,Ls,x,yw):
  ph%=1;zc=-.10
  if ph<d:q_=ph/d;return pie(s,x,zc+Ls*(.5-q_),0,-8*(1-ss(0,.22,q_))+42*ss(.50,1,q_)**1.2,yw)
  q_=(ph-d)/(1-d);a,b=zc-Ls/2,zc+Ls/2;k=Ls*(1-d)/d
  zz=curva(q_,[(0,a),(.03,a-.03*k),(.17,a-.16),(.38,a+.02),(.58,.10),(.78,b+.15),(.88,b+.16),(.97,b+.03*k),(1,b)])
  h=curva(q_,[(0,0),(.03,.02),(.17,.18),(.38,.32),(.58,.27),(.78,.17),(.88,.10),(1,0)]);p=curva(q_,[(0,42),(.17,62),(.38,62),(.58,28),(.78,0),(.90,-14),(1,-8)]);return pie(s,x,zz,h,p,yw)
def run(ph):
  # carga detrás del escudo, con todo el peso delante
  T,d=.70,.42;Ls=V['Run']*T*d;y_=S(ph,1,.27);b=np.cos(4*np.pi*(ph-.19));a=.5+.5*y_;c_=1-a;A=(22+44*a)*D
  return dict(hips=(np.array([.035*S(ph),-.095-.042*b,0]),R(12,-10*y_,-4*S(ph))),chest=R(21-3*b,11*y_-6,3*S(ph)),head=R(-4+2*b,3*y_,0),boca=8,
   feet=dict(Left=carrera('Left',ph,d,Ls,XL*.75,4),Right=carrera('Right',ph+.5,d,Ls,XR*.75,-6)),
   hands=dict(Left=dict(p=(.02,-.36+.03*c_,.42+.10*c_),codo=(.9,-.6,-.4),R=escudo((.32,.06,.95),(-.12,1,.06*y_))),
     Right=dict(p=(-.26+.05*a,-.62+.16*a,-.14+.52*a),codo=(-.6,-.2,-1),R=hacha((-.16,np.sin(A),np.cos(A)),(0,-np.cos(A),np.sin(A))))))
CL['Run']=lazo(.70,run,viento=12)
g0=guardia();mR=g0['hands']['Right'];mL=g0['hands']['Left'];HR0=g0['hips'][1];H0_=g0['hips'][0];CH0,HD0=g0['chest'],g0['head'];pl,pr=np.array(mL['p']),np.array(mR['p'])
FEET=lambda L={},R_={}:dict(Left=pie('Left',**{**dict(x=.25,zv=.16,yw=14),**L}),Right=pie('Right',**{**dict(x=-.27,zv=-.18,yw=-34),**R_}))
arco=lambda t,a,b:np.sin(np.pi*np.clip((t-a)/(b-a),0,1))
def attack(t):
  """tajo de arriba abajo con todo el cuerpo: carga larga, paso con la derecha y golpe a 1,15 s"""
  c=lambda *k:curva(t,k)
  hp=c((0,H0_),(.45,(-.05,-.10,-.12)),(.85,(-.06,-.075,-.17)),(1.05,(0,-.12,.12)),(1.18,(.03,-.26,.24)),(1.50,(.03,-.26,.23)),(2.0,(0,-.13,.08)),(2.51,H0_))
  hr=rcurva(t,[(0,HR0),(.48,R(0,-32,-3)),(.88,R(-4,-42,-4)),(1.06,R(6,-4,1)),(1.20,R(15,26,3)),(1.52,R(14,27,3)),(2.05,R(6,2,0)),(2.51,HR0)])
  ch=rcurva(t,[(0,CH0),(.45,R(-3,-44,-6)),(.88,R(-15,-60,-10)),(1.03,R(2,-20,-2)),(1.17,R(34,30,7)),(1.32,R(42,46,8)),(1.55,R(38,44,7)),(2.05,R(17,8,1)),(2.51,CH0)])
  hd=rcurva(t,[(0,HD0),(.45,R(0,0,4)),(.88,R(-3,0,6)),(1.12,R(12,4,-3)),(1.5,R(8,6,-2)),(2.1,R(4,2,0)),(2.51,HD0)])
  zR=c((0,-.18),(.80,-.18),(1.10,.52),(1.78,.52),(2.14,-.18),(2.51,-.18));hR=.17*arco(t,.80,1.10)+.08*arco(t,1.78,2.14)
  hand=c((0,pr),(.30,(-.36,-.22,.12)),(.60,(-.36,.26,-.04)),(.88,(-.27,.40,-.16)),(1.0,(-.20,.50,.24)),(1.08,(-.02,.28,.66)),(1.16,(.16,-.28,.72)),(1.28,(.38,-.58,.42)),(1.52,(.38,-.57,.40)),(2.02,(-.02,-.58,.38)),(2.51,pr))
  cod=c((0,(-.8,-.2,-.7)),(.6,(-1,-.1,-.4)),(.9,(-1,.1,-.2)),(1.16,(-.9,-.5,.0)),(1.5,(-.9,-.4,-.1)),(2.51,(-.8,-.2,-.7)))
  axe=rcurva(t,[(0,mR['R']),(.32,hacha((-.30,.92,.25),(.1,-.2,.95))),(.62,hacha((-.12,.75,-.66),(.1,.66,.75))),(.90,hacha((.05,.30,-.95),(.10,.95,.3))),(1.01,hacha((-.15,.95,-.12),(.25,.12,.95))),(1.08,hacha((-.08,.62,.78),(.25,-.78,.6))),(1.16,hacha((.10,-.16,.98),(.35,-.92,-.18))),(1.28,hacha((.48,-.42,.77),(.25,-.75,-.6))),(1.54,hacha((.48,-.42,.77),(.25,-.75,-.6))),(2.05,hacha((.05,.25,.95),(.1,-.95,.25))),(2.51,mR['R'])])
  lh=c((0,pl),(.45,(-.02,-.18,.60)),(.88,(-.02,-.12,.62)),(1.14,(.18,-.50,.32)),(1.32,(.24,-.58,.16)),(1.55,(.24,-.58,.16)),(2.1,(.12,-.44,.42)),(2.51,pl))
  sh=rcurva(t,[(0,mL['R']),(.48,escudo((.05,.03,1),(-.12,1,0))),(.88,escudo((.02,.08,1),(-.12,1,0))),(1.18,escudo((.86,.0,.5),(-.1,1,.1))),(1.54,escudo((.86,0,.5),(-.1,1,.1))),(2.1,escudo((.45,0,.9))),(2.51,mL['R'])])
  return dict(hips=(hp,hr),chest=ch,head=hd,boca=c((0,2),(.8,6),(1.06,26),(1.3,30),(1.6,10),(2.51,2)),feet=FEET(dict(p=c((0,0),(.90,0),(1.14,24),(1.30,32),(1.55,30),(1.95,4),(2.15,0),(2.51,0))),dict(x=c((0,-.27),(.8,-.27),(1.1,-.22),(1.78,-.22),(2.14,-.27),(2.51,-.27)),zv=zR,h=hR,p=12*bump(t,.72,.82,.86,.98)-14*bump(t,.94,1.04,1.06,1.12)+14*bump(t,1.70,1.80,1.86,2.02),yw=c((0,-34),(.8,-34),(1.1,-8),(1.78,-8),(2.14,-34),(2.51,-34)))),
   hands=dict(Left=dict(p=lh,codo=(.7,-.8,-.4),R=sh),Right=dict(p=hand,codo=cod,R=axe)))
CL['Attack']=una(2.51,attack)
def salto(t):
  """se agacha, salta y cae partiendo en dos: el hacha llega con los pies, a 0,83 s"""
  c=lambda *k:curva(t,k);al=.50*np.clip(1-((t-.62)/.20)**2,0,1);a1=ss(.40,.80,t)*(1-ss(1.28,1.66,t));ava=.45*a1
  hp=c((0,H0_),(.30,(0,-.30,-.05)),(.44,(0,-.02,.02)),(.62,(0,0,.0)),(.80,(0,-.10,.02)),(.92,(.02,-.36,.06)),(1.15,(.02,-.33,.05)),(1.5,(0,-.12,.02)),(1.85,H0_))+[0,al,ava]
  hr=rcurva(t,[(0,HR0),(.30,R(14,-14,0)),(.60,R(-6,-10,0)),(.86,R(16,4,0)),(1.15,R(14,4,0)),(1.85,HR0)]);ch=rcurva(t,[(0,CH0),(.30,R(30,-14,0)),(.60,R(-20,-20,-4)),(.74,R(-10,-10,-2)),(.86,R(40,12,2)),(1.0,R(48,14,2)),(1.2,R(42,12,2)),(1.85,CH0)])
  hd=rcurva(t,[(0,HD0),(.30,R(-10,0,0)),(.62,R(2,0,0)),(.88,R(10,2,0)),(1.2,R(6,2,0)),(1.85,HD0)]);enc=.24*bump(t,.46,.60,.66,.80);pn=52*bump(t,.34,.46,.58,.78)
  hand=c((0,pr),(.28,(-.30,-.56,-.10)),(.50,(-.24,.34,.10)),(.66,(-.14,.52,-.06)),(.76,(-.08,.44,.42)),(.84,(.02,-.10,.76)),(.95,(.08,-.46,.58)),(1.2,(.08,-.46,.56)),(1.55,(-.14,-.58,.36)),(1.85,pr))
  axe=rcurva(t,[(0,mR['R']),(.28,hacha((-.20,.10,.97),(0,-1,.1))),(.50,hacha((-.10,.95,.10),(0,-.1,.95))),(.66,hacha((.0,.35,-.94),(0,.94,.35))),(.76,hacha((0,.90,.43),(0,-.43,.9))),(.84,hacha((.03,-.05,1),(0,-1,-.05))),(.95,hacha((.05,-.36,.93),(0,-.93,-.36))),(1.2,hacha((.05,-.36,.93),(0,-.93,-.36))),(1.55,hacha((-.05,.25,.95),(0,-.95,.25))),(1.85,mR['R'])])
  zb=lambda z:z+ava;ret=lambda a,b:.09*arco(t,a,b)
  aL=.45*(ss(.44,.80,t)-ss(1.24,1.46,t));aR=.45*(ss(.44,.80,t)-ss(1.42,1.66,t))
  return dict(hips=(hp,hr),chest=ch,head=hd,boca=c((0,2),(.4,8),(.75,30),(1.0,30),(1.4,6),(1.85,2)),feet=FEET(dict(zv=.16+aL,h=al+enc+ret(1.24,1.46),p=pn),dict(zv=-.18+.10*bump(t,.5,.8,1.3,1.6)+aR,h=al+enc*1.1+ret(1.42,1.66),p=pn)),
   hands=dict(Left=dict(p=c((0,pl),(.30,(.20,-.52,.10)),(.62,(.36,-.05,.36)),(.88,(.34,-.40,.10)),(1.2,(.30,-.44,.14)),(1.85,pl)),codo=(.9,-.5,-.5),R=rcurva(t,[(0,mL['R']),(.30,escudo((.7,0,.7))),(.62,escudo((.75,.25,.6))),(.9,escudo((.85,.1,.5))),(1.2,escudo((.85,.1,.5))),(1.85,mL['R'])])),
     Right=dict(p=hand,codo=c((0,(-.8,-.2,-.7)),(.6,(-1,.1,-.2)),(.85,(-.9,-.4,.0)),(1.85,(-.8,-.2,-.7))),R=axe)))
CL['JumpBite']=una(1.85,salto)
def combo(t):
  """escudazo a 0,55 s y revés de hacha a la altura del pecho a 1,05 s"""
  c=lambda *k:curva(t,k)
  hp=c((0,H0_),(.32,(-.05,-.12,-.14)),(.55,(.02,-.13,.22)),(.80,(-.02,-.12,.16)),(1.05,(.02,-.16,.24)),(1.35,(.02,-.15,.22)),(1.8,(0,-.10,.06)),(2.3,H0_))
  hr=rcurva(t,[(0,HR0),(.32,R(2,14,0)),(.55,R(8,-34,0)),(.80,R(4,-40,-2)),(1.05,R(8,10,1)),(1.30,R(7,26,2)),(1.8,R(5,2,0)),(2.3,HR0)])
  ch=rcurva(t,[(0,CH0),(.32,R(6,26,3)),(.55,R(18,-44,-3)),(.80,R(4,-62,-6)),(1.05,R(16,22,3)),(1.22,R(20,54,5)),(1.4,R(19,52,5)),(1.85,R(12,4,0)),(2.3,CH0)])
  hd=rcurva(t,[(0,HD0),(.32,R(0,-6,0)),(.55,R(4,2,0)),(.8,R(0,2,3)),(1.1,R(6,2,0)),(1.4,R(4,6,0)),(2.3,HD0)]);zL=c((0,.16),(.32,.16),(.54,.56),(1.45,.56),(1.78,.16),(2.3,.16))
  hand=c((0,pr),(.32,(-.22,-.60,.10)),(.55,(-.40,-.36,-.10)),(.80,(-.46,-.06,.02)),(.95,(-.48,-.04,.40)),(1.05,(-.12,-.08,.76)),(1.16,(.30,-.12,.66)),(1.35,(.36,-.18,.56)),(1.8,(-.02,-.56,.40)),(2.3,pr))
  axe=rcurva(t,[(0,mR['R']),(.32,hacha((-.2,.5,.85),(0,-.85,.5))),(.58,hacha((-.45,.80,-.35),(.6,.55,.4))),(.80,hacha((-.62,.40,-.68),(.75,0,-.65))),(.95,hacha((-.92,.14,.36),(.36,0,.93))),(1.05,hacha((.02,.02,1),(1,0,0))),(1.16,hacha((.80,.0,.60),(.6,0,-.8))),(1.35,hacha((.90,.05,.42),(.4,0,-.9))),(1.8,hacha((.05,.45,.88),(.1,-.88,.45))),(2.3,mR['R'])])
  lh=c((0,pl),(.32,(.16,-.24,.14)),(.46,(.06,-.20,.52)),(.56,(-.06,-.16,.80)),(.70,(-.02,-.20,.70)),(1.05,(.26,-.44,.24)),(1.35,(.30,-.46,.14)),(1.85,(.14,-.46,.38)),(2.3,pl))
  sh=rcurva(t,[(0,mL['R']),(.32,escudo((.35,.0,.94))),(.56,escudo((.62,.05,.78),(-.05,1,0))),(.72,escudo((.6,.0,.8))),(1.05,escudo((.85,0,.5))),(1.35,escudo((.86,0,.5))),(2.3,mL['R'])])
  return dict(hips=(hp,hr),chest=ch,head=hd,boca=c((0,2),(.5,20),(.75,8),(1.02,28),(1.3,24),(1.7,4),(2.3,2)),feet=FEET(dict(zv=zL,h=.13*arco(t,.32,.54)+.07*arco(t,1.45,1.78),p=-15*bump(t,.38,.48,.50,.57)),dict(p=c((0,0),(.36,0),(.56,24),(1.05,28),(1.25,40),(1.45,26),(1.7,0),(2.3,0)),yw=-34+16*bump(t,.9,1.2,1.4,1.7))),
   hands=dict(Left=dict(p=lh,codo=(.9,-.4,-.4),R=sh),Right=dict(p=hand,codo=c((0,(-.8,-.2,-.7)),(.8,(-.9,-.2,-.5)),(1.1,(-.8,-.6,-.1)),(2.3,(-.8,-.2,-.7))),R=axe)))
CL['StunCombo']=una(2.3,combo)
def gira(f,a):
  A=ry(a*D);f['hips']=(A@f['hips'][0],A@f['hips'][1]);f['chest']=A@f['chest'];f['head']=A@f['head']
  for k in('Left','Right'):
    q=f['feet'][k];q['p']=A@q['p'];q['A']=A@q['A'];q['At']=A@q['At'];q['yw']+=a;f['hands'][k]['R']=A@f['hands'][k]['R']
  return f
def torbellino(t):
  """una vuelta entera con el hacha extendida: se enrosca, gira entre 0,45 y 1,15 s y frena"""
  c=lambda *k:curva(t,k);e=bump(t,.34,.55,1.05,1.40);a=360*c((0,0),(.42,0),(.50,.05),(1.10,.93),(1.25,1),(1.7,1));u=np.clip((t-.45)/.7,0,1)
  axe=rcurva(t,[(0,mR['R']),(.36,hacha((-.70,.25,-.66),(.66,0,-.7))),(.52,hacha((-.92,.08,-.38),(.38,0,-.92))),(1.05,hacha((-.92,.06,-.38),(.38,0,-.92))),(1.30,hacha((-.45,.30,.84),(0,-.94,.3))),(1.7,mR['R'])])
  f=dict(hips=(c((0,H0_),(.36,(-.03,-.17,-.03)),(.55,(0,-.14,0)),(1.05,(0,-.14,0)),(1.25,(0,-.17,.02)),(1.7,H0_)),rcurva(t,[(0,HR0),(.36,R(6,-30,-2)),(.58,R(4,-8,3)),(1.05,R(4,-6,3)),(1.24,R(7,6,0)),(1.7,HR0)])),
   chest=rcurva(t,[(0,CH0),(.38,R(12,-58,-4)),(.60,R(9,-14,7)),(1.05,R(9,-6,7)),(1.26,R(18,16,2)),(1.7,CH0)]),head=rcurva(t,[(0,HD0),(.38,R(2,6,0)),(.62,R(2,24,0)),(1.0,R(2,18,0)),(1.7,HD0)]),boca=c((0,2),(.45,18),(.7,28),(1.1,24),(1.4,6),(1.7,2)),
   feet=FEET(dict(x=.25+.05*e,zv=.16*(1-.6*e),h=.11*abs(np.sin(2*np.pi*u))*(u<1),p=16*e),dict(x=-.27-.05*e,zv=-.18*(1-.6*e),h=.11*abs(np.cos(2*np.pi*u))*bump(u,0,.12,.88,1),p=16*e)),
   hands=dict(Left=dict(p=c((0,pl),(.36,(.0,-.28,.52)),(.60,(.44,-.26,.24)),(1.05,(.44,-.26,.24)),(1.7,pl)),codo=(.8,-.6,-.5),R=rcurva(t,[(0,mL['R']),(.36,escudo((.2,0,1))),(.6,escudo((.95,.05,.3))),(1.05,escudo((.95,.05,.3))),(1.7,mL['R'])])),
     Right=dict(p=c((0,pr),(.36,(-.44,-.30,-.08)),(.55,(-.66,-.18,.14)),(1.05,(-.68,-.18,.18)),(1.30,(-.36,-.50,.36)),(1.7,pr)),codo=(-.5,-.4,-.8),R=axe)))
  return gira(f,a)
CL['Whirlwind']=una(1.7,torbellino,fps=80)
def grito(t):
  """grito de la Horda: se encoge, alza el hacha y pisa el suelo a 1,05 s (42 %), y ruge con el hacha en alto"""
  c=lambda *k:curva(t,k);tb=np.sin(t*62)*bump(t,1.05,1.15,1.7,1.95);pi_=ss(.68,.88,t)-ss(.96,1.05,t)
  hp=c((0,H0_),(.45,(0,-.24,-.03)),(.80,(-.09,-.05,-.03)),(.95,(-.09,-.03,-.02)),(1.06,(0,-.17,.03)),(1.25,(0,-.13,.02)),(1.8,(0,-.11,.02)),(2.5,H0_))
  hr=rcurva(t,[(0,HR0),(.45,R(12,-14,0)),(.85,R(-6,-8,4)),(1.06,R(3,-4,0)),(1.8,R(1,-4,0)),(2.5,HR0)])
  ch=rcurva(t,[(0,CH0),(.45,R(34,-18,0)),(.82,R(-6,-14,-6)),(1.0,R(-14,-8,-5)),(1.08,R(-4,-5,-2)),(1.28,R(-17,-4,-2)),(1.75,R(-15,-4,-2)),(2.5,CH0)])@rx(tb*.8*D)
  hd=rcurva(t,[(0,HD0),(.45,R(10,0,0)),(.9,R(-4,0,0)),(1.08,R(4,0,0)),(1.28,R(-16,0,0)),(1.75,R(-14,0,0)),(2.5,HD0)])@rz(tb*1.5*D)
  hand=c((0,pr),(.45,(-.12,-.66,.30)),(.70,(-.44,-.14,.30)),(.92,(-.24,.62,.10)),(1.06,(-.22,.60,.12)),(1.25,(-.22,.70,.06)),(1.75,(-.22,.69,.07)),(2.1,(-.38,-.10,.30)),(2.5,pr))+[tb*.006,0,tb*.006]
  axe=rcurva(t,[(0,mR['R']),(.45,hacha((-.15,-.05,1),(0,-1,-.05))),(.70,hacha((-.45,.70,.55),(0,-.6,.75))),(.92,hacha((-.10,.99,-.05),(0,.05,.99))),(1.25,hacha((-.12,.98,.0),(0,0,1))),(1.75,hacha((-.12,.98,.0),(0,0,1))),(2.1,hacha((-.25,.80,.55),(0,-.55,.8))),(2.5,mR['R'])])
  return dict(hips=(hp,hr),chest=ch,head=hd,boca=c((0,2),(.45,2),(.98,14),(1.12,40),(1.75,38),(2.05,8),(2.5,2))+tb*2,
   feet=FEET(dict(zv=c((0,.16),(.68,.16),(.88,.26),(1.05,.24),(1.95,.24),(2.25,.16),(2.5,.16)),h=.34*pi_+.05*arco(t,1.95,2.25),p=22*bump(t,.62,.74,.80,.94))),
   hands=dict(Left=dict(p=c((0,pl),(.45,(.0,-.52,.44)),(.90,(.36,-.36,.30)),(1.08,(.44,-.52,.12)),(1.28,(.52,-.40,.10)),(1.75,(.52,-.40,.10)),(2.5,pl)),codo=(.9,-.3,-.5),R=rcurva(t,[(0,mL['R']),(.45,escudo((.15,-.2,.97))),(.9,escudo((.7,0,.7))),(1.28,escudo((.90,.12,.42))),(1.75,escudo((.90,.12,.42))),(2.5,mL['R'])])),
     Right=dict(p=hand,codo=c((0,(-.8,-.2,-.7)),(.7,(-1,-.3,-.2)),(1.2,(-1,-.2,.0)),(1.8,(-1,-.2,.0)),(2.5,(-.8,-.2,-.7))),R=axe)))
CL['SpecialSkill']=una(2.5,grito)
def hit(t):
  # apenas cede: gruñe, le gira el tronco y vuelve a plantarse tras el escudo
  c=lambda *k:curva(t,k)
  return dict(hips=(c((0,H0_),(.09,(-.03,-.09,-.10)),(.20,(-.03,-.14,-.13)),(.42,(-.01,-.11,-.05)),(.75,H0_)),rcurva(t,[(0,HR0),(.10,R(-3,-22,-3)),(.24,R(4,-19,-2)),(.75,HR0)])),
   chest=rcurva(t,[(0,CH0),(.08,R(-10,-34,-7)),(.18,R(0,-30,-5)),(.36,R(18,-14,0)),(.75,CH0)]),head=rcurva(t,[(0,HD0),(.09,R(-18,-22,-10)),(.22,R(4,-12,-5)),(.40,R(6,2,0)),(.75,HD0)]),boca=c((0,2),(.09,26),(.26,18),(.5,5),(.75,2)),
   feet=FEET(dict(p=-9*bump(t,.05,.12,.18,.32)),dict(p=0)),
   hands=dict(Left=dict(p=c((0,pl),(.10,(.26,-.42,.36)),(.28,(-.02,-.26,.54)),(.46,(.02,-.32,.52)),(.75,pl)),codo=(.9,-.6,-.35),R=rcurva(t,[(0,mL['R']),(.10,escudo((.6,.2,.75),(-.3,1,0))),(.30,escudo((.12,.05,1),(-.12,1,0))),(.48,escudo((.2,.02,.98),(-.08,1,0))),(.75,mL['R'])])),
     Right=dict(p=c((0,pr),(.11,(-.42,-.52,.08)),(.28,(-.34,-.58,.10)),(.75,pr)),codo=(-.8,-.2,-.7),R=rcurva(t,[(0,mR['R']),(.12,hacha((-.42,.66,.6),(-.1,-.65,.7))),(.32,hacha((-.22,.36,.9),(0,-.93,.36))),(.75,mR['R'])]))))
CL['Hit']=una(.75,hit)
def muerte(t):
  """se le doblan las piernas, cae sentado y se desploma de espaldas; hacha y escudo quedan tendidos a los lados"""
  c=lambda *k:curva(t,k);k=ss(.42,.95,t)
  hp=c((0,H0_),(.12,(0,-.11,-.07)),(.34,(0,-.22,-.10)),(.60,(-.01,-.58,-.30)),(.78,(-.02,-.80,-.44)),(.98,(-.03,-.86,-.52)),(1.5,(-.03,-.86,-.52)))
  hr=rcurva(t,[(0,HR0),(.14,R(-3,-15,0)),(.36,R(8,-10,0)),(.62,R(-24,-6,2)),(.80,R(-52,-4,3)),(.98,R(-86,-3,2)),(1.08,R(-82,-3,2)),(1.5,R(-85,-3,2))])
  ch=rcurva(t,[(0,CH0),(.12,R(-10,-22,-4)),(.36,R(30,-10,3)),(.62,R(2,-6,4)),(.82,R(-44,-4,5)),(1.0,R(-86,-4,3)),(1.09,R(-81,-4,3)),(1.2,R(-84,-4,3)),(1.5,R(-84,-4,3))])
  hd=rcurva(t,[(0,HD0),(.10,R(-20,8,-8)),(.38,R(36,-4,4)),(.65,R(18,0,8)),(.86,R(-20,4,10)),(1.03,R(-78,10,8)),(1.12,R(-66,14,8)),(1.25,R(-72,20,8)),(1.5,R(-72,22,8))])
  f=dict(hips=(hp,hr),chest=ch,head=hd,boca=c((0,2),(.12,28),(.5,12),(.95,8),(1.05,24),(1.5,14)),telaLocal=1,mide=0,abre=.35,feet=dict(Left=pie('Left',.25+.05*ss(.4,.9,t),.16+.16*ss(.55,1.02,t),0,0,14+14*k),Right=pie('Right',-.27-.06*ss(.5,1.0,t),-.18+.60*ss(.50,.92,t),.03*arco(t,.5,.92),-30*ss(.66,1.02,t),-34-6*k)))
  f['hands']=dict(Left=dict(p=pl,codo=(.9,-.6,-.35),R=mL['R']),Right=dict(p=pr,codo=(-.8,-.2,-.7),R=mR['R']))
  for _ in range(3):
    G,T=solve(f);m=skin(G,T)[CUERPO][:,1].min();lo=-m if m<0 or t>.98 else 0;f['hips']=(f['hips'][0]+[0,lo,0],hr)
  G,T=solve(f);C=ix('Chest')
  def mano(s_,p0,p1,wfin,k0,k1):
    a=ix(s_+'Arm');h=T[a]+G[C]@curva(t,[(0,p0),(.16,p1[0]),(.42,p1[1]),(.75,p1[2]),(1.5,p1[2])]);e=ss(k0,k1,t);h=h*(1-e)+np.array(wfin)*e;h[1]=max(h[1],.10);return h
  hL=mano('Left',pl,((.20,-.42,.44),(.10,-.52,.44),(.40,-.30,.44)),(1.12,.14,-.98),.62,1.02);hR_=mano('Right',pr,((-.36,-.54,.18),(-.22,-.66,.26),(-.42,-.34,.32)),(-1.14,.12,-.86),.60,1.0)
  E=rcurva(t,[(0,mR['R']),(.18,hacha((-.4,.5,.77),(0,-.85,.5))),(.60,hacha((-.62,.45,.62),(-.5,-.7,.3))),(1.0,hacha((-.55,.0,.83),(-.83,0,-.55))),(1.5,hacha((-.55,-.02,.83),(-.83,0,-.55)))])
  f['hands']=dict(Left=dict(w=hL,mx=100,codo=c((0,(.9,-.6,-.35)),(.5,(.8,-.4,-.3)),(1,(1,-.3,.35)),(1.5,(1,-.3,.35))),R=rcurva(t,[(0,mL['R']),(.18,escudo((.5,-.1,.85),(-.2,1,0))),(.60,escudo((.85,.3,.45),(-.2,1,.1))),(1.0,escudo((.25,.97,0),(0,0,-1))),(1.12,escudo((.05,1,0),(0,0,-1))),(1.5,escudo((.08,1,0),(0,0,-1)))])),
     Right=dict(w=hR_,mx=float(c((0,75),(.45,70),(.8,40),(1.5,40))),codo=c((0,(-.8,-.2,-.7)),(.5,(-.8,-.3,-.3)),(1,(-1,-.3,.35)),(1.5,(-1,-.3,.35))),R=E,E=E))
  mu=max(np.degrees(np.arctan2(e_[2],-e_[1])) for e_ in (T[ix(s_+'Leg')]-T[ix(s_+'UpLeg')] for s_ in('Left','Right')));f['tela']={'F':(max(0,mu*.93-3),0,max(3,mu*.70*ss(.3,.8,t)))}
  return f
CUERPO=~(TELA|ESC|ARMA)&np.isin(dom,[ix(n) for n in('Hips','Chest','Head','Neck','LeftUpLeg','RightUpLeg')])&(mt<3)
CL['Death']=una(1.5,muerte,fps=40,tela=False)
out=[];
for name in ['Idle','Walk','Attack','JumpBite','Hit','Death','StunCombo','Whirlwind','SpecialSkill','Run']:
  T_,fr=CL[name];nota={};st={}
  h=[]          # el giro del antebrazo se reparte en el tiempo: sin latigazos
  for f in fr:solve(f,None,st);h.append((st['Left'],st['Right']))
  h=np.array(h);h0=h;loop=name in('Idle','Walk','Run')
  h=np.vstack([gf(h[:-1],.03*(len(fr)-1)/T_,axis=0,mode='wrap')]*1+[np.zeros((1,2))]) if loop else gf(h,.075*(len(fr)-1)/T_,axis=0,mode='nearest')
  if loop:h[-1]=h[0]
  for f,q_ in zip(fr[:-1] if loop else fr,h):f['tw']=dict(Left=q_[0],Right=q_[1])
  rot=[];pos=[];lo={k:[] for k in('cuerpo','tela','escudo','arma')};pies=[]
  if name not in('Death','Idle','Walk','Run'):   # ni el hacha ni el escudo se clavan en el suelo
    for f in fr:
      for s_,z_ in(('Left',ESC),('Right',ARMA)):
        for _ in range(6):
          G,T=solve(f);m_=skin(G,T)[z_][:,1].min()
          if m_>-.002:break
          f['hands'][s_]['p']=np.array(f['hands'][s_]['p'])+G[ix('Chest')].T@[0,-m_+.001,0]
  if name=='Death':   # brazos y armas descansan encima del suelo, no dentro
    for f in fr:
      for s_ in('Left','Right'):
        zona=(ESC if s_=='Left' else ARMA)|np.isin(dom,[ix(s_+k) for k in('Hand','ForeArm','Arm')])
        for _ in range(12):
          G,T=solve(f);m_=skin(G,T)[zona][:,1].min()
          if m_>-.003:break
          f['hands'][s_]['w'][1]+=min(-m_,.08)+.002
  for f in fr:
    G,T=solve(f,nota,st);v=skin(G,T)
    for k,m in(('cuerpo',~(TELA|ESC|ARMA)&(mt<3)),('tela',TELA),('escudo',ESC),('arma',ARMA)):lo[k].append(v[m][:,1].min())
    WR=[G[i]@BR[i] for i in range(NB)];rot.append([Ro.from_matrix(WR[i] if par[i]<0 else WR[par[i]].T@WR[i]).as_quat() for i in range(NB)]);pos.append(T[0])
    pies.append([[v[(dom==ix(s+'Foot'))][:,1].min(),T[ix(s+'Foot')][2]] for s in('Left','Right')])
  q_=np.array(rot)
  for i in range(1,len(q_)):s_=np.sign((q_[i]*q_[i-1]).sum(-1));s_[s_==0]=1;q_[i]*=s_[:,None]
  dq=2*np.arccos(np.clip(np.abs((q_[1:]*q_[:-1]).sum(-1)),0,1))/D;j=np.unravel_index(dq.argmax(),dq.shape);ts=np.linspace(0,T_,len(fr))
  print(name,T_,'min',{k:round(float(min(x)),3) for k,x in lo.items()},{k:round(float(x),3) for k,x in nota.items()},'giro',nm[j[1]],round(dq.max()/(ts[1])),'°/s en',round(ts[j[0]],2))
  out.append(dict(name=name,t=ts.tolist(),rot=q_.transpose(1,0,2).reshape(NB,-1).tolist(),pos=np.array(pos).ravel().tolist()))
json.dump(dict(nm=real,nuevos=[dict(n=r_,p=real[ix(p)],t=(BR[ix(p)].T@REL[ix(n)]).tolist(),q=Q[ix(n)].tolist(),r=Ro.from_matrix(BR[ix(p)].T@BR[ix(n)]).as_quat().tolist()) for n,(r_,p,c) in NUEVOS.items()],pesos={k:dict(J=a.ravel().tolist(),W=b.ravel().tolist()) for k,(a,b) in PESOS.items()},anims=out),open('nuevo.json','w'))
