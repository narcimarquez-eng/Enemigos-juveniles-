# Taller de los juveniles: muñecos redondos esculpidos con volúmenes, ojos grandes con párpado, boca con dientes y ropa con grosor.
from fiera import *
from fiera import _malla,_caja,_dk
from bestias import _iris
from pelos import _hex
import fiera as fi
A_=np.array
def perfil(P,R,n=14):Q=corta(P,n);return Q,np.interp(np.linspace(0,1,n),np.linspace(0,1,len(R)),R)
class Juve(Fiera):
    def __init__(s,id):super().__init__(id);s.hd='head';s.yc=0;fi.YK[0]=9.
    kab=1.;hunde=0.;avanza=0.
    def rig(s,h):
        f=super().rig('head' if h=='body' and 'body' not in s.N else h)
        if h=='head':f.cab=True
        return f
    def T(s,k,a,b=None,borde=None,**o):
        """Acabado de juguete: color limpio, sin mugre ni desgaste."""
        for x,y in dict(hueco=.10,mugre=0,desgaste=.03,rel=.16,esc=.10).items():o.setdefault(x,y)
        return super().T(k,a,b,borde,**o)
    def pinta(s,o,V,**f):
        nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);nn=a2(nn.reshape(-1,3))
        for k,g in f.items():
            if g:bordea(o,np.clip(g(V,nn),0,1),k)
        return nn
    def masa(s,nom,h,L,mat,tris,paso=.009,rel=None,esc=1.,suelo=False,**f):
        """Volumen esculpido atado a un hueso, o a todos según cercanía si h es None."""
        V,F=_malla(L,paso,rel)
        if suelo:V[:,1]=np.maximum(V[:,1],0)
        o=s.pieza(nom,(V,F.tolist(),_caja(V,F)),mat,s.rig(h) if h else (lambda X:s.pesa(X,.03)),tris,esc);return V,s.pinta(o,V,**f)
    def cuerpo(s,mat,tris=(2200,2600),paso=.0095,fino=.0075,rel=None,relc=None,**f):
        """Tronco con brazos y piernas por un lado y cabeza por otro: el cuello queda dentro."""
        L=[p for h,p in s.q if h!='head'];C=[p for h,p in s.q if h=='head'];s.Lt=[p for h,p in s.q if h=='body'];s.Lh=C;s.Lb=L
        s.V,s.NV=s.masa('cuerpo',None,L,mat,tris[0],paso,rel,1.,True,**f);s.Vh,s.Nh=s.masa('cabeza','head',C,mat,tris[1],fino,relc,1.7,**f)
        v,q=_malla(s.Lt,.018);s.bt=BVHTree.FromPolygons([Vector(x) for x in v],q.tolist());v,q=_malla(C,.018);s.bh=BVHTree.FromPolygons([Vector(x) for x in v],q.tolist())
    def concha(s,nom,mat,L,f,off=.014,gros=.010,tris=500,h=None,paso=.0095,esc=1.,rel=None,**fp):
        """Prenda: la piel de L separada off, recortada donde f(V)<0, con el borde limpio y grosor."""
        V,F=_malla(L,paso,lambda P:-off+(rel(P) if rel else 0));v=f(V);F=F[(v[F]>0).any(1)];u,iv=np.unique(F,return_inverse=True);F=iv.reshape(-1,3);V=V[u];v=v[u];M=V.copy();ka=np.full(len(V),9.)
        for a,b in((0,1),(1,2),(2,0),(1,0),(2,1),(0,2)):
            i,j=F[:,a],F[:,b];m=(v[i]<0)&(v[j]>=0);i,j=i[m],j[m];t=v[j]/(v[j]-v[i]);better=t<ka[i]
            for x,y,z,w in zip(i,j,t,better):
                if z<ka[x]:ka[x]=z;M[x]=V[y]+(V[x]-V[y])*z
        ok=~((v[F]<0)&(ka[F]>8)).any(1);F=F[ok];n=np.cross(M[F[:,1]]-M[F[:,0]],M[F[:,2]]-M[F[:,0]]);F=F[np.linalg.norm(n,axis=1)>1e-9]
        bo=np.clip(1-np.maximum(v,0)/.022,0,1);o=s.pieza(nom,(M,F.tolist(),_caja(M,F)),mat,s.rig(h) if h else (s.pesa_manga if any(p is q for p in L for w,q in s.q if w=='arm_') else s.pesa_ropa),tris,esc);bordea(o,(bo>.01)*1.);s.pinta(o,M,**fp)
        if gros:modif(o,'SOLIDIFY',thickness=gros,offset=1);aplica(o)
        return o
    def pesa_manga(s,X):
        """La ropa con mangas toma el peso de la piel que cubre, para que esta no asome al doblar."""
        v,q=_malla(s.Lb,.014);t=BVHTree.FromPolygons([Vector(x) for x in v],q.tolist());return s.pesa(A_([t.find_nearest(Vector(x))[0] for x in X]))
    def pesa_ropa(s,X):
        """Por debajo del pecho la ropa no sigue a las manos aunque las roce."""
        t=np.clip((X[:,1]-.56)/.14,0,1)[:,None];return s.pesa(X,.03)*t+s.pesa(X,.03,('arm_',))*(1-t)
    def radio(s,y,a,b=None,z0=0.):
        d=Vector((math.sin(a),0,math.cos(a)));r=(b or s.bt).ray_cast(Vector((0,y,z0))+d*2,-d);return 2-r[3] if r[0] is not None else .10
    def aro_(s,nom,mat,y,r=.02,off=.0,h=None,b=None,tris=220,inc=0.,plano=1.,ondas=0.,z0=0.,k=16,m=1):
        """Aro ceñido a la altura y; con ondas hace de rosca arrugada (bufanda)."""
        hs=np.linspace(0,2*pi,64,endpoint=False);R=A_([s.radio(y+inc*np.cos(a),a,b,z0) for a in hs])
        for _ in range(6):R=.5*R+.25*(np.roll(R,1)+np.roll(R,-1))
        L=[]
        for a,x in zip(hs,R):
            c=A_([(x+off)*np.sin(a),y+inc*np.cos(a),z0+(x+off)*np.cos(a)]);d=A_([np.sin(a),0,np.cos(a)]);L.append([c+(d*np.cos(t)+A_([0,plano,0])*np.sin(t))*r*(1+ondas*np.sin(t*3+a*m)+ondas*.6*np.sin(t*5-a*2*m)) for t in np.linspace(0,2*pi,k,endpoint=False)])
        L.append(L[0]);g=anillos(L);n=np.cross(g[0][k]-g[0][0],g[0][1]-g[0][0]);s.pieza(nom,g if n[2]>0 else gira(g),mat,s.rig(h) if h else (lambda X:s.pesa(X,.03)),tris);return R
    def falda_(s,nom,mat,y0,y1,vuelo,off=.02,pl=10,amp=.012,gros=.010,tris=420,rasga=0.,a0=0.,a1=2*pi,n=96,m=16):
        cer=a1-a0>6.2;hs=np.linspace(a0,a1,n,endpoint=not cer);R=A_([s.radio(y0,a) for a in hs]);co=rasga*np.abs(np.sin(hs*7+1)*np.sin(hs*3)) if rasga else 0*hs;L=[]
        for t in np.linspace(0,1,m):y=y0+(y1+co-y0)*t;r=R+off+vuelo*t**.8+amp*np.sin(pl*hs+.6*np.sin(3*hs))*(.2+t);L.append(np.stack([r*np.sin(hs),y,r*np.cos(hs)],1))
        g=anillos(L,cer);q=np.cross(g[0][n]-g[0][0],g[0][1]-g[0][0]);c=A_([np.sin(hs[0]),0,np.cos(hs[0])]);W=lambda X:(lambda t,l:np.stack([1-t if j==s.N.index('body') else t*l if j==s.N.index('leg_L') else t*(1-l) if j==s.N.index('leg_R') else 0*t for j in range(s.M)],1))(np.clip((y0-X[:,1])/(y0-y1),0,1)*.45,np.clip(X[:,0]/.2+.5,0,1))
        o=s.pieza(nom,g if q@c>0 else gira(g),mat,W,tris);t=np.repeat(np.linspace(0,1,m),n);bordea(o,(t>.86)*1.);modif(o,'SOLIDIFY',thickness=gros,offset=-1);aplica(o);return o
    def paño(s,nom,mat,P,w,h,arr=(1,0,0),tris=110,gros=.012,onda=.02,rot=0.,borde=.12):
        """Tira de tela por los puntos P con anchos w: puntas de bufanda, fajas, cintas."""
        Q,W=perfil(P,w,18);T=np.gradient(Q,axis=0);L=[]
        for i,(p,t) in enumerate(zip(Q,T)):t=t/np.linalg.norm(t);x=A_(arr,float);x-=t*(x@t);x/=np.linalg.norm(x);n=np.cross(t,x);L.append([p+x*W[i]*u+n*onda*np.sin(u*2.6+i*.35)*i/17 for u in np.linspace(-1,1,9)])
        o=s.pieza(nom,anillos(L,False),mat,s.rig(h),tris);u=np.tile(np.abs(np.linspace(-1,1,9)),18);t=np.repeat(np.linspace(0,1,18),9);bordea(o,((u>.85)|(t>1-borde))*1.);modif(o,'SOLIDIFY',thickness=gros,offset=0);aplica(o)
    def mechones(s,nom,L,mat,h,tris=None,plano=.45,n=8,pinta=None,perf=(.55,.85,1,1,.92,.75,.52,.27,.03)):
        """Mechones gordos de escultura: L de (punto, dirección, largo, ancho, caída)."""
        G=[]
        for p,d,l,w,c in L:
            p=A_(p,float);d=A_(d,float);d/=np.linalg.norm(d);Q=corta([p-d*l*.18,p+d*l*.35,p+d*l*.75+[0,-c*l*.4,0],p+d*l+[0,-c*l,0]],9);u=np.cross(d,[0,1,0]) if abs(d[1])<.92 else A_([1.,0,0]);G.append(tubo(Q,w*A_(perf),n,arr=np.cross(u,d),plano=plano))
        g=une(*G);W=None if h is None else s.rig(h)
        if h is None:  # repartidos por el cuerpo: cada mechón sigue entero a la piel de su raíz
            W0=s.pesa(A_([p for p,*_ in L]));m=len(G[0][0]);kv=KDTree(len(g[0]));[kv.insert(Vector(x),j) for j,x in enumerate(g[0])];kv.balance();W=lambda X:W0[[kv.find(Vector(x))[1]//m for x in X]]
        o=s.pieza(nom,g,mat,W,tris or 62*len(G),1.1);k=len(G[0][0]);t=np.tile(np.repeat(np.linspace(0,1,k//n),n),len(G));bordea(o,np.clip((t-.55)*3,0,1));return o
    def ojo_(s,c,r,d,color,lid,hue='r',ab=.35,ira=.3,abajo=.72,sube=(-.30,.34),ne='#0c0a10',claro=None,iris=.70,pup=.40,h='head',lados=(1,-1)):
        """Ojo grande: blanco, aro oscuro, iris con luna clara, pupila, dos brillos y párpados inclinados."""
        W=s.rig(h);la=lambda x,**k:s.T('laca',x,rug=.08,desgaste=0,hueco=0,rel=0.,**k)
        for k in lados:
            C=A_(c)*[k,1,1];D=A_(d,float)*[k,1,1];D/=np.linalg.norm(D);t=str(k)
            s.pieza('blanco'+t,bola(C,[r]*3,22,14),la('#fbf8f2'),W,190,1.5);s.pieza('aro'+t,_iris(C,r*1.008,D,iris,iris),la(ne),W,50,1.6);s.pieza('iris'+t,_iris(C,r*1.020,D,iris*.88,iris*.88),la(color),W,50,1.6)
            y=np.cross(D,np.cross([0,1,0],D));y/=np.linalg.norm(y);D2=D-y*.24;s.pieza('luna'+t,_iris(C,r*1.030,D2/np.linalg.norm(D2),iris*.62,iris*.42),la(claro or color),W,40,1.6)
            a,b={'r':(1,1),'v':(.42,1.55),'h':(1.4,.5)}[hue];s.pieza('pupila'+t,_iris(C,r*1.042,D,pup*a,pup*b),la(ne),W,40,1.6);x=np.cross(y,D)
            for u,v,q in((sube[0],sube[1],.17),(.26,-.26,.085)):
                E=D+(x*u+y*v);E/=np.linalg.norm(E);s.luz(bola(C+E*r*1.0,[r*q]*3,8,6),h,'#ffffff',1.)
            for ax,co,nm in(([-k*ira,1.,.22],ab,'a'),([k*.06,-1.,.10],abajo,'b')):
                ax=A_(ax);ax/=np.linalg.norm(ax);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(ax,u);th=math.acos(co);L=[[C+r*(1.10+.07*(q>.86))*(ax*np.cos(th*q)+np.sin(th*q)*(u*np.cos(g)+w*np.sin(g))) for g in np.linspace(0,2*pi,30,endpoint=False)] for q in np.linspace(.02,1,10)];g=anillos(L);n_=np.cross(g[0][30*5]-g[0][30*4],g[0][30*4+1]-g[0][30*4]);o=s.pieza('parp'+nm+t,g if n_@(g[0][30*4]-C)>0 else gira(g),lid,W,120,1.4);modif(o,'SOLIDIFY',thickness=r*.13,offset=-1);aplica(o)
    def ceja(s,mat,P,r,h='head',plano=.6,tris=70):
        for k in(1,-1):Q,R=perfil([A_(p)*[k,1,1] for p in P],[.55,1,1.05,.8,.35],12);s.pieza('ceja%d'%k,tubo(Q,R*r,9,arr=(0,0,1),plano=1.),mat,s.rig(h),tris)
    def dientes(s,mat,L,h='head',tris=40):
        """L de (base, punta, radio)."""
        s.pieza('dientes%d'%len(s.pr),une(*[tubo([a,(A_(a)*.45+A_(b)*.55),b],[r,r*.80,r*.12],8,arr=(0,0,1)) for a,b,r in L]),mat,s.rig(h),tris*len(L),1.2)
    def acaba(s,S=1024,extr=.012):
        if s.kab!=1 or s.hunde or s.avanza:  # cabezón: agranda todo lo atado a la cabeza desde la base del cuello
            c=s.J['head']+[0,.06,0];b=A_([0,-s.hunde,s.avanza])
            for o,W,_ in s.pr:
                if getattr(W,'cab',0):V=c+b+(verts(o)-c)*s.kab;o.data.vertices.foreach_set('co',b2(V).ravel());o.data.update()
            i=s.N.index('head')
            for g,_,_ in s.luces:
                if g['J'][0,0]==i:g['V'][:]=c+b+(g['V']-c)*s.kab
        super().acaba(S,extr)
    def fin(s,S=1024):
        s.J.setdefault(HD,s.J['head']);s.O=getattr(s,'O',s.J['head']);super().fin(S)
    # ------------------------------------------------------------ cuerpo base
    def infante(s,panza=(.24,.25,.21),pecho=(.17,.14),brazo=(.085,.070),mano=.075,pierna=(.115,.095),pie=(.105,.075,.15),dedos=3,muñeca=(.45,.43,.07),codo=(.36,.63,-.01),cuello=.12,dp=3):
        """Tronco de pera, brazos y piernas cortos, manos de tres dedos y pies grandes."""
        J=s.J;S=J['arm_L'];L=J['leg_L'];a,b,c=panza
        s.mus('body',E_((0,.58,.01),(a,b,c),.10),C_((0,.66,0),(0,.92,-.01),pecho[0]*1.12,pecho[0]*.92,.10,(1.05,1,.92)),C_((0,.92,0),(0,1.10,.0),cuello,cuello*.95,.05))
        m=A_(muñeca);e=A_(codo);d=(m-e)/np.linalg.norm(m-e);s.m=m;s.dm=d
        s.mus('arm_',C_((S[0]*.80,S[1]+.015,0),tuple(e),brazo[0]*1.05,brazo[0]*.90,.05,(1,1,1),1),C_(tuple(e),tuple(m),brazo[0]*.88,brazo[1],.04,(1,1,1),1),E_(tuple(m+d*mano*.75),(mano*.92,mano*1.05,mano*1.0),.03,1))
        x=A_([.35,0,1.]);x/=np.linalg.norm(x)  # los dedos se abren de delante a atrás
        for j in np.linspace(-1,1,dedos):q=m+d*mano*1.35+x*j*mano*.62;s.mus('arm_',C_(tuple(q),tuple(q+d*mano*.75+x*j*mano*.12+A_([-.25,0,.1])*mano),mano*.40,mano*.36,.018,(1,1,1),1))
        q=m+d*mano*.55+x*mano*.55;s.mus('arm_',C_(tuple(q),tuple(q+x*mano*.75+d*mano*.45+A_([-.4,0,0])*mano),mano*.40,mano*.34,.02,(1,1,1),1));s.palma=m+d*mano*1.1
        w,al,la=pie;s.mus('leg_',C_((L[0],L[1]+.05,0),(L[0]+.015,.13,-.01),pierna[0]*1.12,pierna[1],.06,(1,1,1),1),E_((L[0]+.02,al*.85,.045),(w,al,la),.05,1));s.pie=(L[0]+.02,al,.045,w,la);s.dp=np.linspace(-1,1,dp)
        for j in s.dp:s.mus('leg_',E_((L[0]+.02+j*w*.62,al*.62,.045+la*(.86-.10*j*j)),(w*.40,al*.66,la*.34),.022,1))
    def uñas(s,mat,r=.022,L=.05,manos=True):
        x0,al,z0,w,la=s.pie
        for q,k in(('L',1),('R',-1)):s.pieza('uñas'+q,une(*[tubo([[k*(x0+j*w*.62),al*.75,z0+la*(1.05-.10*j*j)],[k*(x0+j*w*.66),al*.66,z0+la*(1.05-.1*j*j)+L*.6],[k*(x0+j*w*.68),al*.22,z0+la*(1.05-.1*j*j)+L]],[r,r*.85,.002],8,arr=(1,0,0)) for j in s.dp]),mat,s.rig('leg_'+q),120)
