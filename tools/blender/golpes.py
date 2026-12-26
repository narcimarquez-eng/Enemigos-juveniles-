# Golpes de cada arma. El arma se coloca en coordenadas del mundo (+Z delante, +X a la izquierda del personaje):
#   Hr,Hl dónde va el puño · Dr,Dl hacia dónde apunta el arma · Sr,Sl su lado (filo) · qr,ql cuánto manda esto (0 = brazo libre, 1 = apuntado)
# «ex» mueve los huesos sueltos: arma_R, arma_L (el arma entera), tiro (proyectil) y cuerda.
import numpy as np
A=lambda *x:np.array(x,float)
ESTILO=dict(luna='vara',boleta='vara',tila='vara',axo='lanza',tictac='lanza',brocho='brocha',nox='dagas',retal='tijeras',kai='bumeran',nara='arco',ulula='ballesta',pincho='pistola',croa='estoque',riff='guitarra',murci='guadaña',vera='latigo',quela='escudo',gigi='yoyo',confi='canon',nuez='tirachinas',mapi='sarten',nevo='caña',hana='abanicos')
def ejes(id,E,lado):
    d=A(.04,.98,.18);return {'R':(d,lado(d))} if ESTILO.get(id) in('vara','lanza','brocha') else {}
Z=A(0,0,1);Y=A(0,1,0);X=A(1,0,0)
def un(v):v=np.asarray(v,float);return v/(np.linalg.norm(v)+1e-9)
def sv(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def giro(n,g):
    n=un(n);g=np.radians(g);K=A(*[0]*9).reshape(3,3);K[0,1],K[0,2],K[1,0],K[1,2],K[2,0],K[2,1]=-n[2],n[1],n[2],-n[0],-n[1],n[0];return np.eye(3)+np.sin(g)*K+(1-np.cos(g))*K@K
def marco(d,s):
    """Base con el eje del arma en Y y su lado en X."""
    d=un(d);s=np.asarray(s,float);s=un(s-d*(s@d));return np.stack([s,d,np.cross(s,d)],1)
def mezcla(a,b,t):
    from scipy.spatial.transform import Rotation as Q,Slerp
    return Slerp([0,1],Q.from_matrix(np.stack([a,b])))(np.clip(t,0,1)).as_matrix()
# pies en guardia y zancadas
ADL=dict(fl=(.12,.095,.21),fr=(-.13,.125,-.16),pl=(0,4,0),pr=(34,-14,0));ADR=dict(fr=(-.12,.095,.21),fl=(.13,.125,-.16),pr=(0,-4,0),pl=(34,14,0))
LAT=dict(fl=(.03,.095,.17),fr=(-.03,.095,-.17),pl=(0,-20,0),pr=(0,-75,0))
def espejo(o,dur=None):
    """La misma animación con la otra mano."""
    q={k:v.copy() for k,v in o['q'].items()};r=dict(q)
    for k in list(q):
        if k[-1] in 'lr' and len(k)==2 and k[0] in 'fpehwHDSq':r[k[0]+('r' if k[1]=='l' else 'l')]=q[k]*([1,-1,-1] if k[0] in 'pw' else [1,1,1] if k[0]=='q' else [-1,1,1])
    for k in('h','b','t','pe','ca','cb'):r[k]=q[k]*[1,-1,-1]
    r['c']=q['c']*[-1,1,1];return {**o,'q':r}
def vuelo(hueso,lado,t0,t1,camino,vueltas=5,normal=(0,1,.12),eje=0):
    """El arma sale de la mano en t0, recorre camino(s) y vuelve a ella en t1, girando."""
    def f(u,G,B):
        M,p=G['hand_'+lado];r=B[hueso]-B['hand_'+lado];h=p+M@r
        if not t0<u<t1:return M,h,1.
        s=(u-t0)/(t1-t0);w=min(sv(0,.14,s),sv(1,.86,s));n=un(normal);R=giro(n,360*vueltas*s*(1 if lado=='R' else -1))@LLANO[lado]
        return mezcla(M,R,w) if w<1 else R,h*(1-w)+w*camino(s,h),1.
    return f
LLANO={}
def bala(t0,t1,dirn,lejos,boca,vuelve=None,esc=1.,antes=True,crece=0.):
    """Proyectil apoyado en el arma: sale en t0, avanza «lejos» metros, desaparece y se repone."""
    dirn=un(dirn);T=t0 if isinstance(t0,(list,tuple)) else [t0]
    def f(u,G,B):
        M,p=G['hand_L' if boca=='L' else 'hand_R'];h=p+M@(B['tiro']-B['hand_'+boca]);R=M
        for a in T:
            if a<=u<a+t1:s=(u-a)/t1;return R,h+dirn*lejos*s,esc*(1+crece*s)*(1 if s<.75 else max(.001,(1-s)/.25))
        k=max([a for a in T if u>=a+t1],default=None)
        if k is not None and vuelve is not None:return R,h,esc*max(.001,sv(k+t1+vuelve,k+t1+vuelve+.06,u))
        return R,h,.001 if k is not None or not antes else esc
    return f
def golpes(id,O,z,g,claves,P,S):
    e=ESTILO.get(id)
    if not e:return
    def pon(n,o,ex=None):
        if ex:o['ex']=ex
        O[n]=o
    ap=dict(h=(0,-62,0),b=(0,-8,0),t=(0,66,0),**LAT)
    if e in('arco','tirachinas'):
        al=.15 if e=='tirachinas' else 0
        def dispara(n,d,up,suelta,extra={},Dl=(.10,1,0),alto=1.04-(.10 if e=='tirachinas' else 0),lejos=5.,al=al):
            s=un(up);D=un(A(*Dl)-s*(A(*Dl)@s));hom=A(.06,1.00+extra.get('c',(0,0,0))[1],.10);arc=hom+s*.47;arc[1]+=alto-1.04;nk=arc-s*.055+D*al
            top=arc-s*.46+A(-.03,.02,0)+D*al
            K=z((.20,{**ap,**extra,'Hl':tuple(arc-s*.05),'Dl':tuple(D),'Sl':tuple(s),'ql':(1,1,1),'Hr':tuple(nk+A(-.01,0,0)-s*.03),'Dr':tuple(s),'Sr':(-1,0,0),'qr':(1,1,1),'er':(-1,.25,-.3),'el':(.3,-1,0)}),
                (suelta-.16,dict(Hl=tuple(arc),Hr=tuple(top),b=(0,-14,0))),(suelta,dict(Hr=tuple(top-s*.015))),(suelta+.05,dict(Hr=tuple(top-s*.10+A(-.05,.02,0)),Hl=tuple(arc+s*.02),pe=(-8,0,0))),(max(.84,suelta+.16),{}),d=d)
            def gr(G,B,q):M,p=G['hand_'+q];return M,p+M@(B['arma_'+q]-B['hand_'+q])
            def cu(u,G,B):
                M,p=G['arma_L'];r=p+M@(B['cuerda']-B['arma_L']);w=sv(.18,.21,u)*(1-sv(suelta,suelta+.015,u));k=1-w;v=np.sin((u-suelta)*260)*.035*np.exp(-(u-suelta)*38) if u>suelta else 0
                return M,r*k+gr(G,B,'R')[1]*w+M@(B['EJL'][1]*v),1.
            def fl(u,G,B):
                _,m=gr(G,B,'R');_,a=gr(G,B,'L');dr=un(a-m) if u<suelta else s;R=marco(dr,(1,0,0))@B['MT'].T
                if u<suelta:return R,m,max(.001,sv(.10,.16,u))
                v=(u-suelta)/.18;return R,m+s*(lejos*min(v,1)+.06),1. if v<.8 else max(.001,(1-v)/.2)
            return K,dict(cuerda=cu,tiro=fl)
        pon('Attack',*dispara('Attack',.95,(0,.03,1),.56))
        pon('Attack2',*dispara('Attack2',.80,(0,.05,1),.52,dict(c=(0,-.17,.02),h=(4,-62,0),fl=(.05,.095,.24),fr=(-.03,.12,-.22),pr=(30,-70,0))))
        pon('Attack3',*dispara('Attack3',1.0,(0,-.30,1),.54,dict(c=(0,.17,-.03),fl=(.05,.36,.14),fr=(-.06,.26,-.16),pl=(20,-20,0),pr=(48,-70,0),t=(8,66,0)),Dl=(.10,1,.3)))
        K,ex=dispara('SpecialSkill',1.7,(0,.90,.44),.46,dict(c=(0,-.06,0),h=(0,-62,0),b=(-8,-8,8),t=(-26,58,0)),Dl=(1,.30,-.25),lejos=6.5);pon('SpecialSkill',K,ex)
        O['Block']['q']['Dl']=O['Block']['q']['Dl']*0+A(1,.25,.0);O['Block']['q']['Sl']=O['Block']['q']['Sl']*0+Z;O['Block']['q']['Hl']=O['Block']['q']['Hl']*0+A(.02,.90,.42);O['Block']['q']['ql']=O['Block']['q']['ql']*0+1
    elif e in('ballesta','pistola','canon'):
        dos=e!='pistola';alto=1.00 if dos else 1.04
        def dispara(d,up,T,extra={},ret=.05,hx=.05,dist=.42):
            s=un(up);U=un(Y-s*s[1]) if abs(s[1])<.95 else -Z;c=extra.get('c',(0,0,0))[1];m=A(hx,alto+c*.9,.06)+s*dist
            f=lambda k:dict(Hl=tuple(m-s*k),Dl=tuple(un(s+U*k*2.2)),Sl=tuple(un(U-s*k*2.2)))
            r=lambda k:dict(Hr=tuple(m-s*(k+.13)+A(-.035,-.02,0)),Dr=(.55,.75,.3),Sr=(-1,.6,0),qr=(1,1,1),er=(-.8,-.8,-.2)) if dos else dict(hr=(-.30,.74,-.06))
            pr=dict(h=(0,-26,0),b=(0,-10,0),t=(0,34,0),**ADL) if dos else dict(h=(0,-46,0),b=(0,-14,0),t=(0,58,0),**LAT)
            K=[(.22,{**pr,**extra,**f(0),**r(0),'ql':(1,1,1),'el':(.6,-.8,-.2)})]
            for t in T:K+=[(t-.03,{**f(0),**r(0)}),(t+.035,{**f(ret),**r(ret),'pe':(-6,0,0)}),(t+.13,{**f(0),**r(0),'pe':(2,0,0)})]
            K+=[(.86,{})] if K[-1][0]<.84 else [];return z(*K,d=d),dict(tiro=bala(list(T),.11,s,5.,'L',.04,1.,True) if e=='ballesta' else bala(list(T),.11,s,5.,'L') if e=='pistola' else bala(list(T),.14 if len(T)>1 else .20,s,2.6,'L',None,1.,False,3.2))
        F=(0,.02,1)
        pon('Attack',*dispara(.75,F,[.46]));pon('Attack2',*dispara(.75,F,[.46],dict(c=(0,-.19,.0),h=(4,-26,0),fl=(.12,.095,.22),fr=(-.10,.13,-.20),pr=(40,-20,0))))
        pon('Attack3',*dispara(1.1,F,[.32,.50,.68],ret=.07));pon('SpecialSkill',*dispara(1.7,(0,.93,.36),[.42],dict(c=(0,-.05,0),b=(-10,-8,0),t=(-24,24,0)),ret=.09,dist=.40))
    elif e in('bumeran','abanicos'):
        lanz=lambda L=3.4,A_=1.15,sube=.10:(lambda k:lambda s,h:h+A(k*A_*np.sin(2*np.pi*s)*(-1),sube*np.sin(np.pi*s)+.05,L*np.sin(np.pi*s)**.9))
        def tira(d=1.15,**k):
            return z((.17,dict(h=(0,-34,0),b=(-6,-28,0),t=(0,54,0),c=(0,-.05,-.03),Hr=(-.40,1.16,-.20),Dr=(-.3,.6,-.75),Sr=(-1,0,.3),qr=(1,1,1),hl=(.26,.92,.22),er=(-.9,.1,-.3))),
                (.29,{**ADL,**dict(h=(6,14,0),b=(12,30,0),t=(-10,-34,0),c=(0,-.08,.07),Hr=(-.08,1.08,.50),Dr=(.35,.15,.9),Sr=(-.9,.1,.35),hl=(.34,.80,-.10),ca=(14,0,0),pe=(14,0,0))}),
                (.42,dict(b=(10,34,0),Hr=(.02,.98,.46))),(.62,{**ADL,**dict(h=(0,-6,0),b=(2,-6,0),t=(-2,8,0),c=(0,-.04,0),Hr=(-.26,1.02,.34),Dr=(-.1,.5,.8),Sr=(-1,0,0),hl=(.30,.76,.12))}),(.74,dict(Hr=(-.28,1.06,.42),Dr=(-.15,.3,.9))),(.80,dict(Hr=(-.32,1.04,.26),b=(0,-14,0),c=(0,-.06,-.03))),d=d)
        if e=='abanicos':pon('Attack2',espejo(O['Attack']))
        else:K=tira();pon('Attack',K,{'arma_R':vuelo('arma_R','R',.28,.74,lanz()(1))})
        if e=='bumeran':pon('Attack2',espejo(tira()),{'arma_L':vuelo('arma_L','L',.28,.74,lanz()(-1))})
        am=dict(ql=(1,1,1),qr=(1,1,1))
        def ambos(d,t0,t1):return z((t0-.11,dict(c=(0,-.12,-.02),h=(8,0,0),b=(16,0,0),t=(-16,0,0),Hr=(.10,.92,.30),Hl=(-.10,.98,.32),Dr=(.8,.5,.3),Dl=(-.8,.5,.3),Sr=(-.4,.9,0),Sl=(.4,.9,0),**am)),
                (t0+.01,dict(c=(0,.0,.02),h=(-4,0,0),b=(-10,0,0),t=(2,0,0),fl=(.17,.095,.08),fr=(-.17,.095,-.02),Hr=(-.52,1.08,.20),Hl=(.52,1.08,.20),Dr=(-.8,.2,.6),Dl=(.8,.2,.6),Sr=(-.6,0,-.8),Sl=(.6,0,-.8),pe=(12,0,0),ca=(12,0,0))),((t0+t1)/2,dict(Hr=(-.42,1.10,.22),Hl=(.42,1.10,.22),b=(-6,0,0))),(t1,dict(Hr=(-.48,1.08,.26),Hl=(.48,1.08,.26))),(t1+.07,dict(Hr=(-.38,1.0,.16),Hl=(.38,1.0,.16),c=(0,-.06,0),b=(6,0,0))),d=d)
        cru=lambda k:lambda s,h:h+A(-k*(.9*np.sin(np.pi*s)-1.5*np.sin(2*np.pi*s)*.6),.05+.25*np.sin(np.pi*s)*(k>0),3.*np.sin(np.pi*s))
        pon('Attack3',ambos(1.25,.24,.76),{'arma_R':vuelo('arma_R','R',.24,.76,cru(1),6),'arma_L':vuelo('arma_L','L',.24,.76,cru(-1),6)})
        def orb(k):
            def f(s,h):
                a=np.arctan2(h[0],h[2])+k*2*np.pi*2.*s;r=np.hypot(h[0],h[2]);R=r+(1.7-r)*np.sin(np.pi*s)**.6;return A(R*np.sin(a),h[1]+.15*np.sin(np.pi*s)*(1 if k>0 else -1.6),R*np.cos(a))
            return f
        pon('SpecialSkill',ambos(1.7,.34,.84),{'arma_R':vuelo('arma_R','R',.34,.84,orb(1),9),'arma_L':vuelo('arma_L','L',.34,.84,orb(1),9)})
    elif e=='lanza':
        two=dict(qr=(1,1,1),ql=(1,1,1),el=(.8,-.6,-.2),er=(-.9,-.4,-.3))
        def pun(y0,y1,dy,adel=ADR,dx=.0):
            D=un((dx,dy,1));a=A(-.24,y0,-.12);b=A(-.10,y1,.40);l=lambda p:tuple(p-D*.0+A(.0,.0,0)+D*.22);return [dict(h=(0,-40,0),b=(2,-22,0),t=(0,58,0),c=(0,-.07,-.05),Hr=tuple(a),Dr=tuple(D),Sr=(-1,0,0),Hl=l(a),Dl=(-.3,1,.1),Sl=(1,0,0),**two),{**adel,**dict(h=(6,18,0),b=(10,22,0),t=(-8,-34,0),c=(0,-.10,.10),Hr=tuple(b),Hl=tuple(b-D*.17+A(.02,0,0)),ca=(18,0,0),pe=(14,0,0))}]
        a,b=pun(.86,.94,.04);pon('Attack',z((.30,a),(.44,b),(.58,dict(c=(0,-.10,.09))),d=.62))
        a,b=pun(.80,.86,-.10);a2,b2=pun(1.0,1.10,.20);pon('Attack2',z((.18,a),(.30,b),(.46,{**a2,'c':(0,-.05,.02)}),(.60,b2),(.72,{}),d=.85))
        gi=lambda ang,y=.92,r=.26:dict(Dr=(np.sin(np.radians(ang)),.02,np.cos(np.radians(ang))),Sr=(-np.cos(np.radians(ang)),0,np.sin(np.radians(ang))),Hr=(-.16+.16*np.sin(np.radians(ang)),y,.20+.16*np.cos(np.radians(ang))))
        pon('Attack3',z((.24,dict(h=(0,-34,0),b=(0,-38,0),t=(0,60,0),c=(0,-.08,-.02),qr=(1,1,1),hl=(.30,.86,.10),**gi(-120))),(.38,{**ADL,**dict(h=(4,0,0),b=(6,0,0),t=(-6,0,0),c=(0,-.12,.05)),**gi(-40)}),(.48,dict(h=(4,20,0),b=(6,24,0),t=(-6,-36,0),ca=(16,16,0),**gi(35))),(.58,dict(h=(4,34,0),b=(4,36,0),t=(-4,-56,0),hl=(.30,.90,-.16),**gi(95))),(.72,dict(**gi(110))),d=.85))
    elif e in('vara','brocha'):
        orb=lambda t,d=(0,.0,1),L=4.5,T=.20:dict(tiro=bala(t,T,d,L,'R',None,1.,False))
        def orbe(t,L=4.5,T=.22,dy=.0):
            def f(u,G,B):
                M,p=G['hand_R'];h=p+M@(B['tiro']-B['hand_R'])
                if u<t:return np.eye(3),h,max(.001,sv(t-.20,t-.03,u))*(e=='vara')+.001
                if not hasattr(f,'o'):f.o=h
                s=(u-t)/T;return np.eye(3),f.o+A(0,dy*s-(.9*s*s if e=='brocha' else 0),L*s),1. if s<.8 else max(.001,(1-s)/.2)
            return dict(tiro=f)
        if e=='vara':
            pon('Attack',z((.28,dict(h=(0,-26,0),b=(-6,-22,0),t=(0,38,0),c=(0,-.03,-.04),Hr=(-.38,1.06,-.02),Dr=(-.25,1,-.55),Sr=(-1,0,0),qr=(1,1,1),hl=(.30,.90,.20),er=(-.9,-.2,-.4))),(.44,{**ADR,**dict(h=(6,14,0),b=(10,26,0),t=(-8,-30,0),c=(0,-.07,.08),Hr=(-.14,1.0,.42),Dr=(.06,.55,.85),hl=(.40,.92,-.10),ca=(18,0,0),pe=(14,0,0))}),(.66,dict(Hr=(-.14,1.02,.40),Dr=(.06,.62,.8))),d=.72),orbe(.45))
            pon('Attack2',z((.26,dict(h=(0,-24,0),b=(2,-40,0),t=(0,50,0),c=(0,-.06,0),Hr=(-.46,.96,.02),Dr=(-.85,.45,.1),Sr=(-.4,0,-.9),qr=(1,1,1),hl=(.28,.88,.18))),(.46,{**ADL,**dict(h=(4,12,0),b=(8,26,0),t=(-6,-30,0),c=(0,-.08,.05),Hr=(-.10,.98,.42),Dr=(.35,.42,.85),Sr=(-.9,0,.4),hl=(.42,1.0,.0),ca=(14,14,0))}),(.60,dict(b=(6,38,0),Hr=(.08,.98,.36),Dr=(.85,.42,.4),Sr=(-.4,0,.9))),(.74,{}),d=.75),orbe(.44))
        else:
            pon('Attack',z((.28,dict(h=(0,-30,0),b=(-8,-34,0),t=(0,54,0),c=(0,.0,-.03),Hr=(-.40,1.22,.02),Dr=(-.6,.75,-.2),Sr=(-.7,-.5,0),qr=(1,1,1),hl=(.30,.86,.16),er=(-.9,.2,-.3))),(.44,{**ADL,**dict(h=(4,6,0),b=(12,10,0),t=(-10,-12,0),c=(0,-.10,.05),Hr=(-.18,1.0,.42),Dr=(.0,.25,1),Sr=(-1,0,0),ca=(12,0,0))}),(.58,dict(b=(16,36,0),t=(-12,-44,0),Hr=(.12,.86,.34),Dr=(.75,-.35,.55),Sr=(-.55,0,.75))),(.74,{}),d=.78),orbe(.44,3.2,.24,.3))
            pon('Attack2',z((.26,dict(h=(0,26,0),b=(14,34,0),t=(-6,-46,0),c=(0,-.12,0),Hr=(.12,.84,.34),Dr=(.75,-.4,.5),Sr=(-.5,0,.8),qr=(1,1,1),hl=(.34,.86,-.08))),(.46,{**ADR,**dict(h=(0,-8,0),b=(0,-10,0),t=(0,14,0),c=(0,-.04,.05),Hr=(-.18,1.04,.42),Dr=(-.05,.35,.95),Sr=(-1,0,0),ca=(12,0,0))}),(.60,dict(b=(-8,-34,0),t=(0,44,0),Hr=(-.44,1.18,.18),Dr=(-.7,.7,.25),Sr=(-.6,-.5,-.2))),(.74,{}),d=.76),orbe(.47,3.2,.24,.9))
    elif e=='estoque':
        pon('Attack',z((.26,dict(h=(0,-34,0),b=(-2,-24,0),t=(0,54,0),c=(0,-.06,-.06),Hr=(-.30,.98,-.06),Dr=(.05,.10,1),Sr=(-1,0,0),qr=(1,1,1),hl=(.28,.90,.22),er=(-.9,-.2,-.5))),(.42,{**ADR,**dict(h=(8,22,0),b=(8,24,0),t=(-8,-38,0),c=(0,-.12,.14),Hr=(-.06,1.02,.56),Dr=(.03,.04,1),hl=(.40,1.0,-.20),ca=(20,0,0),pe=(16,0,0))}),(.60,dict(c=(0,-.12,.13))),d=.55))
    elif e=='guadaña':
        def siega(k,d=.85):
            ang=lambda a:np.radians(a);D=lambda a,y:(np.sin(ang(a)),y,np.cos(ang(a)));S=lambda a:(k*np.cos(ang(a)),0,-k*np.sin(ang(a)));H=lambda a,y:A(.17*np.sin(ang(a))-.05,y,.24+.10*np.cos(ang(a)))
            def q(a,y,dy):d_=un(D(a,dy));h=H(a,y);return dict(Hr=tuple(h),Dr=tuple(d_),Sr=S(a),Hl=tuple(h-d_*.20+A(.03,0,.02)),Dl=(-.3,1,.2),Sl=(1,0,0))
            v=dict(qr=(1,1,1),ql=(1,1,1),er=(-.9,-.5,0),el=(.9,-.5,0))
            return z((.30,dict(h=(0,-32*k,0),b=(0,-40*k,0),t=(0,62*k,0),c=(0,-.05,-.02),**v,**q(-95*k,1.02,.12))),(.42,{**(ADL if k>0 else ADR),**dict(h=(4,-6*k,0),b=(8,-10*k,0),t=(-8,12*k,0),c=(0,-.12,.05)),**q(-35*k,.90,-.05)}),(.50,dict(h=(6,16*k,0),b=(10,18*k,0),t=(-10,-26*k,0),ca=(20,20*k,0),pe=(14,0,0),**q(25*k,.86,-.10))),(.60,dict(h=(4,34*k,0),b=(6,40*k,0),t=(-4,-62*k,0),**q(88*k,.90,.0))),(.74,q(100*k,.92,.04)),d=d)
        pon('Attack',siega(1));pon('Attack2',siega(-1))
        dosm=dict(qr=(1,1,1),ql=(1,1,1),el=(1,-.1,-.2),er=(-1,-.1,-.2))
        def cae(ts,d,sal=.10):a,b,c_=ts;h0=A(-.10,1.36,.10);h1=A(-.06,.92,.42);d0=un((0,.75,-.65));d1=un((0,-.12,1));return z(*([(.14,dict(c=(0,-.17,0),h=(12,0,0),b=(20,0,0),t=(-6,0,0)))] if a>.25 and d>1 else []),(a,dict(c=(0,sal,-.02),fl=(.14,.10+sal*1.3,.02),fr=(-.14,.10+sal*1.2,-.06),pl=(20,8,0),pr=(28,-10,0),h=(-6,0,0),b=(-14,0,0),t=(2,0,0),Hr=tuple(h0),Dr=tuple(d0),Sr=(0,.65,.75),Hl=tuple(h0-d0*.18+A(.16,0,0)),Dl=(-.3,1,.2),Sl=(1,0,0),ca=(20,0,0),**dosm)),(b,{**ADL,**dict(c=(0,-.18,.08),h=(18,0,0),b=(24,0,0),t=(-28,0,0),Hr=tuple(h1),Dr=tuple(d1),Sr=(0,-1,-.1),Hl=tuple(h1-d1*.18+A(.13,.0,0)),ca=(26,0,0),cb=(18,0,0),pe=(20,0,0))}),(c_,dict(c=(0,-.17,.08),ca=(0,0,0),cb=(6,0,0))),d=d)
        pon('Attack3',cae((.36,.52,.74),.9));pon('SpecialSkill',cae((.34,.56,.80),1.7,.05))
    elif e in('tijeras','dagas'):
        if e=='tijeras':
            am=dict(qr=(1,1,1),ql=(1,1,1))
            def cierra(d,a,b,c_):return z((a,dict(c=(0,-.05,-.03),h=(-2,0,0),b=(-8,0,0),t=(4,0,0),Hr=(-.40,.98,.18),Hl=(.40,.98,.18),Dr=(-.55,.15,.85),Dl=(.55,.15,.85),Sr=(-.8,0,-.5),Sl=(.8,0,-.5),**am)),(b,{**ADL,**dict(c=(0,-.10,.11),h=(8,0,0),b=(12,0,0),t=(-14,0,0),Hr=(-.05,.96,.42),Hl=(.05,1.0,.42),Dr=(.36,.04,.93),Dl=(-.36,.04,.93),Sr=(-.93,0,.36),Sl=(.93,0,.36),pe=(16,0,0))}),(b+.07,dict(Dr=(.20,.04,1),Dl=(-.20,.04,1))),(b+.14,dict(Dr=(.40,.04,.92),Dl=(-.40,.04,.92))),(c_,{}),d=d)
            pon('Attack',cierra(.68,.28,.46,.74));pon('SpecialSkill',cierra(1.7,.36,.54,.84))
        else:pon('Attack2',espejo(O['Attack']))
        if e=='tijeras':
            pa=dict(Dr=(.05,.05,1),Sr=(-1,0,0),Dl=(-.05,.05,1),Sl=(1,0,0),qr=(1,1,1),ql=(1,1,1))
            pon('Attack2',z((.16,dict(h=(0,-26,0),b=(2,-24,0),t=(0,42,0),c=(0,-.06,-.02),Hr=(-.26,.92,-.04),Hl=(.10,.98,.28),**pa)),(.32,{**ADR,**dict(h=(4,20,0),b=(8,28,0),t=(-8,-40,0),c=(0,-.09,.08),Hr=(-.04,.98,.48),Hl=(.28,.92,.02))}),(.54,{**ADL,**dict(h=(4,-20,0),b=(8,-28,0),t=(-8,40,0),c=(0,-.09,.10),Hl=(.04,1.02,.50),Hr=(-.28,.92,.02))}),(.70,{}),d=.72))
    elif e=='guitarra':
        F=un((.95,-.30,.10));lado=np.cross(F,Z);v=dict(Hr=(-.27,.96,.24),Dr=tuple(F),Sr=tuple(lado),qr=(1,1,1),ql=(1,1,1),Dl=(-.8,.3,.6),Sl=(.4,.9,0),er=(-.9,-.7,0),el=(1,-.1,-.4))
        up,dn=(.17,.98,.36),(.15,.76,.38);K=[(.14,dict(c=(0,-.06,0),h=(0,-10,0),b=(-4,-6,0),t=(-6,8,0),Hl=up,fl=(.17,.095,.08),fr=(-.17,.095,-.06),**v))]
        for i,t in enumerate((.22,.29,.36,.43)):K.append((t,dict(Hl=dn if i%2==0 else up,t=(8 if i%2==0 else -8,6,0),c=(0,-.09 if i%2==0 else -.04,0),pe=(0,0,0))))
        K+=[(.50,dict(Hl=(.30,1.36,.20),b=(-14,-4,0),t=(-14,0,0),c=(0,-.02,0),ql=(.6,.6,.6))),(.56,dict(Hl=(.14,.70,.36),ql=(1,1,1),b=(16,0,0),t=(12,0,0),c=(0,-.17,.02),fl=(.21,.095,.12),fr=(-.21,.095,-.10))),(.80,dict(Hl=(.24,.64,.24),t=(4,0,0),c=(0,-.14,.02)))]
        pon('SpecialSkill',z(*K,d=1.7))
    if e=='sarten':
        def huevo(u,G,B,t=.46):
            M,p=G['hand_R'];h=p+M@(B['tiro']-B['hand_R'])
            if u<t:return M,h,max(.001,sv(.04,.12,u))
            if not hasattr(huevo,'o'):huevo.o=h;huevo.M=M
            s=(u-t)/.26;return giro((1,0,0),-300*min(s,1))@huevo.M,huevo.o+A(0,.55*s-1.1*s*s,3.0*s),1. if s<.85 else max(.001,(1-s)/.15)
        pon('Attack3',z((.28,dict(h=(0,-22,0),b=(12,-16,0),t=(-8,30,0),c=(0,-.15,-.03),Hr=(-.30,.80,.16),Dr=(-.1,-.15,1),Sr=(-1,0,0),qr=(1,1,1),hl=(.30,.86,.16),er=(-.9,-.3,-.3))),(.44,{**ADR,**dict(h=(-4,8,0),b=(-8,12,0),t=(0,-16,0),c=(0,.0,.05),Hr=(-.16,1.10,.40),Dr=(0,.75,.75),ca=(12,0,0),pe=(-8,0,0))}),(.60,dict(Hr=(-.18,1.16,.36),Dr=(0,.95,.3))),d=.85),dict(tiro=huevo))
    if e in('latigo','yoyo','caña'):cuelga(e,O,z,pon,P)
    if e=='escudo':
        F=dict(ql=(1,1,1),el=(.9,-.4,-.2));U=(0,1,0)
        pon('Attack',z((.24,dict(h=(0,30,0),b=(2,26,0),t=(0,-46,0),c=(0,-.07,-.05),Hl=(.24,.94,.12),Dl=(.25,0,1),Sl=U,hr=(-.30,.84,.12),**F)),(.42,{**ADL,**dict(h=(8,-18,0),b=(12,-24,0),t=(-10,36,0),c=(0,-.11,.13),Hl=(.03,.97,.55),Dl=(0,.03,1),hr=(-.32,.80,-.16),ca=(16,0,0),pe=(14,0,0))}),(.58,dict(c=(0,-.11,.12))),d=.55))
        pon('Attack2',z((.26,dict(h=(0,-30,0),b=(0,-34,0),t=(0,56,0),c=(0,-.06,0),Hl=(-.12,1.0,.36),Dl=(-.9,0,.4),Sl=U,hr=(-.34,.80,-.06),**F)),(.44,{**ADR,**dict(h=(2,16,0),b=(4,26,0),t=(-4,-34,0),c=(0,-.09,.06),Hl=(.34,.98,.40),Dl=(.3,0,.95),ca=(14,-14,0))}),(.58,dict(b=(2,40,0),t=(-2,-50,0),Hl=(.54,1.0,.16),Dl=(.95,0,.35))),(.72,{}),d=.65))
        K=z((.16,dict(h=(0,34,0),b=(2,36,0),t=(0,-60,0),c=(0,-.07,-.04),Hl=(.44,.96,-.10),Dl=(.25,.96,0),Sl=(1,-.2,0),hr=(-.26,.92,.24),**F)),(.28,{**ADL,**dict(h=(4,-16,0),b=(10,-30,0),t=(-8,38,0),c=(0,-.09,.07),Hl=(.12,1.02,.50),Dl=(0,1,.05),Sl=(.6,0,.8),hr=(-.36,.86,-.10),ca=(14,0,0))}),(.44,dict(b=(8,-34,0))),(.62,dict(h=(0,4,0),b=(2,4,0),t=(-2,0,0),Hl=(.26,1.02,.36),c=(0,-.05,0))),(.74,dict(Hl=(.28,1.05,.42),Dl=(0,1,.2))),(.80,dict(Hl=(.32,1.02,.24),c=(0,-.06,-.03))),d=1.2)
        pl=lambda s,h:h+A(.7*np.sin(2*np.pi*s),.04*np.sin(np.pi*s),3.4*np.sin(np.pi*s)**.9)
        def disco(u,G,B):
            M,p=G['hand_L'];h=p+M@(B['arma_L']-B['hand_L'])
            if not .27<u<.74:return M,h,1.
            s=(u-.27)/.47;w=min(sv(0,.12,s),sv(1,.88,s));R=giro(Y,1440*s)@marco(Y,(0,0,1))@marco(*B['EJL']).T;return mezcla(M,R,w) if w<1 else R,h*(1-w)+w*pl(s,h),1.
        pon('Attack3',K,dict(arma_L=disco))
        pon('SpecialSkill',z((.14,dict(c=(0,-.19,0),h=(12,0,0),b=(20,0,0),t=(-10,0,0),Hl=(.10,.80,.40),Dl=(0,.1,1),Sl=U,hr=(-.27,.76,.20),**F)),(.34,dict(c=(0,.24,0),fl=(.14,.36,.04),fr=(-.14,.34,-.04),pl=(30,8,0),pr=(34,-8,0),h=(-6,0,0),b=(-12,0,0),t=(-4,0,0),Hl=(.05,1.50,.30),Dl=(0,.5,.8),hr=(-.10,1.30,.24),ca=(20,0,0),pe=(16,0,0))),(.55,dict(c=(0,-.24,.04),fl=(.18,.095,.16),fr=(-.17,.095,-.14),pl=(0,12,0),pr=(0,-26,0),h=(16,0,0),b=(22,0,0),t=(-28,0,0),Hl=(.06,.62,.50),Dl=(0,-.10,1),hr=(-.16,.80,.36),ca=(40,0,0),cb=(20,0,0),pe=(24,0,0))),(.82,dict(c=(0,-.22,.04),ca=(2,0,0),cb=(6,0,0),pe=(4,0,0))),d=1.7))
        q=O['Block']['q'];n=len(O['Block']['T'])
        for k,v in dict(Hl=(.02,.86,.44),Dl=(0,.04,1),Sl=U,ql=(1,1,1),hr=(-.20,.86,.24)).items():q[k]=np.repeat(A(*v)[None],n,0)
def cuelga(e,O,z,pon,P):
    """Armas con cuerda: látigo, yoyó y caña. «tiro» es la punta y «cuerda» el medio del látigo."""
    from scipy.interpolate import PchipInterpolator as PC
    def camino(K,gira=0.,t0=0.,t1=1.):
        """K: [(u, posición en el mundo o None = colgando de la mano)]"""
        T=[k for k,_ in K];W=PC(T,[0. if p is None else 1. for _,p in K]);Q=[p for _,p in K if p is not None];L=[];i=0
        for _,p in K:L.append(Q[min(i,len(Q)-1)] if p is None else p);i+=p is not None
        F=PC(T,np.array(L,float))
        def f(hueso):
            def g(u,G,B):
                M,p=G['hand_R'];h=p+M@(B[hueso]-B['hand_R']);w=float(np.clip(W(u),0,1));q=F(u)
                if e=='latigo':
                    a=p+M@(B['arma_R']-B['hand_R']);d0=un(M@(B['tiro']-B['cuerda']));d1=un(q-a+1e-6);from_=entre(d0,d1);R=mezcla(M,from_@M,w)
                else:R=giro((1,0,0) if e=='yoyo' else (0,1,0),gira*np.clip((u-t0)/(t1-t0),0,1))@mezcla(M,np.eye(3),w)
                return R,h*(1-w)+q*w,1.
            return g
        return f
    if e=='latigo':
        def lat(K):return dict(tiro=camino([(u,b) for u,a,b in K])('tiro'),cuerda=camino([(u,a) for u,a,b in K])('cuerda'))
        N=None;atras=dict(h=(0,-26,0),b=(-8,-24,0),t=(2,42,0),c=(0,-.03,-.05),Hr=(-.34,1.30,-.10),Dr=(-.1,.6,-.8),Sr=(-1,0,0),qr=(1,1,1),hl=(.30,.90,.22),er=(-1,.1,-.2));lant={**ADL,**dict(h=(6,12,0),b=(12,24,0),t=(-10,-30,0),c=(0,-.09,.08),Hr=(-.08,1.02,.44),Dr=(.0,.10,1),hl=(.38,.84,-.12),ca=(16,0,0),pe=(14,0,0))}
        pon('Attack',z((.28,atras),(.44,lant),(.62,dict(Hr=(-.10,.98,.40))),d=.75),lat([(0,N,N),(.12,(-.6,.9,.1),(-.7,.5,-.3)),(.28,(-.45,1.75,-.55),(-.6,1.6,-1.2)),(.38,(-.3,1.95,.30),(-.4,2.1,-.3)),(.45,(-.12,1.35,1.15),(-.1,1.35,1.9)),(.49,(-.08,1.10,1.40),(0,1.05,2.5)),(.62,(-.10,.70,1.0),(-.1,.30,1.7)),(.90,N,N),(1,N,N)]))
        pon('Attack2',z((.26,dict(h=(0,-30,0),b=(0,-40,0),t=(0,60,0),c=(0,-.05,-.02),Hr=(-.48,1.04,.0),Dr=(-.95,.1,-.1),Sr=(-.1,0,-1),qr=(1,1,1),hl=(.28,.90,.20))),(.44,{**ADL,**dict(h=(4,14,0),b=(8,20,0),t=(-6,-28,0),c=(0,-.09,.05),Hr=(-.08,.98,.42),Dr=(.1,.05,1),Sr=(-1,0,.1),ca=(14,14,0))}),(.58,dict(b=(4,40,0),t=(-2,-50,0),Hr=(.16,.98,.34),Dr=(.9,.05,.4),Sr=(-.4,0,.9))),(.74,{}),d=.75),lat([(0,N,N),(.24,(-1.1,.95,-.3),(-1.5,.8,-.8)),(.34,(-1.15,1.0,.5),(-1.9,.95,.2)),(.45,(-.3,1.0,1.3),(-.9,1.0,2.1)),(.52,(.45,1.0,1.25),(.5,1.0,2.4)),(.62,(1.05,.95,.7),(1.7,.9,1.2)),(.74,(.9,.7,.5),(1.4,.4,.8)),(.93,N,N),(1,N,N)]))
        pon('Attack3',z((.32,{**atras,**dict(c=(0,.10,-.02),fl=(.13,.24,.02),fr=(-.13,.22,-.10),pl=(30,8,0),pr=(40,-10,0),h=(-6,0,0),b=(-14,-6,0),t=(4,6,0),Hr=(-.20,1.40,.0))}),(.50,{**lant,**dict(c=(0,-.19,.08),h=(20,0,0),b=(26,6,0),t=(-30,-6,0),Hr=(-.08,.80,.44),Dr=(0,-.25,1))}),(.72,{}),d=.9),lat([(0,N,N),(.14,(-.6,1.0,.1),(-.7,.6,-.3)),(.32,(-.3,2.0,-.45),(-.4,2.1,-1.2)),(.42,(-.2,2.2,.4),(-.3,2.7,.2)),(.51,(-.05,.75,1.2),(0,.05,2.2)),(.72,(-.06,.35,1.1),(0,.05,2.0)),(.93,N,N),(1,N,N)]))
        K=[(0,N,N),(.12,(-.8,1.1,.2),(-1.2,1.0,.2))]
        for i in range(17):
            u=.16+.32*i/16;a=-np.pi/2+2*np.pi*2.25*i/16;K.append((u,(.85*np.sin(a+.35),1.75,.85*np.cos(a+.35)),(1.7*np.sin(a),1.65,1.7*np.cos(a))))
        K+=[(.56,(0,.8,1.2),(0,.05,2.4)),(.82,(0,.35,1.1),(0,.05,2.1)),(.96,N,N),(1,N,N)]
        g=[(.16+.08*i,dict(c=(0,-.02,0),b=(-4,0,0),t=(-6,0,0),Hr=(-.16+.07*np.sin(i*3.5),1.42,.16+.06*np.cos(i*3.5)),Dr=(.5*np.sin(i*3.5),1,.5*np.cos(i*3.5)),Sr=(-1,.2,0),qr=(1,1,1),hl=(.36,.90,.12),fl=(.15,.095,.08),fr=(-.15,.095,-.06),ca=(24,0,0),pe=(14,0,0))) for i in range(5)]
        pon('SpecialSkill',z(*g,(.56,{**lant,**dict(c=(0,-.18,.06),h=(16,0,0),b=(22,4,0),t=(-26,-4,0),Hr=(-.08,.80,.44),Dr=(0,-.2,1))}),(.82,{}),d=1.7),lat(K))
    if e=='yoyo':
        tira=dict(h=(0,-26,0),b=(-2,-20,0),t=(0,40,0),c=(0,-.04,-.03),Hr=(-.32,1.12,.02),Dr=(0,.6,-.5),Sr=(-1,0,0),qr=(1,1,1),hl=(.30,.90,.20),er=(-.9,-.2,-.4));da={**ADL,**dict(h=(4,10,0),b=(8,20,0),t=(-8,-24,0),c=(0,-.07,.07),Hr=(-.08,1.02,.46),Dr=(0,.3,1),hl=(.38,.90,-.08),ca=(14,0,0),pe=(12,0,0))}
        pon('Attack',z((.22,tira),(.36,da),(.62,dict(Hr=(-.10,1.04,.42))),(.72,dict(Hr=(-.14,1.12,.30))),d=.8),dict(tiro=camino([(0,None),(.20,(-.34,1.02,.04)),(.32,(-.14,1.02,.60)),(.48,(-.04,1.0,2.7)),(.54,(-.04,1.0,2.7)),(.70,(-.12,1.02,.50)),(.90,None),(1,None)],2880,.25,.72)('tiro')))
        cir=[(0,None),(.16,(-.40,.60,-.20))]+[(.24+.44*i/16,(-.16,1.12-1.25*np.cos(2*np.pi*1.5*i/16+.4)*.8,.36-1.45*np.sin(2*np.pi*1.5*i/16+.4)*-1)) for i in range(17)]+[(.92,None),(1,None)]
        pon('Attack2',z((.20,dict(c=(0,-.05,0),b=(4,-10,0),t=(-4,14,0),Hr=(-.20,1.06,.34),Dr=(0,1,.2),Sr=(-1,0,0),qr=(1,1,1),hl=(.32,.86,.10),fl=(.14,.095,.12),fr=(-.14,.095,-.10),er=(-1,-.2,-.2))),(.36,dict(Hr=(-.18,1.14,.38),c=(0,-.02,0))),(.52,dict(Hr=(-.18,1.04,.40),c=(0,-.07,0))),(.68,dict(Hr=(-.18,1.14,.36))),d=1.0),dict(tiro=camino(cir,3600,.2,.8)('tiro')))
        def ronda(t0,t1,v,r,y,fin_):return [(0,None),(t0-.06,(-.7,.95,.2))]+[(t0+(t1-t0)*i/20,(r*np.sin(-np.pi/2+2*np.pi*v*i/20),y,r*np.cos(-np.pi/2+2*np.pi*v*i/20))) for i in range(21)]+fin_+[(.94,None),(1,None)]
        def alto(ts):return [(t,dict(c=(0,-.03 if i%2 else 0,0),b=(-3,8 if i%2 else -8,0),t=(-6,0,0),Hr=(-.10+.07*(-1)**i,1.40,.14),Dr=(.2*(-1)**i,1,.1),Sr=(-1,0,0),qr=(1,1,1),hl=(.42,.94,.10),fl=(.15,.095,.06),fr=(-.15,.095,-.05),er=(-1,.0,-.2),ca=(14,0,0),pe=(10,0,0))) for i,t in enumerate(ts)]
        pon('Attack3',z(*alto((.18,.34,.50,.66)),d=1.1),dict(tiro=camino(ronda(.20,.76,2,1.6,1.05,[]),4320,.2,.8)('tiro')))
        pon('SpecialSkill',z(*alto((.16,.25,.34,.43)),(.56,{**da,**dict(c=(0,-.18,.06),h=(14,0,0),b=(22,6,0),t=(-26,-6,0),Hr=(-.06,.82,.46),Dr=(0,-.3,1))}),(.80,{}),d=1.7),dict(tiro=camino(ronda(.17,.46,2.5,1.7,1.45,[(.56,(0,.10,1.7)),(.70,(0,.10,1.7)),(.80,(-.1,.7,.6))]),7200,.15,.80)('tiro')))
    if e=='caña':
        at=dict(h=(0,-22,0),b=(-8,-20,0),t=(2,36,0),c=(0,-.03,-.05),Hr=(-.26,1.18,.02),Dr=(-.05,.75,-.75),Sr=(-1,0,0),qr=(1,1,1),hl=(.02,1.04,.20),er=(-1,-.1,-.2));de={**ADL,**dict(h=(6,8,0),b=(12,16,0),t=(-10,-20,0),c=(0,-.08,.07),Hr=(-.08,1.0,.42),Dr=(0,.35,1),hl=(.10,.86,.30),ca=(16,0,0),pe=(14,0,0))};N=None
        def pesca(K):return dict(tiro=camino(K)('tiro'))
        pon('Attack',z((.28,at),(.42,de),(.60,dict(Hr=(-.10,1.0,.40))),(.74,dict(Hr=(-.12,1.08,.32),Dr=(0,.8,.6))),d=.95),pesca([(0,N),(.14,(-.3,1.5,-.4)),(.28,(-.35,1.4,-1.2)),(.38,(-.2,2.3,-.1)),(.50,(0,1.0,3.2)),(.58,(0,.95,3.2)),(.76,(-.1,1.1,1.3)),(.94,N),(1,N)]))
        pon('Attack2',z((.26,dict(h=(0,-28,0),b=(0,-34,0),t=(0,54,0),c=(0,-.05,0),Hr=(-.42,1.0,.10),Dr=(-.9,.35,.1),Sr=(-.1,0,-1),qr=(1,1,1),hl=(.24,.90,.22))),(.46,{**ADL,**dict(h=(4,14,0),b=(8,24,0),t=(-6,-32,0),c=(0,-.09,.05),Hr=(-.06,.98,.42),Dr=(.2,.25,1),Sr=(-1,0,.2),ca=(14,14,0))}),(.60,dict(b=(4,40,0),t=(-2,-50,0),Hr=(.14,.98,.34),Dr=(.9,.3,.4),Sr=(-.4,0,.9))),(.74,{}),d=.8),pesca([(0,N),(.24,(-1.8,1.1,-.2)),(.36,(-1.9,1.0,.7)),(.48,(-.6,1.0,2.2)),(.55,(.5,1.0,2.2)),(.65,(1.7,1.0,1.0)),(.92,N),(1,N)]))
        pon('Attack3',z((.22,at),(.34,de),(.46,dict(Hr=(-.10,.96,.42),Dr=(0,.1,1),c=(0,-.12,.06))),(.62,{**ADR,**dict(h=(-8,0,0),b=(-18,0,0),t=(8,0,0),c=(0,-.06,-.08),Hr=(-.12,1.24,.12),Dr=(0,1,-.25),hl=(.06,1.0,.22),ca=(-6,0,0),pe=(-14,0,0))}),(.74,{}),d=1.05),pesca([(0,N),(.12,(-.3,1.5,-.4)),(.22,(-.35,1.4,-1.1)),(.30,(-.2,2.2,0)),(.42,(0,.08,2.4)),(.48,(0,.08,2.4)),(.58,(0,2.0,1.6)),(.66,(0,2.7,.2)),(.76,(-.1,2.0,-.3)),(.95,N),(1,N)]))
        pon('SpecialSkill',z((.14,dict(c=(0,-.15,0),h=(12,0,0),b=(18,0,0),t=(-6,0,0),hl=(.16,.80,.30),Hr=(-.22,.86,.26),Dr=(0,.5,.8),Sr=(-1,0,0),qr=(1,1,1))),(.32,{**at,**dict(c=(0,.03,-.02),b=(-14,-10,0),t=(-4,14,0),Hr=(-.20,1.32,.04))}),(.54,{**de,**dict(c=(0,-.16,.07),h=(14,0,0),b=(20,4,0),t=(-24,-4,0),Hr=(-.08,.88,.44),Dr=(0,.05,1))}),(.80,{}),d=1.7),pesca([(0,N),(.16,(-.3,1.2,.8)),(.32,(-.3,1.7,-1.2)),(.42,(-.2,2.8,.2)),(.56,(0,.08,2.2)),(.80,(0,.08,2.2)),(.95,N),(1,N)]))
def entre(a,b):
    v=np.cross(a,b);c=a@b
    if c<-.999:return giro(np.cross(a,[.3,1,.2]),180)
    K=A([0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]);return np.eye(3)+K+K@K/(1+c)
