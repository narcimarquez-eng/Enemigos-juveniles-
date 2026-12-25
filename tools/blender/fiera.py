# Cuerpos de animal: todo el cuerpo es un campo de volúmenes, cada músculo atado a su hueso, sobre el esqueleto original.
from seres import *
from seres import _luz_w
from bestias import _iris
from pelos import _hex
import sastre as _sa
E_,C_,curva=cz.E,cz.C,cz.curva;PV,TM,NK,HD='Pelvis_Chassis','Torso_Main','Neck_Assembly','Head_Helm_Assembly';AR,EL,LE,KN='Arm_Or_Foreleg_','Elbow_Joint_','Leg_','Knee_Hock_';TA,TB='Articulated_Tail','Tail_Mid_Tip'
def corta(P,n=2):
    """Curva suave por los puntos P."""
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];T=np.linspace(0,t[-1],n);Q=np.stack([np.interp(T,t,P[:,i]) for i in range(3)],1)
    for _ in range(max(2,n//4)):Q[1:-1]=.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    return Q
class Fiera(Sastre):
    def __init__(s,id):
        s.id=id;s.g=G(KIT+id+'_LOD1.glb');N,ib=bind(s.g);s.N=N;s.B={n:np.linalg.inv(m) for n,m in zip(N,ib)};s.C=list(range(len(N)));s.M=max(15,len(N));s.J={n:m[:3,3].copy() for n,m in s.B.items()};limpia();s.img=losetas();s.at=Atlas();s.ca=Cartas(s.at);s.pr=[];s.ms={};s.luces=[];s.lig=set();s.hd=HD;s.mb=MAND;s.rg=np.random.default_rng(5);s.H=HD;s.q=[];s.cz=[];s.sub_={};s.nk={};s.tapado=True;s.hx=.2
    def rig(s,h):
        if callable(h):return h
        w=np.zeros(s.M);w[s.N.index(h)]=1;return lambda V:np.tile(w,(len(V),1))
    def T(s,k,a,b=None,borde=None,**o):
        if k in('cuero','goma','pelaje','hierro','hueso'):o.setdefault('hueco',.32)
        if k=='hierro':o.setdefault('desgaste',.16)
        return super().T(k,a,b,borde,**o)
    def luz(s,g,h,color,fuerza=.55):s.luces.append(_luz_w(g,s.rig(h),color,fuerza))
    def mus(s,h,*L):s.q+=[(h,p) for x in L for p in (x if isinstance(x,list) else [x])]
    # -------------------------------------------------------- cuerpo de cuatro patas
    def cuadrupedo(s,pecho=(.21,.27),vientre=(.17,.20),grupa=(.18,.22),cruz=0.,cuello=(.19,.15),brazo=(.11,.075,.048),pierna=(.14,.085,.045),pata=(.065,.05,.095),dedos=4,baja=0.,corvejon=.13,largo=.0,garron=.62):
        J=s.J;P_,T_,N_,H_=(J[k]+[0,-baja,0] for k in(PV,TM,NK,HD));F=J[AR+'L'];S=J[EL+'L'];L=J[LE+'L'];K=J[KN+'L'];px,py=pecho;vx,vy=vientre;gx,gy=grupa;A_=np.array;zf=F[2]-.05;yc=F[1]+.10-py*.62-baja;yg=L[1]+.09-gy*.55-baja;yv=(yc+yg)/2+.02;s.yc=yc;s.py=py
        s.mus(TM,E_((0,yc,zf),(px,py,.34),.12),C_((0,yc+.02,zf-.22),(0,yv+.02,T_[2]-.05),py*.92,vy*1.04,.14,(px/py*1.02,1,1)),E_((0,yv,T_[2]-.16),(vx,vy,.40),.14),C_((0,yc+py*.80,zf),(0,yg+gy*.78,P_[2]+.05),.07,.07,.12))
        if cruz:s.mus(TM,E_((0,yc+py*.80+cruz*.5,zf-.04),(px*.62,.12+cruz*.6,.28),.16))
        s.mus(PV,E_((0,yg,P_[2]+.03),(gx,gy,.29),.14),E_((gx*.50,yg+.02,P_[2]-.14),(gx*.55,gy*.80,.16),.10,1))
        s.mus(NK,C_((0,N_[1]-.05-cuello[0]*.25,N_[2]-.16),tuple(H_+[0,-.03,-.09]),cuello[0],cuello[1]*.92,.12,(.88,1.05,1)))
        # delantera: paletilla, brazo, antebrazo, mano
        r0,r1,r2=brazo;pw,ph,pl=pata;mu=A_([S[0]*.98,ph*2.4,S[2]+.045]);x0=max(F[0],px*.62)
        s.mus(AR,E_((x0,F[1]+.02-baja*.5,F[2]-.03),(r0*.86,r0*1.80,r0*1.35),.045,1),C_((x0+.01,F[1]-.10,F[2]+.02),tuple(S+[0,.0,-.02]),r0,r1*1.10,.045,(.88,1,1.1),1),E_(tuple(S+[.005,.07,-.075]),(r1*.80,r1*1.55,r1*1.05),.03,1),E_((x0*.72,F[1]-.13-baja*.5,F[2]+.10),(r0*.62,r0*.85,r0*.70),.05,1))
        s.mus(EL,C_(tuple(S+[0,-.01,-.02]),tuple(mu),r1*1.05,r2,.04,(.95,1,1.1),1),E_(tuple(S*.72+mu*.28+[.006,0,.012]),(r1*.90,r1*1.6,r1*.98),.03,1))
        # trasera: muslo, corvejón, caña, pie
        q0,q1,q2=pierna;co=A_([K[0],max(.20,K[1]*.46),K[2]-corvejon*1.9]);pi_=A_([K[0],ph*2.0,co[2]+.10]);s.co=co
        s.mus(LE,E_((max(L[0],gx*.60),L[1]-.06-baja*.5,L[2]+.01),(q0*.86,q0*1.55,q0*1.45),.055,1),C_((max(L[0],gx*.60)+.01,L[1]-.12,L[2]+.05),tuple(K+[0,.02,.0]),q0*.98,q1*1.12,.05,(.80,1,1.1),1))
        s.mus(KN,C_(tuple(K+[0,0,-.01]),tuple(co),q1,q2*1.05,.05,(.86,1,1.12),1),E_(tuple(K*.6+co*.4+[0,.02,-.03]),(q1*.78,q1*1.45,q1*1.0),.03,1),C_(tuple(co),tuple(pi_),q2*1.02,q2*.98,.03,(.9,1,1),1),E_(tuple(co+[0,.02,-.02]),(q2*.7,q2*1.1,q2*.9),.03,1))
        s.pies={}
        for h,p,k in((EL,mu,1.),(KN,pi_,.92)):
            z=p[2];s.pies[h]=c0=A_([p[0],0,z+pl*.35])
            if dedos=='casco':s.mus(h,C_(tuple(p),(p[0],ph*1.5,z+.02),r2*1.05,r2*1.1,.03,(1,1,1),1))
            elif dedos=='elefante':s.mus(h,C_(tuple(p),(p[0],.03,z+.01),r2*1.0,pw*k,.05,(1,1,1.05),1),*[E_((p[0]+pw*.80*np.sin(a),.035,z+.01+pw*.95*np.cos(a)),(.030,.036,.026),.02,1) for a in(-.75,-.25,.25,.75)])
            else:
                s.mus(h,E_((p[0],ph*.95,z+pl*.30),(pw*.95*k,ph,pl*.85*k),.05,1),C_(tuple(p),(p[0],ph*1.1,z+pl*.10),r2,r2*1.05,.04,(1,1,1),1))
                s.mus(h,*[E_((p[0]+pw*.62*x*k,ph*.62,z+pl*(.98-.16*x*x)*k),(pw*.33*k,ph*.62,pl*.42*k),.022,1) for x in np.linspace(-1.15,1.15,dedos)])
        s.dat=(pw,ph,pl,dedos)
    # -------------------------------------------------------- dinosaurio o ave de dos patas
    def bipedo(s,pecho=(.16,.20),grupa=(.17,.20),cuello=(.11,.085),muslo=(.13,.075,.042),brazo=(.045,.032),pata=(.06,.035,.12),dedos=3,curva_=.06,mano=1.):
        J=s.J;P_,T_,N_,H_=(J[k] for k in(PV,TM,NK,HD));F=J[AR+'L'];S=J[EL+'L'];L=J[LE+'L'];K=J[KN+'L'];A_=np.array;px,py=pecho;gx,gy=grupa;s.yc=N_[1]-py*.35;s.py=py;s.hx=px
        s.mus(TM,E_((0,s.yc,(F[2]+T_[2])/2+.02),(px,py,.27),.12),C_((0,s.yc+py*.10,F[2]),(0,P_[1],P_[2]+.10),py*.86,gy*.86,.12,(px/py,1,1)));s.mus(PV,E_((0,P_[1],P_[2]),(gx,gy,.26),.12))
        m=(N_+H_)/2+[0,-curva_*.4,curva_];Q=corta([N_+[0,-.06,-.10],N_+[0,.05,.05],m,H_+[0,.0,-.04]],10);R=np.interp(np.linspace(0,1,10),[0,.3,1],[py*.85,cuello[0],cuello[1]])
        for i in range(9):s.mus(NK,C_(tuple(Q[i]),tuple(Q[i+1]),R[i],R[i+1],.03,(.9,1,1)))
        q0,q1,q2=muslo;pw,ph,pl=pata;co=A_([K[0],max(.24,K[1]*.40),K[2]-.24]);pi_=A_([K[0],ph*1.6,co[2]+.12]);s.co=co
        s.mus(LE,E_((max(L[0],gx*.72),L[1]-.08,L[2]+.03),(q0*.74,q0*1.7,q0*1.35),.06,1),C_((max(L[0],gx*.72)+.01,L[1]-.12,L[2]+.05),tuple(K+[0,.02,0]),q0*.92,q1*1.15,.05,(.8,1,1.1),1))
        s.mus(KN,C_(tuple(K),tuple(co),q1,q2*1.05,.04,(.86,1,1.1),1),E_(tuple(K*.68+co*.32+[0,.0,-.03]),(q1*.80,q1*1.7,q1*1.05),.04,1),C_(tuple(co),tuple(pi_),q2,q2*1.0,.03,(1,1,1),1))
        z=pi_[2];s.pies={KN:A_([K[0],0,z+pl*.35])};s.mus(KN,E_((K[0],ph*1.0,z+pl*.15),(pw*.62,ph*1.05,pl*.5),.04,1));an=np.linspace(-.52,.52,dedos);s.dedos=an
        for a in an:s.mus(KN,C_((K[0]+.4*pw*np.sin(a),ph*.95,z+pl*.2),(K[0]+pl*1.35*np.sin(a),ph*.60,z+pl*1.35*np.cos(a)),ph*.72,ph*.52,.02,(1,1,1),1))
        s.mus(KN,C_((K[0],ph*1.3,z-.01),(K[0]-.01,ph*.8,z-pl*.55),ph*.5,ph*.36,.02,(1,1,1),1));s.dat=(pw,ph,pl,dedos)
        if brazo:
            r0,r1=brazo;x0=max(F[0]*.9,px*.72);d=S-F;d/=np.linalg.norm(d);m_=S+A_([0,-.03,.13])*mano;s.mano=m_;s.mus(AR,E_((x0,F[1],F[2]),(r0*1.3,r0*1.8,r0*1.6),.05,1),C_((x0,F[1],F[2]),tuple(S),r0,r1*1.1,.03,(1,1,1),1));s.mus(EL,C_(tuple(S),tuple(m_),r1*1.1,r1*.75,.02,(1,1,1),1))
            for a in(-.4,.1,.6):s.mus(EL,C_(tuple(m_),tuple(m_+A_([.05*np.sin(a),-.025,.055])*mano),r1*.45,r1*.32,.012,(1,1,1),1))
    def garras2(s,mat,L=.06,r=.013,hoz=0,manos=.045):
        """Garras de ave o dinosaurio; hoz: el dedo interior levanta una garra curva."""
        pw,ph,pl,d=s.dat
        for q,sg in(('L',1),('R',-1)):
            c=s.pies[KN];z=c[2]-pl*.35;G_=[]
            for i,a in enumerate(s.dedos):
                b=np.array([sg*(c[0]+pl*1.35*np.sin(a)),ph*.62,z+pl*1.35*np.cos(a)]);u=np.array([sg*np.sin(a),0,np.cos(a)])
                if hoz and i==0:G_.append(tubo([b+[0,ph*.3,0],b+u*hoz*.35+[0,hoz*.75,0],b+u*hoz*.85+[0,hoz*.75,0],b+u*hoz*1.1+[0,hoz*.15,0]],[r*1.3,r*1.2,r*.8,.001],7,arr=(1,0,0)))
                else:G_.append(tubo([b,b+u*L*.5+[0,L*.10,0],b+u*L+[0,-ph*.55,0]],[r,r*.85,.001],7,arr=(1,0,0)))
            s.pieza('garras'+q,une(*G_),mat,s.rig(KN+q),170)
            if manos:s.pieza('manos'+q,une(*[tubo([(b_:=(s.mano+np.array([.05*np.sin(a),-.025,.055]))*[sg,1,1]),b_+np.array([sg*np.sin(a)*.2,-.10,.9])*manos*.6,b_+np.array([sg*np.sin(a)*.3,-.75,1.])*manos],[r*.7,r*.6,.001],6,arr=(1,0,0)) for a in(-.4,.1,.6)]),mat,s.rig(EL+q),110)
    def escudos(s,sel,mat,L,an,sep,alza=.25,comba=.35,n=900,nom='placas',tris=5,dir_=(0,-.25,-1),fl=None,punta=.6,pat=None):
        """Escamas o placas sueltas solapadas, cada una sobre la piel y apuntando hacia atrás."""
        I=np.where(sel(s.V,s.NV))[0];s.rg.shuffle(I);kd=[];K=[];celda={}
        for i in I:
            p=s.V[i];g=tuple((p//sep).astype(int));v=[j for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) for j in celda.get((g[0]+a,g[1]+b,g[2]+c),())]
            if all((p-s.V[j])@(p-s.V[j])>sep*sep for j in v):K.append(i);celda.setdefault(g,[]).append(i)
            if len(K)>=n:break
        G_=[];W0=s.pesa(s.V[K]);wv=[];bo=[]
        for k,i in enumerate(K):
            p=s.V[i];nn=s.NV[i];d=np.array(fl(p,nn) if fl else dir_,float);d=d-nn*(d@nn);d/=np.linalg.norm(d)+1e-9;x=np.cross(nn,d);f=s.rg.uniform(.9,1.1);l=(L(p) if callable(L) else L)*f;w=(an(p) if callable(an) else an)*f;R=[]
            for u in np.linspace(0,1,6):
                ww=w*(np.sqrt(max(0,1-((u-.38)/.64)**2))**punta if u>.38 else .75+.25*u/.38)+1e-4;R.append([p-nn*.004+d*l*(u-.25)+x*ww*t+nn*(alza*l*u+comba*w*(1-t*t)) for t in np.linspace(-1,1,5)])
            g=anillos(R,False);G_.append(g if np.cross(g[0][11]-g[0][6],g[0][7]-g[0][6])@nn>0 else gira(g));bo.append(np.repeat(np.linspace(0,1,6),5))
        tot=une(*G_);kv=KDTree(len(tot[0]));[kv.insert(Vector(x),j) for j,x in enumerate(tot[0])];kv.balance();o=s.pieza(nom,tot,mat,lambda X:W0[[kv.find(Vector(x))[1]//30 for x in X]],len(K)*tris,1.2);b=np.concatenate(bo);bordea(o,np.clip((b-.72)*5,0,1));return len(K)
    def garras(s,mat,L=.05,r=.011,curv=.5):
        pw,ph,pl,d=s.dat
        for h,k in((EL,1.),(KN,.92)):
            for q,sg in(('L',1),('R',-1)):
                c=s.pies[h];z=c[2]-pl*.35;G_=[]
                for x in np.linspace(-1.15,1.15,d):b=np.array([sg*c[0]+pw*.62*x*k,ph*.72,z+pl*(1.28-.16*x*x)*k]);G_.append(tubo([b,b+[0,L*.10,L*.45],b+[0,-L*curv*.5,L*.85],b+[0,-min(L*curv*1.3,ph*.66),L]],[r,r*.95,r*.6,.0008],7,arr=(1,0,0)))
                s.pieza('garras'+h+q,une(*G_),mat,s.rig(h+q),60*d)
    def cascos(s,mat,r=.062,alto=.085,hend=False):
        for h in(EL,KN):
            for q,sg in(('L',1),('R',-1)):
                c=s.pies[h]*[sg,1,1];z=c[2]-s.dat[2]*.35;an=lambda y,k,dz:[np.array([c[0]+r*k*np.sin(a),y,z+dz+r*k*1.12*np.cos(a)*(1.12 if np.cos(a)>0 else .88)]) for a in np.linspace(0,2*pi,24,endpoint=False)];g=anillos([an(alto,.05,.02),an(alto,.80,.02),an(alto*.9,.86,.022),an(.008,1.08,.045),an(.001,1.04,.045),an(.001,.05,.045)][::-1]);nn=np.cross(g[0][24*2]-g[0][24],g[0][25]-g[0][24]);s.pieza('casco'+h+q,g if nn@(g[0][24]-c)>0 else gira(g),mat,s.rig(h+q),110)
    def cola_(s,pts,radios,k=.010,n=12):
        """Cola carnosa; la mitad final va con el segundo hueso."""
        Q=corta(pts,n);t=np.linspace(0,1,n);R=np.interp(t,np.linspace(0,1,len(radios)),radios);z=s.J[TB] if TB in s.N else Q[-1];i0=int(np.argmin(np.linalg.norm(Q-z,axis=1)));s.Qc=Q;s.Rc=R
        for i in range(n-1):s.mus(TA if i<i0 or TB not in s.N else TB,C_(tuple(Q[i]),tuple(Q[i+1]),R[i],R[i+1],k))
    def cara(s,nom,U,sube=.05,pasa=.04,gira_=0.):
        """Cabeza de cabezas.py en metros: U es la media altura del cráneo."""
        c,j,o=getattr(cz,nom)();s.U=U;s.O=s.J[HD]+[0,sube,pasa];ca,sa=np.cos(gira_),np.sin(gira_);s.RG=R=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]);s.P=lambda x,y,z:s.O+R@np.array([x,y,z],float)*U;s.ojos=o;f=lambda p:s._mete(p,U)
        s.cz=[f(p) for p in c];s.mj=[f(p) for p in j or []]
    def _mete(s,p,U):
        # la rotación se aplica a los centros; los radios quedan en los ejes de la cabeza
        if p[0]=='E':return('E',s.P(*p[1]),p[2]*U,p[3]*U,p[4],p[5])
        a,b,r0,r1,q=p[1];return('C',(s.P(*a),s.P(*b),r0*U,r1*U,q),None,p[3]*U,p[4],p[5])
    # -------------------------------------------------------- malla
    def pesa(s,V,tau=.035,quita=()):
        """Peso de cada hueso según lo cerca que quedan sus volúmenes."""
        V=np.asarray(V,float);D=np.full((len(V),s.M),9.);K={}
        for h,p in s.q+[(HD,p) for p in s.cz]:K.setdefault(h,[]).append(p)
        for h,L in K.items():
            if h in quita:continue
            if h[-1]=='_':
                for q,sg in(('L',1),('R',-1)):D[:,s.N.index(h+q)]=np.min([_dk(p,V*[sg,1,1]) for p in L if not p[5]],0)+np.maximum(-V[:,0]*sg,0)*2
            else:D[:,s.N.index(h)]=np.min([np.minimum(_dk(p,V),_dk(p,V*[-1,1,1])) if p[4] else _dk(p,V) for p in L if not p[5]],0)
        w=np.exp(-(D-D.min(1,keepdims=True))/tau);w[w<.02]=0;return w/w.sum(1,keepdims=True)
    def modela(s,mat,paso=.013,fino=.0065,tris=(5200,3400),rel=None,relc=None,corte=.35,pat=None,pat2=None,luz=None,suelo=True,tau=.035,uvk=1.):
        """Une cuerpo y cabeza en un solo campo; la cabeza se malla más fina y encaja justo en el corte."""
        L=[p for _,p in s.q]+s.cz;H_=s.J[HD];N_=s.J[NK] if NK in s.N else s.J[TM];n=(s.O-N_);n/=np.linalg.norm(n);c0=N_+(s.O-N_)*corte;lado=lambda X:(X-c0)@n;s.lado=lado;RP=(lambda f,g:(lambda P_:(f(P_) if f else 0)+(g(P_)*np.clip(((P_-c0)@n)*14,0,1) if g else 0)))(rel,relc) if rel or relc else None;out=[]
        def pedazo(L_,h,cab):
            V,F=_malla(L_,h,RP);X=V[F].mean(1);d=lado(X);en=np.zeros(len(F),bool);J_=np.where(d>-h*.2)[0];X=np.abs(X[J_]*[1,0,0])+X[J_]*[0,1,1]
            dp=np.min([_dk(p,X) for q,p in s.q if q[-1]=='_'],0);dc=np.min([_dk(p,X) for q,p in s.q if q in(NK,TM)]+[_dk(p,X) for p in s.cz if not p[5]],0);en[J_]=(dp<dc)&(dp<.03)
            if en.any() and not cab:print('patas por delante del corte',en.sum())
            F=F[(d>-h*.2)&~en if cab else (d<=h*.2)|en];u,iv=np.unique(F,return_inverse=True);return V[u],iv.reshape(-1,3)
        ce=[p for h,p in s.q if h in(NK,TM)]+s.cz
        for nom,(V,F),t in(('cuerpo',pedazo(L,paso,False),tris[0]),('cabeza',pedazo(ce,fino,True),tris[1])):
            if suelo:V[:,1]=np.maximum(V[:,1],0)
            o=s.pieza(nom,(V,F.tolist(),_caja(V,F,uvk)),mat,lambda X:s.pesa(X,tau),t,1.7 if nom=='cabeza' else 1.);nn=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('normal',nn);nn=a2(nn.reshape(-1,3));out.append((V,nn))
            for f,k in((pat,'borde'),(pat2,'borde2'),(luz,'luz')):
                if f:bordea(o,np.clip(f(V,nn),0,1),k)
        s.V=np.concatenate([a for a,_ in out]);s.NV=np.concatenate([b for _,b in out]);s.ncab=len(out[0][0]);s.b=BVHTree.FromPolygons([Vector(x) for x in out[0][0]],[list(p.vertices) for p in s.pr[-2][0].data.polygons]);s.mat_=mat;v,q=_malla([p for h,p in s.q if h in(PV,TM,NK)],.02);s.bt=BVHTree.FromPolygons([Vector(x) for x in v],q.tolist())
        if luz:LUZ.append(1)
        reloj('malla %d'%len(s.V))
    def quijada(s,mat,boca=None,lengua=None,tris=700,pat=None,pat2=None,luz=None,abre=0.,rel=None):
        V,F=_malla(s.mj,.0065,rel);o=s.pieza('mandibula',(V,F.tolist(),_caja(V,F)),mat,s.rig(MAND),tris,1.6);nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);nn=a2(nn.reshape(-1,3))
        for f,k in((pat,'borde'),(pat2,'borde2'),(luz,'luz')):
            if f:bordea(o,np.clip(f(V,nn),0,1),k)
        s.VJ=V
    def ojo(s,color,hue='r',fuerza=0,ab=.46,ira=.34,lid=None):
        """Globo ocular con iris, pupila y borde oscuro; con fuerza>0 además brilla."""
        ne=s.T('laca','#0a0808',rug=.12);P=s.P;U=s.U
        for (p,r) in s.ojos:
            for k in(1,-1):
                c=P(p[0]*k,p[1],p[2]);d=s.RG@np.array([k*.74,.06,.66]);d/=np.linalg.norm(d)
                if fuerza:s.luz(bola(c,r*U,16,10),s.hd,color,fuerza)
                else:s.pieza('globo%d'%k,bola(c,r*U,18,12),s.T('laca','#2a1c14',rug=.15),s.rig(s.hd),130);s.pieza('iris%d'%k,_iris(c,r*U*1.01,d,.80,.80),s.T('laca',color,rug=.10,desgaste=0),s.rig(s.hd),50)
                if not fuerza:s.pieza('pupila%d'%k,_iris(c,r*U*(1.02 if fuerza else 1.035),d,*{'r':(.42,.42),'v':(.17,.66),'h':(.62,.20)}[hue]),ne,s.rig(s.hd),40)
                for ax,co,nm in(([-k*ira,1.,.10],ab,'a'),([k*.10,-1.,.05],.62,'b')):
                    ax=s.RG@np.array(ax);ax/=np.linalg.norm(ax);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(ax,u);th=math.acos(co);L=[[c+r*U*(1.13+.05*(t>.9))*(ax*np.cos(th*t)+np.sin(th*t)*(u*np.cos(h)+w*np.sin(h))) for h in np.linspace(0,2*pi,28,endpoint=False)] for t in np.linspace(.02,1,9)];g=anillos(L);n_=np.cross(g[0][28*5]-g[0][28*4],g[0][28*4+1]-g[0][28*4]);o=s.pieza('parp%s%d'%(nm,k),g if n_@(g[0][28*4]-c)>0 else gira(g),lid or s.mat_,s.rig(s.hd),90,1.4);bordea(o,(np.repeat(np.linspace(0,1,9),28)>.8)*1.,'borde2');modif(o,'SOLIDIFY',thickness=r*U*.14,offset=-1);aplica(o)
    def otra(s,nom,hueso,U,O,mat,gi=0.,gy=0.,cuello=None,R=None,tris=1500,pat=None,pat2=None,luz=None,rel=None,paso=.0075,abre=.0):
        """Cabeza de más (hidra, quimera…) con su cuello, atada a un solo hueso. Después: ojo, boca, dientes… y s.vuelve()."""
        s.orig=getattr(s,'orig',None) or (s.O,s.U,s.RG,s.ojos);c,j,s.ojos=getattr(cz,nom)();s.U=U;s.O=np.array(O,float);ca,sa=np.cos(gi),np.sin(gi);cy,sy=np.cos(gy),np.sin(gy);s.RG=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]]);s.P=lambda x,y,z:s.O+s.RG@np.array([x,y,z],float)*s.U;s.hd=s.mb=hueso
        L=[]
        for p in c:  # sin espejo del mundo: cada lado se calcula por su cuenta
            for k in((1,-1) if (p[4]) else (1,)):
                if p[0]=='E':q=('E',np.array([k*p[1][0],*p[1][1:]]),*p[2:])
                else:a,b,r0,r1,e=p[1];q=('C',(np.array([k*a[0],*a[1:]]),np.array([k*b[0],*b[1:]]),r0,r1,e),*p[2:])
                q=s._mete(q,U);L.append((*q[:4],0,q[5]))
        if cuello is not None:
            Q=corta(cuello,14);r=np.interp(np.linspace(0,1,14),np.linspace(0,1,len(R)),R);L=[C_(tuple(Q[i]),tuple(Q[i+1]),r[i],r[i+1],.012) for i in range(13)]+L;s.cu2=Q
        V,F=_malla(L,paso,rel);k=len(s.pr);o=s.pieza('cab%d'%k,(V,F.tolist(),_caja(V,F)),mat,s.rig(hueso),tris,1.5);ms=[(o,V)]
        if j:
            J=[]
            for p in j:
                for k_ in((1,-1) if p[4] else (1,)):
                    if p[0]=='E':q=('E',np.array([k_*p[1][0],*p[1][1:]]),*p[2:])
                    else:a,b,r0,r1,e=p[1];q=('C',(np.array([k_*a[0],*a[1:]]),np.array([k_*b[0],*b[1:]]),r0,r1,e),*p[2:])
                    if abre:
                        t=np.array([[1,0,0],[0,np.cos(abre),-np.sin(abre)],[0,np.sin(abre),np.cos(abre)]]);pv=np.array([0,-.35,.0]);g=lambda x:pv+t@(np.array(x)-pv);q=(q[0],g(q[1]) if q[0]=='E' else (g(q[1][0]),g(q[1][1]),*q[1][2:]),*q[2:])
                    q=s._mete(q,U);J.append((*q[:4],0,q[5]))
            VJ,FJ=_malla(J,paso);ms.append((s.pieza('mand%d'%k,(VJ,FJ.tolist(),_caja(VJ,FJ)),mat,s.rig(hueso),tris//5,1.5),VJ))
        for o,V in ms:
            nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);nn=a2(nn.reshape(-1,3))
            for f,n_ in((pat,'borde'),(pat2,'borde2'),(luz,'luz')):
                if f:bordea(o,np.clip(f(V,nn),0,1),n_)
        o,V=ms[0];nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);s.V2,s.N2=V,a2(nn.reshape(-1,3))
    def vuelve(s):s.O,s.U,s.RG,s.ojos=s.orig;s.hd,s.mb=HD,MAND
    # -------------------------------------------------------- pelo, púas, ropa
    def manto(s,sel,n,L,tono,an=.05,alza=.35,pre='p',baja=.35,atras=1.,sep=.004,y=384,seg=3,fl=None,ralo=.4,cae=.0,sobre=None):
        """Mechones peinados hacia atrás y abajo siguiendo la superficie."""
        if pre not in s.nk:s.tonos(*tono,95,pre,0,4,ralo,7,y)
        V_,N_=sobre[:2] if sobre else (s.V,s.NV);Q=(V_-s.O)@s.RG/s.U;I=np.where(sel(V_,N_)&~((Q[:,1]>.55)&(np.abs(Q[:,0])>.34)&(np.abs(Q[:,2])<.42)))[0]
        if not len(I):return
        I=s.rg.choice(I,min(n,len(I)),False);W=s.rig(sobre[2])(V_[I]) if sobre else s.pesa(V_[I])
        for i,w in zip(I,W):
            p=V_[i];nn=N_[i];d=np.array(fl(p,nn) if fl else [0,-baja,-atras],float);d=d-nn*(d@nn);d/=np.linalg.norm(d)+1e-9;d=d+nn*alza+s.rg.normal(0,.12,3);d/=np.linalg.norm(d);l=s.rg.uniform(*L);q=p+nn*sep;Q=[q+d*l*t-np.array([0,cae*t*t*l,0])-nn*alza*.35*l*t*t for t in np.linspace(0,1,seg)];lat=np.cross(d,nn)+s.rg.normal(0,.25,3);s.ca.carta(np.array(Q),lat,np.interp(np.linspace(0,1,seg),[0,.5,1],[an*.8,an,an*.75]),s._m(pre),w,p-nn*.12)
    def puas(s,sel,n,L,r,mat,alza=.8,dir_=(0,.2,-1),tris=None,m=5,nom='puas',sep=0,banda=None):
        I=np.where(sel(s.V,s.NV))[0];s.rg.shuffle(I);K=[]
        for i in I:
            if len(K)>=n:break
            if not sep or all(np.linalg.norm(s.V[i]-s.V[j])>sep for j in K[-400:]):K.append(i)
        G_=[];WW=[]
        for i in K:
            nn=s.NV[i];d=nn*alza+np.array(dir_,float)*(1-alza*.5)+s.rg.normal(0,.06,3);d/=np.linalg.norm(d);l=s.rg.uniform(*L)*(banda(s.V[i]) if banda else 1);p=s.V[i]-nn*.01;G_.append(tubo([p,p+d*l*.35,p+d*l],[r,r*.9,.0008],m,arr=(.3,1,.1)))
        w=s.pesa(s.V[K]);nv=len(G_[0][0]);kd=KDTree(len(K));[kd.insert(Vector(s.V[i]),j) for j,i in enumerate(K)];kd.balance()
        tot=une(*G_);kv=KDTree(len(tot[0]));[kv.insert(Vector(x),j) for j,x in enumerate(tot[0])];kv.balance();return s.pieza(nom,tot,mat,lambda X:w[[kv.find(Vector(x))[1]//nv for x in X]],tris or n*2*m,1.2)
    def anillo_(s,z,a,yc=None):
        """Punto y normal de la piel del tronco en el plano z, con ángulo a desde arriba."""
        o=np.array([0,s.yc if yc is None else yc,z]);d=np.array([np.sin(a),np.cos(a),0]);R=[]
        for b,e in((s.b,0),(s.bt,.045)):h=b.ray_cast(Vector(o),Vector(d));R.append((h[3] if h[0] is not None else 9)+e)
        m=min(R);return o+d*(m if m<2 else s.py),d
    def manta(s,nom,mat,z0,z1,ang,off=.02,tris=420,nz=26,na=48,ondas=.006,borde=.06,vuelo=0.,lam=0,rasga=0.,gros=.007,W=None,fl=None):
        """Paño, coraza o silla sobre el lomo, de z0 (delante) a z1, colgando hasta el ángulo ang por cada lado."""
        L=[]
        for i,t in enumerate(np.linspace(0,1,nz)):
            R=[]
            for a in np.linspace(-ang,ang,na):
                z=z0+(z1-z0)*t;x,d=s.anillo_(z,a);e=off+ondas*np.sin(a*16+t*3)*abs(a/ang)+vuelo*max(0,abs(a/ang)-.55)**1.5+(.016*(1-(t*lam)%1) if lam else 0);R.append(x+d*e)
            L.append(R)
        L=np.array(L)
        for _ in range(3):L[:,1:-1]=.5*L[:,1:-1]+.25*(L[:,:-2]+L[:,2:]);L[1:-1]=L[1:-1]*(1 if lam else .5)+(0 if lam else .25)*(L[:-2]+L[2:])
        if rasga:
            for j in(0,-1):L[:,j]+= (L[:,1 if j==0 else -2]-L[:,j])*(s.rg.uniform(0,3,nz)*rasga)[:,None]
        g=anillos(L,False);n=np.cross(g[0][na*3+na//2]-g[0][na*2+na//2],g[0][na*2+na//2+1]-g[0][na*2+na//2]);o=s.pieza(nom,g if n[1]>0 else gira(g),mat,W or (lambda X:s.pesa(X,.06,(AR,EL,LE,KN,NK,HD))),tris,1.3);t=np.repeat(np.linspace(0,1,nz),na);u=np.abs(np.tile(np.linspace(-1,1,na),nz));bordea(o,((t<borde)|(t>1-borde)|(u>1-borde*1.2)|((lam>0)&((t*lam)%1>.86)))*1. if fl is None else fl(t,u));modif(o,'SOLIDIFY',thickness=gros,offset=-1);aplica(o);return o
    def cincha(s,nom,mat,z,ancho=.035,off=.014,tris=170,W=None,a0=-pi,a1=pi,gros=.008):
        """Correa que rodea el tronco en el plano z."""
        n=56;L=[]
        for dz in np.linspace(-.5,.5,4):L.append([x+d*off for a in np.linspace(a0,a1,n) for x,d in[s.anillo_(z+dz*ancho,a)]])
        L=np.array(L)
        for _ in range(4):L[:,1:-1]=.5*L[:,1:-1]+.25*(L[:,:-2]+L[:,2:])
        L[:,0]=L[:,-1]=(L[:,0]+L[:,-1])/2 if a1-a0>6.2 else L[:,0];g=anillos(L,False);v=g[0];nn=np.cross(v[n+n//2]-v[n//2],v[n//2+1]-v[n//2]);o=s.pieza(nom,g if nn@(v[n//2]-[0,s.yc,z])>0 else gira(g),mat,W or (lambda X:s.pesa(X,.06,(AR,EL,LE,KN,NK,HD))),tris,1.3);modif(o,'SOLIDIFY',thickness=gros,offset=-1);aplica(o);return o
    def collar_(s,mat,t=.45,r=.03,k=1.12,nom='collar',tris=260,pinchos=None,np_=12,L=.07,plano=1.):
        """Aro alrededor del cuello, a la altura t entre cuello y cabeza."""
        a=s.J[NK];b=s.O;c=a+(b-a)*t;ax=(b-a)/np.linalg.norm(b-a);u=np.array([1.,0,0]);v=np.cross(ax,u);R=[]
        hs=np.linspace(0,2*pi,40,endpoint=False)
        for h in hs:
            d=u*np.sin(h)+v*np.cos(h);h_=s.bt.ray_cast(Vector(c),Vector(d));R.append(h_[3] if h_[0] is not None else np.nan)
        R=np.array(R);R=np.where(np.isnan(R),np.nanmedian(R),R);R=np.minimum(R,np.median(R)*1.12)
        for _ in range(6):R=.5*R+.25*(np.roll(R,1)+np.roll(R,-1))
        P_=[c+(u*np.sin(h)+v*np.cos(h))*(x*k) for h,x in zip(hs,R)];W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN));s.pieza(nom,tubo(P_,r,9,True,arr=ax,plano=plano),mat,W,tris)
        if pinchos:s.pieza(nom+'p',une(*[tubo([P_[i],P_[i]+(P_[i]-c)/np.linalg.norm(P_[i]-c)*L],[r*.55,.001],7,arr=ax) for i in range(0,40,40//np_)]),pinchos,W,26*np_)
        return np.array(P_),c,ax
    # -------------------------------------------------------- remate
    def acaba(s,S=1024,extr=.014):
        reloj('modelado %d'%sum(o['tris'] for o,_,_ in s.pr))
        if os.environ.get('SECO'):os._exit(0)
        if RAP:S=512
        usa('ecolor');s.bajas=[]
        for o,W,k in s.pr:
            b=baja(o,o['tris']);capas_uv(b);edita([b],lambda:bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0,area_weight=.3,scale_to_bounds=False));m=b.data;ar=sum(p.area for p in m.polygons);uv=np.empty(len(m.loops)*2);m.uv_layers['final'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);au=0
            for p in m.polygons:q=uv[list(p.loop_indices)];x,y=q[:,0],q[:,1];au+=abs(x@np.roll(y,1)-y@np.roll(x,1))/2
            m.uv_layers['final'].data.foreach_set('uv',(uv*math.sqrt(ar/max(au,1e-9))*k).ravel());s.bajas.append((o,b,W))
        edita([b for _,b,_ in s.bajas],lambda:bpy.ops.uv.pack_islands(margin=.003,rotate=True,scale=True));gr=s.grupos();reloj('uv y %d grupos de %d'%(len(gr),len(s.bajas)));s.tr=hornea([(o,b) for o,b,_ in s.bajas],S,'t_'+s.id,extr,grupos=gr);reloj('horneado')
    def fin(s,S=1024):
        s.acaba(S);h=s.J[HD];print('cara %.3f %.3f'%(s.O[1],s.O[2]));
        for red in(0,.22):s._sale('n_'+s.id+('_2' if red else '')+'.glb',red)
    def _sale(s,out,red):
        J=lambda im,q=90:(lambda b:(im.save(b,'JPEG',quality=q),('image/jpeg',b.getvalue()))[1])(io.BytesIO());ab=lambda f,k=1:(lambda i:i.resize((i.width//((2 if red else 1)*k),)*2,Image.LANCZOS) if red or k>1 else i)(Image.open(f).convert('RGB'));T=lambda i:{'index':i};PN=lambda a:(lambda b:(Image.fromarray(a).save(b,'PNG'),('image/png',b.getvalue()))[1])(io.BytesIO())
        im=[J(ab(s.tr[0])),J(ab(s.tr[2]),88),J(ab(s.tr[1]),82)];M=[dict(name=s.id+'_ropa',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=T(0),metallicRoughnessTexture=T(2),metallicFactor=1,roughnessFactor=1),normalTexture=T(1))]
        if LUZ:im.append(J(ab(s.tr[3],2),86));M[0].update(emissiveTexture=T(3),emissiveFactor=[1,1,1])
        nt=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons);bj=[(o,baja(b,max(12,nt(b)*red)),W) for o,b,W in s.bajas if nt(b)>30] if red else s.bajas;L=[dict(s.junta([saca(b,W(verts(b))) for _,b,W in bj]),mat=0)]
        if s.ca.L:ca=s.ca.poda() if red else s.ca;L.append(dict(ca.saca(),mat=len(M)));M.append(dict(name=s.id+'_pelo',doubleSided=True,alphaMode='MASK',alphaCutoff=.42,pbrMetallicRoughness=dict(baseColorTexture=T(len(im)),metallicFactor=0,roughnessFactor=.68)));im.append(('image/png',s.at.png(512 if red else 0)))
        if s.luces:
            K=sorted({x[1:] for x in s.luces});n=len(K);p1=np.zeros((4,4*n,3),'u1');p2=p1.copy()
            for i,(c,f) in enumerate(K):h=_hex(c);p1[:,4*i:4*i+4]=h;p2[:,4*i:4*i+4]=np.clip(h*min(1,f*1.15),0,255)
            for g,c,f in s.luces:g['UV'][:]=[(K.index((c,f))+.5)/n,.5]
            L.append(dict(s.junta([x[0] for i,x in enumerate(s.luces) if not(red and i in s.lig)]),mat=len(M)));M.append(dict(name=s.id+'_brillo',pbrMetallicRoughness=dict(baseColorTexture=T(len(im)),metallicFactor=0,roughnessFactor=.35),emissiveTexture=T(len(im)+1),emissiveFactor=[1,1,1]));im+=[PN(p1),PN(p2)]
        for q in L:q['J']=q['J'].astype(int).copy()
        escribe(out,s.g,s.N,s.B,L,M,im,s.id);print(out,{M[q['mat']]['name']:len(q['I']) for q in L},sum(len(q['I']) for q in L),os.path.getsize(out)>>10,'KB')
_tubo=tubo
def tubo(P,r,n=10,cerrado=False,plano=1,arr=(0,1,0)):
    """Como el de siempre, pero con los extremos gruesos cerrados en redondo."""
    P=np.asarray(P,float);r=np.broadcast_to(r,len(P)).astype(float)
    if cerrado:return _tubo(P,r,n,cerrado,plano,arr)
    if r[-1]>.006:d=P[-1]-P[-2];d/=np.linalg.norm(d)+1e-9;P=np.r_[P,[P[-1]+d*r[-1]*.35,P[-1]+d*r[-1]*.5]];r=np.r_[r,r[-1]*.72,.0006]
    if r[0]>.012:d=P[0]-P[1];d/=np.linalg.norm(d)+1e-9;P=np.r_[[P[0]+d*r[0]*.5,P[0]+d*r[0]*.35],P];r=np.r_[.0006,r[0]*.72,r]
    return _tubo(P,r,n,cerrado,plano,arr)
def _dk(p,P):return cz._d(p,P)
def _malla(L,paso,rel=None):
    """Como cabezas.malla, pero cada volumen solo se calcula en su caja: sirve para cuerpos enteros."""
    from skimage.measure import marching_cubes
    cj=[]
    for p in L:
        if p[0]=='E':a,b=p[1]-p[2],p[1]+p[2]
        else:u,v,r0,r1,q=p[1];r=max(r0,r1)*np.asarray(q);a,b=np.minimum(u,v)-r,np.maximum(u,v)+r
        cj.append((a,b))
    so=[(a,b,p[4]) for (a,b),p in zip(cj,L) if not p[5]];lo=np.min([np.where([m,0,0],np.minimum(a,-b),a) for a,b,m in so],0)-.05;hi=np.max([np.where([m,0,0],np.maximum(b,-a),b) for a,b,m in so],0)+.05;G_=[np.arange(lo[i],hi[i]+paso,paso) for i in range(3)];D=np.full([len(g) for g in G_],.5,'f8')
    for (a,b),p in zip(cj,L):
        for sg in((1,-1) if p[4] else (1,)):
            k=p[3];e=k+.02;x0,x1=(a[0],b[0]) if sg>0 else (-b[0],-a[0]);A_=np.array([x0,a[1],a[2]])-e;B_=np.array([x1,b[1],b[2]])+e;ix=[slice(max(0,np.searchsorted(G_[i],A_[i])-1),np.searchsorted(G_[i],B_[i])+1) for i in range(3)];P=np.stack(np.meshgrid(*[G_[i][ix[i]] for i in range(3)],indexing='ij'),-1)
            if not P.size:continue
            d=cz._d(p,P*[sg,1,1]);Q=D[tuple(ix)]
            if p[5]:d=-d;h=np.maximum(k-np.abs(Q-d),0)/max(k,1e-6);D[tuple(ix)]=np.maximum(Q,d)+h*h*k/4
            else:h=np.maximum(k-np.abs(Q-d),0)/max(k,1e-6);D[tuple(ix)]=np.minimum(Q,d)-h*h*k/4
    if rel is not None:
        m=np.abs(D)<paso*4;I=np.where(m);D[I]+=rel(np.stack([G_[i][I[i]] for i in range(3)],-1))
    V,F,_,_=marching_cubes(D,0,spacing=(paso,)*3);V=V+lo;n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);vol=np.einsum('ij,ij->',V[F[:,0]],n);return V,(F if vol>0 else F[:,::-1])
YK=[-9]
def _caja(V,F,k=1.):
    """UV de losetas: cilindro a lo largo del lomo y de las patas, sin saltos dentro de cada cara."""
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);T=V[F];lat=np.abs(n[:,0])>=np.maximum(np.abs(n[:,1]),np.abs(n[:,2]))*.9;arr=np.abs(n[:,1])>np.abs(n[:,2]);pt=(T[...,1].mean(1)<YK[0])&(lat|~arr);U=np.where(pt[:,None,None],np.stack([T[...,2]+T[...,0],T[...,1]],-1),np.where(lat[:,None,None],np.stack([T[...,1],T[...,2]+.25*T[...,1]],-1),np.where(arr[:,None,None],np.stack([T[...,0],T[...,2]],-1),np.stack([T[...,0],T[...,1]],-1))));return list(U*k)
# dibujos de piel: reciben puntos y normales
ruido=lambda P,f=1.,s=0:np.sin(P[...,0]*f*9+2*np.sin(P[...,1]*f*7+s)+s)*np.sin(P[...,2]*f*8+2*np.sin(P[...,0]*f*5+1))*.6+np.sin(P[...,1]*f*17+P[...,2]*f*13+s)*.4
def arruga(alto=.004,f=60):return lambda P:alto*(np.abs(np.sin(P[...,1]*f+3*np.sin(P[...,2]*9)+2*np.sin(P[...,0]*13)))+.6*np.sin(P[...,2]*f*.7+3*np.sin(P[...,1]*11)))
def vetas(V,sep=.10,an=.006,seed=3):
    """Grietas entre celdas al azar sobre los puntos V: 1 en la grieta."""
    rg=np.random.default_rng(seed);Q=[]
    for p in V[rg.permutation(len(V))[:6000]]:
        if all((p-q)@(p-q)>sep*sep for q in Q):Q.append(p)
    Q=np.array(Q);t=KDTree(len(Q));[t.insert(Vector(x),i) for i,x in enumerate(Q)];t.balance();o=np.empty(len(V))
    for i,x in enumerate(V):a=t.find_n(Vector(x),2);o[i]=a[1][2]-a[0][2]
    return np.clip(1.5-o/an,0,1)
