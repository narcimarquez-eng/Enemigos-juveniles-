# Esqueleto y animaciones de los protagonistas: pies y manos se colocan por cinemática inversa.
#   python esqueleto.py id estilo [salida.glb]      estilos: espada, baston, arco, dagas, punos, martillo
import json,struct,sys,numpy as np
import golpes as gp
from scipy.interpolate import PchipInterpolator
A=lambda *x:np.array(x,float)
P={'hips':A(0,.60,0),'body':A(0,.70,0),'head':A(0,1.12,0),'hair':A(0,1.46,-.24),'cape':A(0,1.02,-.13),'cape2':A(0,.68,-.20)}
for k,s in(('L',1),('R',-1)):
    for n,p in dict(arm=(.150,1.00,-.01),fore=(.288,.835,-.025),hand=(.398,.672,.015),leg=(.088,.58,0),shin=(.097,.335,.014),foot=(.102,.095,-.012)).items():P[n+'_'+k]=A(*p)*[s,1,1]
PA={'hips':'root','body':'hips','head':'body','hair':'head','cape':'body','cape2':'cape'}
for k in 'LR':PA.update({'arm_'+k:'body','fore_'+k:'arm_'+k,'hand_'+k:'fore_'+k,'leg_'+k:'hips','shin_'+k:'leg_'+k,'foot_'+k:'shin_'+k})
HU=['hips','body','head','hair','cape','cape2','arm_L','fore_L','hand_L','arm_R','fore_R','hand_R','leg_L','shin_L','foot_L','leg_R','shin_R','foot_R']
# huesos sueltos: el arma de cada mano, un proyectil y el centro de la cuerda. Solo se mueven en los golpes que los usan.
_g=(P['hand_L']-P['fore_L']);_g=_g/np.linalg.norm(_g)
for k,s in(('L',1),('R',-1)):P['arma_'+k]=(P['hand_L']+_g*.078)*[s,1,1];PA['arma_'+k]='hand_'+k
P['tiro']=P['arma_R'].copy();P['cuerda']=P['arma_L'].copy();PA['tiro']='hand_R';PA['cuerda']='arma_L';HU+=['arma_L','arma_R','cuerda','tiro']
SUELTOS=('arma_L','arma_R','cuerda','tiro');SUELTO=dict(tiro=1.,cuerda=1.)  # tamaño en reposo: .001 = escondido
def lado_(d):x=np.cross(d,[0,1.,0]);return x/np.linalg.norm(x)
EJE={'R':(A(.10,.55,.75),lado_(A(.10,.55,.75))),'L':(A(-.10,.55,.75),lado_(A(-.10,.55,.75)))};EJE0=dict(EJE);TIRO_D=[A(0,0,1),A(1,0,0)]  # eje y lado del arma en reposo
def R(e):
    x,y,z=np.radians(e);cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return A([cy,0,sy],[0,1,0],[-sy,0,cy])@A([1,0,0],[0,cx,-sx],[0,sx,cx])@A([cz,-sz,0],[sz,cz,0],[0,0,1])
def entre(a,b):
    """Giro mínimo que lleva a hasta b."""
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);c=a@b
    if c<-.9999:v=np.cross(a,[1,0,0]);v/=np.linalg.norm(v);return 2*np.outer(v,v)-np.eye(3)
    K=A([0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]);return np.eye(3)+K+K@K/(1+c)
def dos(o,m,f,t,polo):
    """Dos huesos: o→m→f en reposo, la punta va a t y la articulación mira a polo. Giros en el espacio de o."""
    a,b=m-o,f-m;la,lb=np.linalg.norm(a),np.linalg.norm(b);d=t-o;L=np.clip(np.linalg.norm(d),abs(la-lb)+.03,(la+lb)*.998);d=d/max(np.linalg.norm(d),1e-6);x=(la*la-lb*lb+L*L)/(2*L);h=np.sqrt(max(la*la-x*x,0));p=polo-d*(polo@d);p/=max(np.linalg.norm(p),1e-6)
    ro=np.cross(a,b);u=d*x+p*h;w=d*L-u
    # marco con el plano del codo, para que el hueso no se retuerza
    def marco(v,n):v=v/np.linalg.norm(v);n=n-v*(n@v);n/=np.linalg.norm(n);return np.stack([v,n,np.cross(v,n)],1)
    n0=NP.get(tuple(np.round(m,3)));n1=np.cross(u,w) if h>1e-4 else np.cross(d,p)
    A1=marco(u,-np.cross(d,p))@marco(a,-n0).T;A2=marco(w,-np.cross(d,p))@marco(b,-n0).T;return A1,A2
NP={}
for k,s in(('L',1),('R',-1)):
    for a,b,c,po in(('arm_','fore_','hand_',A(s*.55,-.25,-.8)),('leg_','shin_','foot_',A(s*.12,0,1))):
        o,m,f=P[a+k],P[b+k],P[c+k];d=(f-o)/np.linalg.norm(f-o);NP[tuple(np.round(m,3))]=np.cross(d,po-d*(po@d))
def cuat(M):
    t=np.trace(M)
    if t>0:s=np.sqrt(t+1)*2;q=A((M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s,s/4)
    else:
        i=int(np.argmax(np.diag(M)));j,k=(i+1)%3,(i+2)%3;s=np.sqrt(1+M[i,i]-M[j,j]-M[k,k])*2;q=np.zeros(4);q[i]=s/4;q[3]=(M[k,j]-M[j,k])/s;q[j]=(M[j,i]+M[i,j])/s;q[k]=(M[k,i]+M[i,k])/s
    return q/np.linalg.norm(q)
# Postura: c desplazamiento de la cadera; h,b,t giros de cadera, tronco y cabeza; fl,fr tobillos y pl,pr giro del pie;
# hl,hr muñecas (en coordenadas del pecho en reposo) y wl,wr giro de la mano; pe pelo, ca capa, cb su mitad de abajo.
BASE=dict(c=(0,0,0),h=(0,0,0),b=(0,0,0),t=(0,0,0),fl=(.115,.095,-.01),fr=(-.115,.095,-.01),pl=(0,8,0),pr=(0,-8,0),hl=(.33,.70,.06),hr=(-.33,.70,.06),wl=(0,0,0),wr=(0,0,0),pe=(0,0,0),ca=(0,0,0),cb=(0,0,0),**{a+b:(0,0,0) for a in 'HDSq' for b in 'lr'},el=(.55,-.25,-.8),er=(-.55,-.25,-.8))
def calcula(q,aire):
    H=R(q['h']);G={'hips':H};B=R(q['b']);o={'hips':H,'body':B,'head':R(q['t']),'hair':R(q['pe']),'cape':R(q['ca']),'cape2':R(q['cb'])};c=P['hips']+q['c'];HB=H@B;pb=c+H@(P['body']-P['hips'])
    for k in 'LR':
        l=k.lower();t=A(*q['f'+l]);pr=R(q['p'+l]);s=1 if k=='L' else -1
        if not aire:t=H.T@(t-c)+P['hips'];pr=H.T@pr
        a1,a2=dos(P['leg_'+k],P['shin_'+k],P['foot_'+k],t,A(s*.12+np.sin(np.radians(q['p'+l][1]))*.6,0,1.) if aire else H.T@A(s*.12+np.sin(np.radians(q['p'+l][1]))*.6,0,1.));o['leg_'+k]=a1;o['shin_'+k]=a1.T@a2;o['foot_'+k]=a2.T@pr
        w=float(np.clip(q['q'+l][0],0,1));m=A(*q['h'+l]);Rg=None
        if w>.001:Rg=HB.T@gp.marco(q['D'+l],q['S'+l])@gp.marco(*EJE[k]).T;m=m*(1-w)+w*(HB.T@(A(*q['H'+l])-pb)+P['body']-Rg@(P['arma_'+k]-P['hand_'+k]))
        a1,a2=dos(P['arm_'+k],P['fore_'+k],P['hand_'+k],m,A(*q['e'+l]));o['arm_'+k]=a1;o['fore_'+k]=a1.T@a2;o['hand_'+k]=R(q['w'+l]) if Rg is None else gp.mezcla(R(q['w'+l]),a2.T@Rg,w)
    return c,o
PELO_D=30  # cuánto se abre el pelo al caer en Death; las trenzas largas, menos
PISTOLA=0  # giro de la muñeca al disparar armas de cañón
def FALL_B(claves,g,sal,F):
    """En la caída, el bastón se lleva bajo y apartado de la cabeza."""
    n=len(F['T'])
    for k,v in dict(hr=(-.43,.86,.10),wr=(0,0,0)).items():F['q'][k]=np.repeat(np.array([v],float),n,0)
    return F
def claves(K,dur,bucle=False,base=None,aire=False,f=30):
    """K: [(t 0..1, {parámetros})]; lo que una clave no dice se hereda de la anterior."""
    b={**BASE,**(base or {})};L=[];act=dict(b)
    for t,d in K:act={**act,**d};L.append((t,dict(act)))
    if bucle:L.append((1.,dict(L[0][1])))
    for k in BASE:  # lo que apunta el arma no se inventa antes de usarse: vale lo primero que se diga
        if k[0] in 'HDS' and len(k)==2:
            v=next((l[k] for _,l in L if any(l[k])),None)
            for _,l in L:
                if v is not None and not any(l[k]):l[k]=v
    n=int(round(dur*f))+1;T=np.linspace(0,1,n);ts=A(*[t for t,_ in L]);out={}
    for k in BASE:
        V=np.array([l[k] for _,l in L],float)
        if len(ts)==1:out[k]=np.repeat(V,n,0);continue
        if bucle:out[k]=PchipInterpolator(np.r_[ts[:-1]-1,ts[:-1],ts[:-1]+1,2.],np.concatenate([V[:-1],V[:-1],V[:-1],V[:1]]))(T)
        else:out[k]=PchipInterpolator(ts,V)(np.clip(T,ts[0],ts[-1]))
    return dict(dur=dur,T=T*dur,q=out,aire=aire)
def ciclo(dur,fn,f=30):
    n=int(round(dur*f))+1;T=np.linspace(0,1,n);L=[{**BASE,**fn(t)} for t in T];return dict(dur=dur,T=T*dur,q={k:np.array([l[k] for l in L],float) for k in BASE},aire=False)
S,C_=lambda x:np.sin(2*np.pi*x),lambda x:np.cos(2*np.pi*x)
def paso(u,z,alto,apoyo,x,s,punta=38,talon=-22):
    """Pie en el ciclo: apoya de z a -z y vuelve por el aire."""
    u=u%1
    if u<apoyo:
        v=u/apoyo;pit=talon*max(0,1-v*5)+punta*max(0,(v-.66)/.34)**1.5;return (s*x,.095+.075*max(0,(v-.66)/.34)**1.5,z*(1-2*v)),(pit,s*5,0)
    v=(u-apoyo)/(1-apoyo);e=v*v*(3-2*v);return (s*x,.095+.075*(1-v)**2+alto*np.sin(np.pi*v**.85),-z+2*z*e),(punta*(1-v)**1.2+talon*v**2+18*np.sin(np.pi*v),s*5,0)
def clips(est,kv=1.,id=''):
    """Todas las animaciones, según el arma."""
    G=dict(espada=dict(hr=(-.35,.76,.15),hl=(.31,.80,.17),wr=(0,0,0),el=(.8,-.3,-.5)),
           baston=dict(hr=(-.37,.80,.15),hl=(.32,.70,.06)),arco=dict(hl=(.36,.76,.14),hr=(-.32,.70,.05)),
           dagas=dict(hr=(-.33,.80,.17),hl=(.33,.80,.17)),punos=dict(hr=(-.32,.72,.08),hl=(.32,.72,.08)),martillo=dict(hr=(-.34,.80,.13),hl=(.33,.72,.08)))[est]
    g=lambda **k:{**G,**k};hl,hr=A(*{**BASE,**G}['hl']),A(*{**BASE,**G}['hr']);O={}
    pies=dict(fl=(.125,.095,.045),fr=(-.125,.095,-.055),pl=(0,10,0),pr=(0,-24,0))
    O['Idle']=ciclo(2.4,lambda t:g(**pies,c=(.006*S(t),-.020-.008*S(2*t),0),h=(0,-5,1.0*S(t)),b=(2+1.6*S(2*t),3,-1.2*S(t)),t=(-2-1.2*S(2*t-.1),4+2*S(t),1.4*S(t-.1)),hl=hl+[.004*S(2*t),.010*S(2*t-.12),0],hr=hr+[-.004*S(2*t),.010*S(2*t-.12),0],pe=(2.5*S(2*t-.2),0,3*S(t-.15)),ca=(3+2*S(2*t-.2),0,1.5*S(t)),cb=(3+4*S(2*t-.35),0,0)))
    def anda(t):
        a,pa=paso(t,.155,.075,.60,.075,1);b,pb=paso(t+.5,.155,.075,.60,.075,-1);w=S(t+.25)
        return g(fl=a,pl=pa,fr=b,pr=pb,c=(.018*S(t-.05),-.028+.014*C_(2*t-.25),0),h=(3,-9*w,2.5*S(t-.05)),b=(3,15*w,-3*S(t-.05)),t=(-4+1.5*C_(2*t),-6*w,0),hl=hl*[1,1,0]+[.0,.012-.0*w,hl[2]-.13*w],hr=hr*[1,1,0]+[0,.012,hr[2]+.09*w],pe=(7*C_(2*t-.4),0,5*S(t-.2)),ca=(12+3*C_(2*t-.2),0,3*S(t-.1)),cb=(9+7*C_(2*t-.45),0,0))
    O['Walk']=ciclo(.86,anda)
    def corre(t):
        a,pa=paso(t,.27,.20,.38,.062,1,58,-14);b,pb=paso(t+.5,.27,.20,.38,.062,-1,58,-14);w=S(t+.29);bo=C_(2*t-.40)
        return g(fl=a,pl=pa,fr=b,pr=pb,c=(.010*S(t),-.040-.030*bo,.0),h=(13,-15*w,3*S(t)),b=(9,27*w,-4*S(t)),t=(-17+2*bo,-12*w,0),hl=(.285,.860-.085*w,.03-.235*w),hr=(-.300,.860+.060*w,.05+.18*w),el=(.7,-.1,-.8),er=(-.7,-.1,-.8),pe=(30+12*C_(2*t-.6),0,8*S(t-.2)),ca=(42+5*C_(2*t-.3),0,4*S(t-.1)),cb=(12+12*C_(2*t-.55),0,0))
    O['Run']=ciclo(.56,corre)
    sal=dict(fl=(.12,.16,-.02),fr=(-.10,.33,.16),pl=(48,6,0),pr=(18,-6,0),h=(4,0,0),b=(-6,0,0),t=(-12,0,0),hl=(.37,1.14,.12),hr=(-.36,1.05,.20),el=(.9,-.2,-.4),er=(-.9,-.2,-.4),pe=(-18,0,0),ca=(-4,0,0),cb=(-8,0,0))
    if est=='baston':sal.update(hr=(-.41,.84,.16))
    ag=dict(fl=(.125,.265,.03),fr=(-.125,.265,-.03),pl=(0,10,0),pr=(0,-10,0),c=(0,-.17,0),h=(16,0,0),b=(16,0,0),t=(-22,0,0),hl=(.33,.74,-.20),hr=(-.34,.76,-.16),pe=(10,0,0),ca=(12,0,0),cb=(10,0,0))
    O['Jump']=claves([(0,g(**{**ag,'c':(0,-.10,0),'fl':(.125,.195,.03),'fr':(-.125,.195,-.03)})),(.16,ag),(.42,{**sal,'c':(0,0,0)}),(1,dict(fl=(.12,.20,.02),pl=(38,6,0),fr=(-.10,.36,.17),hl=(.39,1.10,.10),ca=(2,0,0),pe=(-8,0,0)))],.5,aire=True)
    O['Fall']=claves([(0,g(fl=(.13,.22,.10),fr=(-.13,.17,-.10),pl=(14,8,0),pr=(34,-8,0),h=(6,0,0),b=(8,0,0),t=(8,0,0),hl=(.46,1.10,.0),hr=(-.46,1.06,.05),el=(.6,-.6,-.4),er=(-.6,-.6,-.4),pe=(58,0,0),ca=(58,0,0),cb=(24,0,0))),(.5,dict(fl=(.14,.18,.04),fr=(-.14,.22,-.04),hl=(.45,1.16,.05),hr=(-.45,1.12,.0),pe=(68,0,6),ca=(66,0,3),cb=(38,0,0)))],.6,True,aire=True)
    if est=='baston':O['Fall']=FALL_B(claves,g,sal,O['Fall'])
    O['Land']=claves([(0,g(fl=(.14,.095,.06),fr=(-.14,.095,-.05),c=(0,-.03,0),b=(4,0,0),hl=(.45,1.05,.05),hr=(-.45,1.02,.05),ca=(48,0,0),cb=(24,0,0),pe=(30,0,0))),(.30,dict(c=(0,-.225,.0),h=(22,0,0),b=(20,0,0),t=(-26,0,0),hl=(.36,.68,.16),hr=(-.37,.70,.16),ca=(38,0,0),cb=(6,0,0),pe=(-10,0,0))),(.62,dict(c=(0,-.09,0),h=(8,0,0),b=(8,0,0),t=(-10,0,0),ca=(8,0,0),cb=(-4,0,0))),(1,g(**pies,c=(0,-.02,0),h=(0,-5,0),b=(2,3,0),t=(-2,4,0),pe=(0,0,0),ca=(3,0,0),cb=(3,0,0)))],.42)
    bo=dict(fl=(.10,.40,.17),fr=(-.10,.40,.17),pl=(20,0,0),pr=(20,0,0),b=(34,0,0),t=(22,0,0),hl=(.19,.70,.30),hr=(-.19,.70,.30),el=(.9,-.2,-.2),er=(-.9,-.2,-.2))
    O['DoubleJump']=claves([(0,g(**{**sal,'c':(0,0,0)})),(.16,{**bo,'h':(40,0,0),'c':(0,.05,0)}),(.72,{**bo,'h':(315,0,0),'c':(0,.06,0),'pe':(30,0,0),'ca':(20,0,0),'cb':(26,0,0)}),(1,{**sal,'h':(364,0,0),'c':(0,0,0),'pe':(20,0,0),'ca':(24,0,0)})],.55,aire=True)
    O['Dash']=claves([(0,g(**pies,c=(0,-.06,0),h=(8,0,0))),(.22,dict(c=(0,-.20,.05),h=(34,-14,0),b=(16,-10,0),t=(-34,18,0),fl=(.10,.095,.30),fr=(-.10,.17,-.33),pl=(0,4,0),pr=(62,-8,0),hl=(.30,.84,.24),hr=(-.33,.84,-.22),pe=(30,0,0),ca=(22,0,0),cb=(14,0,0))),(.70,dict(c=(0,-.21,.05),pe=(36,0,4),ca=(28,0,0),cb=(20,0,0))),(1,g(**pies,c=(0,-.04,0),h=(4,-5,0),b=(4,3,0),t=(-4,4,0),pe=(8,0,0),ca=(14,0,0),cb=(6,0,0)))],.46)
    O['Crouch']=ciclo(1.8,lambda t:g(fl=(.145,.095,.085),fr=(-.135,.150,-.115),pl=(0,14,0),pr=(42,-16,0),c=(0,-.245-.007*S(t),-.01),h=(14,-6,0),b=(22+1.5*S(t),4,0),t=(-28-1*S(t-.1),4,0),hl=hl+[-.02,.0,.09],hr=hr+[.02,.0,.09],pe=(3*S(t-.2),0,0),ca=(10+2*S(t),0,0),cb=(26,0,0)))
    def trepa(t):
        w=S(t);u=C_(t);return g(fl=(.12,.23+.085*w,.17),fr=(-.12,.23-.085*w,.17),pl=(-4,8,0),pr=(-4,-8,0),c=(0,.012*C_(2*t),0),h=(2,0,5*w),b=(-2,0,-7*w),t=(-16,0,2*w),hl=(.215,1.20-.085*w+.0*u,.26),hr=(-.215,1.20+.085*w,.26),el=(1,-.6,-.1),er=(-1,-.6,-.1),pe=(0,0,-6*S(t-.15)),ca=(2,0,-3*w),cb=(4,0,0))
    O['Climb']=ciclo(.9,trepa)
    cub=dict(espada=dict(hl=(.12,1.00,.32),hr=(-.34,.82,.02),el=(1,-.3,.0)),baston=dict(hr=(-.14,.98,.32),hl=(.16,.88,.30)),arco=dict(hl=(.13,1.00,.31),hr=(-.15,.92,.28)),dagas=dict(hl=(.09,.98,.31),hr=(-.09,1.02,.31)),punos=dict(hl=(.10,1.03,.29),hr=(-.10,1.00,.30)),martillo=dict(hr=(-.12,.98,.32),hl=(.14,.88,.30)))[est]
    O['Block']=ciclo(1.2,lambda t:g(fl=(.15,.095,.12),fr=(-.14,.095,-.12),pl=(0,12,0),pr=(0,-38,0),c=(0,-.10-.004*S(t),0),h=(4,-24,0),b=(12+1*S(t),16,0),t=(-6,10,0),ca=(8,0,0),cb=(8,0,0),**{**cub,'hl':A(*cub['hl'])+[0,.006*S(t-.1),0],'hr':A(*cub['hr'])+[0,.006*S(t-.1),0]}))
    fin=(1,g(**pies,c=(0,-.02,0),h=(0,-5,0),b=(2,3,0),t=(-2,4,0),wl=(0,0,0),el=BASE['el'] if 'el' not in G else G['el'],er=BASE['er'],pe=(0,0,0),ca=(3,0,0),cb=(3,0,0)));ini=(0,g(**pies,c=(0,-.02,0),h=(0,-5,0),b=(2,3,0),t=(-2,4,0)))
    fin[1].setdefault('wr',(0,0,0));fin[1].update(ql=(0,0,0),qr=(0,0,0));z=lambda *K,d=.5:claves([ini,*K,fin],d)
    adel=dict(fl=(.12,.095,.21),fr=(-.13,.125,-.16),pl=(0,4,0),pr=(34,-14,0));adeR=dict(fr=(-.12,.095,.21),fl=(.13,.125,-.16),pr=(0,-4,0),pl=(34,14,0))
    if est in('espada','martillo','dagas'):
        k2=dict(hl=(.30,.80,-.14)) if est!='espada' else dict(hl=(.30,.86,.10));m=1.25 if est=='martillo' else 1.
        O['Attack']=z((.26,dict(h=(0,-28,0),b=(-4,-30,0),t=(0,34,0),hr=(-.36,1.24,-.06),wr=(-30,0,0),er=(-.8,-.2,-.5),c=(0,-.03,-.03),**k2)),(.46,{**adel,**dict(h=(8,16,0),b=(14,34,0),t=(-10,-26,0),hr=(.05,.80,.36),wr=(55,0,20),c=(0,-.09,.07),ca=(18,0,0),pe=(14,-10,0))}),(.64,dict(hr=(.09,.72,.32),wr=(62,0,24),b=(15,38,0))),d=.52*m)
        O['Attack2']=z((.24,dict(h=(0,26,0),b=(6,34,0),t=(0,-34,0),hr=(.14,.86,.27),wr=(20,40,0),c=(0,-.06,.02),**k2)),(.46,{**adeR,**dict(h=(4,-18,0),b=(6,-38,0),t=(-4,30,0),hr=(-.46,.98,.22),wr=(20,-60,0),c=(0,-.08,.06),ca=(14,14,0),pe=(8,16,0))}),(.64,dict(hr=(-.48,.98,.08),wr=(10,-80,0),b=(4,-44,0))),d=.5*m)
        O['Attack3']=z((.34,dict(c=(0,.10,-.02),fl=(.13,.24,.02),fr=(-.13,.22,-.10),pl=(30,8,0),pr=(40,-10,0),h=(-8,0,0),b=(-14,0,0),t=(6,0,0),hr=(-.17,1.34,.10),wr=(-50,0,0),hl=(.17,1.30,.12) if est!='espada' else (.36,.98,.0),el=(1,0,-.2),er=(-1,0,-.2),ca=(-6,0,0),pe=(-10,0,0))),(.52,{**adel,**dict(c=(0,-.20,.09),h=(24,0,0),b=(30,0,0),t=(-34,0,0),hr=(-.10,.74,.37),wr=(66,0,0),hl=(.10,.76,.36) if est!='espada' else (.40,.84,-.10),ca=(14,0,0),cb=(18,0,0),pe=(20,0,0))}),(.72,dict(c=(0,-.19,.09),ca=(-12,0,0),cb=(4,0,0))),d=.8)
        if est=='dagas':
            for n in('Attack','Attack2'):
                q=O[n]['q'];o=O['Attack2' if n=='Attack' else 'Attack']
            O['Attack']['q']['hl']=np.linspace(0,1,1)*0+O['Attack']['q']['hl']
    elif est=='baston':
        O['Attack']=z((.30,dict(h=(0,-24,0),b=(-6,-20,0),t=(0,26,0),hr=(-.36,1.10,-.04),wr=(-10,0,0),hl=(.26,.86,.20),c=(0,-.02,-.04))),(.48,{**adeR,**dict(h=(8,12,0),b=(10,26,0),t=(-10,-20,0),hr=(-.14,1.00,.38),wr=(38,0,0),hl=(.36,.80,-.12),c=(0,-.06,.07),ca=(16,0,0),pe=(12,0,0))}),(.68,dict(wr=(34,0,0),hr=(-.15,.99,.37))),d=.6)
        O['Attack2']=z((.30,dict(h=(0,22,0),b=(2,24,0),t=(0,-24,0),hl=(.30,.90,-.10),hr=(-.30,.80,.18),c=(0,-.04,0))),(.50,{**adel,**dict(h=(4,-14,0),b=(6,-28,0),t=(-4,24,0),hl=(.12,1.06,.39),wl=(-50,0,0),c=(0,-.06,.06),ca=(14,0,0))}),(.70,dict(hl=(.13,1.05,.38))),d=.6)
        O['Attack3']=z((.36,dict(c=(0,.05,0),h=(-4,0,0),b=(-12,0,0),t=(-4,0,0),hr=(-.28,1.30,.12),wr=(-20,0,0),hl=(.30,1.28,.10),el=(1,0,-.2),er=(-1,0,-.2),fl=(.13,.13,.03),fr=(-.13,.13,-.05),pl=(24,8,0),pr=(24,-12,0),ca=(-4,0,0))),(.56,dict(c=(0,-.15,.02),fl=(.16,.095,.10),fr=(-.16,.095,-.09),pl=(0,14,0),pr=(0,-24,0),h=(12,0,0),b=(18,0,0),t=(-20,0,0),hr=(-.26,.82,.34),wr=(0,0,0),hl=(.30,.86,.32),wl=(-40,0,0),ca=(40,0,0),cb=(14,0,0),pe=(20,0,0))),(.74,dict(ca=(18,0,0))),d=.85)
    elif est=='arco':
        ap=dict(h=(0,-62,0),b=(0,-12,0),t=(0,70,0),fl=(.03,.095,.17),fr=(-.03,.095,-.17),pl=(0,-20,0),pr=(0,-75,0),el=(.2,-1,-.2))
        def tiro(sub,d):
            hi=A(.33,1.06,.24);return z((.28,{**ap,'c':(0,-.03,0),'hl':tuple(hi+[0,sub,0]),'wl':(PISTOLA,0,0),'hr':(.20,1.05+sub*.6,.25),'er':(-.8,.1,-.5)}),(.52,{'hr':(-.08,1.08+sub*.4,.20),'b':(-sub*60,-14,0)}),(.62,{'hr':(-.10,1.08+sub*.4,.19)}),(.68,{'hr':(-.24,1.08+sub*.4,.10),'ca':(10,0,0),'pe':(-8,0,0)}),(.80,{}),d=d)
        O['Attack']=tiro(0,.62);O['Attack2']=tiro(.05,.56)
        O['Attack3']=z((.30,dict(h=(0,-34,0),b=(0,-34,0),t=(0,46,0),hl=(.30,.92,-.12),hr=(-.30,.86,.20),c=(0,-.05,0))),(.50,{**adel,**dict(h=(6,18,0),b=(10,36,0),t=(-8,-28,0),hl=(.12,.96,.38),c=(0,-.09,.06),ca=(18,0,0))}),(.70,{}),d=.6)
    if est=='punos':
        gu=dict(hl=(.17,.98,.24),hr=(-.17,.96,.22),el=(.6,-.8,-.3),er=(-.6,-.8,-.3))
        O['Attack']=z((.22,{**gu,**dict(h=(0,-20,0),b=(4,-22,0),t=(0,28,0),hr=(-.26,.90,-.02),c=(0,-.05,-.02))}),(.44,{**adeR,**dict(h=(6,22,0),b=(8,34,0),t=(-6,-40,0),hr=(-.04,1.02,.42),c=(0,-.08,.08),ca=(18,0,0),pe=(12,0,0))}),(.60,{}),d=.42)
        O['Attack2']=z((.22,{**gu,**dict(h=(0,20,0),b=(4,24,0),t=(0,-28,0),hl=(.26,.90,-.02),c=(0,-.05,-.02))}),(.44,{**adel,**dict(h=(6,-22,0),b=(8,-34,0),t=(-6,40,0),hl=(.04,1.02,.42),c=(0,-.08,.08),ca=(18,0,0),pe=(12,0,0))}),(.60,{}),d=.42)
        O['Attack3']=z((.26,{**gu,**dict(c=(0,-.12,0),h=(6,-30,0),b=(8,-10,0),t=(-6,30,0))}),(.50,{**gu,**dict(c=(0,.03,.02),h=(-20,50,-14),b=(-4,20,0),t=(8,-50,0),fl=(.10,.115,-.03),pl=(12,40,0),fr=(-.10,.66,.42),pr=(-20,0,0),hl=(.34,.92,-.02),hr=(-.36,.86,.0),ca=(24,0,0),pe=(20,0,0))}),(.62,dict(fr=(-.09,.64,.42))),d=.66)
    up=dict(espada=dict(hr=(-.26,1.33,.14),wr=(95,0,0),hl=(.34,.84,.12)),baston=dict(hr=(-.40,1.12,.24),wr=(78,0,24),hl=(.38,1.18,.16),wl=(-20,0,0)),arco=dict(hl=(.24,1.33,.16),hr=(-.12,1.10,.22)),dagas=dict(hr=(-.31,1.30,.10),wr=(90,0,0),hl=(.31,1.30,.10),wl=(90,0,0)),punos=dict(hr=(-.34,1.24,.08),hl=(.34,1.24,.08)),martillo=dict(hr=(-.26,1.33,.14),wr=(80,0,0),hl=(.36,1.10,.10)))[est]
    ba=dict(espada=dict(hr=(-.10,.76,.37),wr=(66,0,0),hl=(.40,.86,-.08)),baston=dict(hr=(-.22,.92,.36),wr=(20,0,0),hl=(.24,.94,.35)),arco=dict(hl=(.24,1.20,.32),hr=(-.26,1.06,.06)),dagas=dict(hr=(-.40,.80,.18),wr=(0,0,0),hl=(.40,.80,.18),wl=(0,0,0)),punos=dict(hr=(-.10,.98,.40),hl=(.10,.98,.40)),martillo=dict(hr=(-.10,.76,.37),wr=(66,0,0),hl=(.10,.78,.36)))[est]
    co=dict(el=(1,-.1,-.2),er=(-1,-.1,-.2))
    O['SpecialSkill']=z((.14,dict(c=(0,-.17,0),h=(12,0,0),b=(20,0,0),t=(-6,0,0),fl=(.16,.095,.06),fr=(-.16,.095,-.06),hl=(.26,.74,.20),hr=(-.27,.76,.20))),(.30,{**up,**co,**dict(c=(0,.035,0),h=(-4,0,0),b=(-12,0,0),t=(-10,0,0),fl=(.15,.115,.05),fr=(-.15,.115,-.05),pl=(12,10,0),pr=(12,-14,0),ca=(20,0,0),cb=(10,0,0),pe=(20,0,0))}),(.38,dict(ca=(34,0,0),pe=(34,0,5))),(.46,dict(ca=(26,0,0),pe=(28,0,-5))),(.56,{**ba,**dict(c=(0,-.16,.05),h=(14,0,0),b=(20,0,0),t=(-24,0,0),fl=(.15,.095,.15),fr=(-.15,.095,-.13),pl=(0,10,0),pr=(0,-24,0),ca=(26,0,0),cb=(18,0,0),pe=(26,0,0))}),(.80,dict(c=(0,-.15,.05),ca=(2,0,0),cb=(8,0,0),pe=(8,0,0))),d=1.7)
    O['Hit']=z((.24,dict(c=(0,-.06,-.06),h=(-10,10,0),b=(-16,8,0),t=(-14,0,6),hl=(.40,.92,.14),hr=(-.40,.90,.14),fl=(.13,.095,.04),fr=(-.14,.095,-.17),ca=(-6,0,0),pe=(-22,0,0))),(.50,dict(c=(0,-.10,-.04),h=(8,6,0),b=(16,2,0),t=(6,0,-4),pe=(14,0,0),ca=(14,0,0))),d=.46)
    O['Death']=claves([(0,g(**pies,c=(0,-.02,0),h=(0,-5,0),b=(2,3,0),t=(-2,4,0))),(.18,dict(c=(0,-.05,-.05),h=(-14,0,0),b=(-14,0,0),t=(-14,0,0),hl=(.44,1.02,.10),hr=(-.44,1.00,.10),pe=(-20,0,0))),(.34,dict(c=(0,-.20,-.10),h=(-26,0,0),b=(2,0,0),t=(4,0,0),fl=(.14,.095,.10),fr=(-.14,.095,.02))),(.56,dict(c=(0,-.405,-.20),h=(-76,0,0),b=(-2,0,0),t=(2,0,0),fl=(.15,.13,.24),fr=(-.15,.12,.20),pl=(-30,14,0),pr=(-30,-14,0),hl=(.46,1.00,.04),hr=(-.46,.96,.04),pe=(PELO_D,0,0),ca=(10,0,0),cb=(0,0,0))),(.66,dict(c=(0,-.375,-.21),h=(-80,0,0),t=(8,0,0),fl=(.16,.16,.26),fr=(-.16,.14,.24))),(.78,dict(c=(0,-.405,-.21),h=(-80,0,0),b=(-2,0,0),t=(4,12,0),fl=(.17,.10,.27),fr=(-.17,.10,.25),pl=(-62,24,0),pr=(-62,-24,0),hl=(.47,.94,.0),hr=(-.47,.88,.0))),(1,{})],1.3)
    v=dict(fl=(.13,.21,.0),fr=(-.13,.24,.03),pl=(36,10,0),pr=(36,-10,0),c=(0,.115,0));a_=dict(hr=(-.28,1.32,.12),hl=(.30,1.30,.10),wr=(95,0,0),wl=(70,0,0) if est in('dagas','arco') else (0,0,0)) if est!='baston' else dict(hr=(-.40,1.12,.24),wr=(78,0,24),hl=(.30,1.30,.10))
    O['Victory']=claves([(0,g(**pies,c=(0,-.02,0),h=(0,-5,0),b=(2,3,0),t=(-2,4,0))),(.13,dict(c=(0,-.15,0),h=(14,0,0),b=(16,0,0),t=(-14,0,0),fl=(.13,.095,.02),fr=(-.13,.095,-.02),hl=(.32,.70,-.06),hr=(-.33,.72,-.06))),(.27,{**v,**a_,**co,**dict(h=(0,0,0),b=(-8,0,0),t=(-12,0,0),ca=(20,0,0),pe=(20,0,0))}),(.40,dict(c=(0,-.09,0),fl=(.15,.095,.02),fr=(-.15,.095,-.02),pl=(0,10,0),pr=(0,-10,0),h=(6,0,0),b=(4,0,0),ca=(6,0,0),pe=(-8,0,0))),(.54,{**v,'h':(0,0,0),'b':(-8,0,0),'ca':(20,0,0),'pe':(20,0,0)}),(.68,dict(c=(0,-.05,0),fl=(.15,.095,.02),fr=(-.15,.095,-.02),pl=(0,14,0),pr=(0,-14,0),b=(0,0,4),t=(-6,0,-6),wl=(0,0,0),hl=(.27,.80,.10),el=(1,-.3,-.4),ca=(4,0,0),pe=(0,0,0))),(.84,dict(c=(.02,-.02,0),b=(-3,0,5),t=(-6,0,-8))),(1,dict(c=(.02,-.022,0)))],1.9)
    O['Interact']=z((.34,dict(c=(0,-.10,.02),h=(12,8,0),b=(20,10,0),t=(-14,-8,0),fl=(.13,.095,.14),fr=(-.13,.095,-.10),hr=G.get('hr',(-.33,.72,.02)),hl=(.10,.84,.38),el=(1,-.5,-.2))),(.56,dict(hl=(.08,.88,.39),wl=(-20,0,0))),(.70,dict(hl=(.12,.82,.36))),d=.9)
    gp.golpes(id,O,z,g,claves,P,S);return O
def escribe(id,est,sal,cola=False):
    """cola: los dos huesos de la capa pasan a ser una cola que nace en la cadera."""
    P['cape'],P['cape2'],PA['cape']=(A(0,.61,-.10),A(0,.50,-.34),'hips') if cola else (A(0,1.02,-.13),A(0,.68,-.20),'body');EJE.update(gp.ejes(id,EJE,lado_));gp.LLANO.update({k:gp.marco((0,0,1),(-1 if k=='R' else 1,0,0))@gp.marco(*EJE[k]).T for k in 'LR'});O=clips(est,id=id)
    if cola:
        for n,o in O.items():
            T=o['T']/o['dur'];w=2 if n in('Idle','Crouch','Block') else 1;q=o['q'];q['ca']=q['ca']*.35+np.stack([0*T,16*S(w*T),0*T],1);q['cb']=q['cb']*.4+np.stack([0*T,20*S(w*T-.2),0*T],1)
    b=[];ac=[];vw=[]
    def add(a,ct,ty,mm=False):
        a=np.ascontiguousarray(a);o=sum(map(len,b));y=a.tobytes();b.append(y+b'\0'*(-len(y)%4));vw.append(dict(buffer=0,byteOffset=o,byteLength=len(y)));d=dict(bufferView=len(vw)-1,componentType=ct,count=len(a),type=ty)
        if mm:d.update(min=[float(a.min())],max=[float(a.max())])
        ac.append(d);return len(ac)-1
    nod=[dict(name=id,children=[1]),dict(name='root',children=[2])];ix={h:i+2 for i,h in enumerate(HU)};ix['root']=1
    for h in HU:nod.append(dict(name=h,translation=(P[h]-P.get(PA[h],0)).tolist(),**({'scale':[SUELTO[h]]*3} if SUELTO.get(h,1)!=1 else {})))
    for h in HU:
        if h!='hips':nod[ix[PA[h]]].setdefault('children',[]).append(ix[h])
    ib=np.stack([np.eye(4)]*len(HU))
    for i,h in enumerate(HU):ib[i,3,:3]=-P[h]
    sib=add(ib.astype('f4').reshape(-1,16),5126,'MAT4');an=[]
    for n,o in O.items():
        F=[calcula({k:v[i] for k,v in o['q'].items()},o['aire']) for i in range(len(o['T']))];t=add(o['T'].astype('f4'),5126,'SCALAR',True);sm=[];ch=[]
        def canal(h,path,v,ty):sm.append(dict(input=t,output=add(v.astype('f4'),5126,ty),interpolation='LINEAR'));ch.append(dict(sampler=len(sm)-1,target=dict(node=ix[h],path=path)))
        canal('hips','translation',np.stack([c for c,_ in F]),'VEC3')
        def gira(h,L):
            Q=np.stack([cuat(r) for r in L])
            for i in range(1,len(Q)):
                if Q[i]@Q[i-1]<0:Q[i]*=-1
            canal(h,'rotation',Q,'VEC4')
        for h in HU:
            if h not in SUELTOS:gira(h,[r[h] for _,r in F])
        if o.get('ex'):
            U=o['T']/o['dur'];AN={h:[] for h in o['ex']};B_={**P,'EJL':EJE['L'],'MT':gp.marco(*TIRO_D)}
            for u,(c,r) in zip(U,F):
                G={}
                for h in HU:
                    if h=='hips':G[h]=(r[h],c);continue
                    M,p=G[PA[h]];e=(M,p+M@(P[h]-P[PA[h]]),1.) if h in SUELTOS else (M@r[h],p+M@(P[h]-P[PA[h]]),1.)
                    if h in o['ex']:e=o['ex'][h](u,G,B_);AN[h].append((M.T@e[0],M.T@(e[1]-p),e[2]))
                    G[h]=e[:2]
            for h,L in AN.items():gira(h,[x[0] for x in L]);canal(h,'translation',np.stack([x[1] for x in L]),'VEC3');canal(h,'scale',np.stack([[max(x[2],.001)]*3 for x in L]),'VEC3')
        an.append(dict(name=n,samplers=sm,channels=ch))
    B=b''.join(b);j=dict(asset=dict(version='2.0',generator='esqueleto'),scene=0,scenes=[dict(nodes=[0])],nodes=nod,skins=[dict(joints=[ix[h] for h in HU],inverseBindMatrices=sib)],animations=an,accessors=ac,bufferViews=vw,buffers=[dict(byteLength=len(B))])
    J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open(sal,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(B))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(B),0x004E4942)+B)
if __name__=='__main__':escribe(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'origen/'+sys.argv[1]+'_LOD1.glb');print('ok')
