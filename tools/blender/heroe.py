# Protagonistas: niños héroe con codos y rodillas, cara humana, peinado, ropa por capas y armas en la mano.
from fauna8 import *
from fauna import _malla,_caja,_dk,_iris,_hex,_tubo,_bvh
import os,esqueleto as es,sastre as _sst
RAP=bool(os.environ.get('RAPIDO'));_sst.RUIDO[:]=[.12,2 if RAP else 14]
GESTO.update(valiente=(.56,.20,.84,(.020,.055,.050),.050),alegre=(.66,.02,.84,(.050,.080,.050),.060),decidido=(.50,.34,.82,(.004,.046,.062),.035),gato=(.86,-.04,.90,(.050,.080,.050),.060),dulce=(.64,-.10,.88,(.060,.074,.040),.045),picaro=(.48,.28,.78,(.016,.062,.080),.050))
class Heroe(F8):
    def __init__(s,id,est,cola=False):es.escribe(id,est,'origen/'+id+'_LOD1.glb',cola);s.est=est;s.viv={};super().__init__(id);s.kab=1.;s.hunde=0.;s.avanza=0.
    def T(s,k,a,b=None,borde=None,**o):
        """Acabado limpio: colores lisos, trama fina y sin huecos oscuros."""
        o.setdefault('hueco',.05);o.setdefault('desgaste',0);o['rel']=o.get('rel',.16)*.45;return super().T(k,a,b,borde,**o)
    def pieza(s,nom,g,mat,W,tris,escala=1.,**k):return super().pieza(nom,g,mat,W,int(tris*1.45),escala,**k)
    def fin(s,S=2048):super().fin(512 if RAP else S)
    # lo que se sujeta va con la mano; lo que se calza, con el pie; el cinturón, con la cadera
    def rig(s,h):
        if callable(h):return h
        if h=='body':
            i,j=s.N.index('hips'),s.N.index('body')
            def W(V):t=sua(np.asarray(V)[:,1],.64,.76);w=np.zeros((len(V),s.M));w[:,i]=1-t;w[:,j]=t;return w
            return W
        return super().rig({'arm_L':'arma_L','arm_R':'arma_R','hand_L':'arma_L','hand_R':'arma_R'}.get(h,h))
    def pesa(s,V,tau=.028,quita=()):
        """Cada hueso por tramos: codos, muñecas, rodillas y cintura doblan con suavidad."""
        V=np.asarray(V,float);w=super().pesa(V,.030,quita);i=s.N.index
        for q,k in(('L',1),('R',-1)):
            for a,b,c,r in(('arm_','fore_','hand_',(.055,.030)),('leg_','shin_','foot_',(.065,.040))):
                t=w[:,i(a+q)]+w[:,i(b+q)]+w[:,i(c+q)];A0,B0,C0=(es.P[x+q] for x in(a,b,c));u=B0-A0;u/=np.linalg.norm(u);v=C0-B0;v/=np.linalg.norm(v);n=u+v;n/=np.linalg.norm(n)
                f=sua((V-B0)@n,-r[0],r[0]);f=f*f*(3-2*f);n2=v if a=='arm_' else A_([0,-1.,0]);g=sua((V-C0)@n2,-r[1],r[1]*.5);w[:,i(a+q)]=t*(1-f);w[:,i(b+q)]=t*f*(1-g);w[:,i(c+q)]=t*f*g
        t=w[:,i('hips')]+w[:,i('body')];f=sua(V[:,1],.62,.78);w[:,i('hips')]=t*(1-f);w[:,i('body')]=t*f;return w
    def luz(s,g,h,color,fuerza=.55):
        """Pieza que brilla, con sombreado suave en las curvas."""
        super().luz(g,h,color,fuerza);d=s.luces[-1][0];_,j=np.unique(np.round(d['V'],5),axis=0,return_inverse=True);j=j.ravel();M=np.zeros((j.max()+1,3));np.add.at(M,j,d['N']);M/=np.linalg.norm(M,axis=1)[:,None]+1e-9;n=M[j];q=(n*d['N']).sum(1)>.72;d['N'][q]=n[q]
    def pesa_ropa(s,X):t=np.clip((X[:,1]-.74)/.12,0,1)[:,None];return s.pesa(X)*t+s.pesa(X,.03,('arm_','fore_','hand_'))*(1-t)
    def cuerpo_h(s,talle=1.,hombro=1.,brazo=1.,pierna=1.,cad=1.,mano=1.):
        """Tronco, brazos con codo, manos cerradas de cuatro dedos y piernas con rodilla."""
        J=s.J;a,e,m=(es.P[k+'_L'] for k in('arm','fore','hand'));l,r,f=(es.P[k+'_L'] for k in('leg','shin','foot'));d=(m-e)/np.linalg.norm(m-e);s.m=m-d*.012;s.dm=d
        s.mus('hips',E_((0,.60,.0),(.132*cad,.088,.108*cad),.06));s.mus('body',C_((0,.70,.0),(0,.90,-.005),.108*talle,.122*talle,.06,(1.10,1,.90)),E_((0,.94,-.005),(.150*hombro,.085,.104),.06),C_((0,.98,0),(0,1.14,.0),.070,.066,.04))
        s.mus('arm_',C_(tuple(a+A_([-.018,.004,0])),tuple(e),.060*brazo,.047*brazo,.04,*M1));s.mus('fore_',C_(tuple(e),tuple(m),.047*brazo,.038*brazo,.03,*M1))
        x=np.cross(d,[0,0,1.]);x/=np.linalg.norm(x);c=m+d*.050;k=mano;s.mus('hand_',E_(tuple(c),(.040*k,.046*k,.046*k),.02,1));s.puño=c+d*.028  # el mango pasa por aquí
        for j in(-1.5,-.5,.5,1.5):q=c+d*.030*k+A_([0,0,1])*j*.021*k;s.mus('hand_',C_(tuple(q-x*.018*k+d*.004),tuple(q-x*-.004*k+d*.030*k),.0155*k,.0150*k,.010,*M1),C_(tuple(q-x*-.004*k+d*.030*k),tuple(q+x*.030*k+d*.012*k),.0150*k,.0135*k,.008,*M1))
        s.mus('hand_',C_(tuple(c+A_([0,0,.036])*k),tuple(c+A_([0,0,.050])*k+d*.030*k+x*.018*k),.0165*k,.0145*k,.012,*M1))
        s.mus('leg_',C_(tuple(l+A_([0,.01,0])),tuple(r),.076*pierna,.058*pierna,.05,*M1));s.mus('shin_',C_(tuple(r),tuple(f+A_([0,.02,0])),.058*pierna,.044*pierna,.04,*M1));s.mus('foot_',E_((f[0]+.006,.052,.035),(.052,.052,.105),.04,1));s.pie=(f[0]+.006,.055,.035,.055,.11);s.dp=[]
    def mano_(s,q):k=1 if q=='L' else -1;return s.puño*[k,1,1],k
    def cara_h(s,r=(.300,.285,.285),menton=.0,orejas=True,punta=0.,y=1.425):
        """Cabeza de niño: cráneo redondo, carrillos, barbilla pequeña, nariz y orejas."""
        s.cy=y;L=[C_((0,1.06,0),(0,1.22,-.01),.060,.062,.04),E_((0,y,-.015),r,.10),E_((.098,y-.112,.085),(.128,.118,.150),.09,1),E_((0,y-.205-menton,.125),(.078,.066,.098),.09)];s.hoc=(y-.125,.13,.09,.10,.18);s.sk=L;s.mus('head',*L);s.bk=_bvh(L);z=s.zf(0,y-.078);s.mus('head',E_((0,y-.082,z+.004),(.021,.017,.021),.022));s.ore=[]
        if orejas:
            if punta:s.mus('head',C_((.275,y-.055,-.01),(.275+punta*.75,y+punta*.55,-.07),.046,.012,.03,(1,1,.55),1));s.ore=[C_((.300,y-.045,.018),(.275+punta*.62,y+punta*.43,-.030),.024,.006,.012,(1,1,.55),1,1)]
            else:s.mus('head',E_((.295,y-.060,-.005),(.030,.056,.040),.025,1));s.ore=[E_((.318,y-.058,.014),(.016,.034,.022),.012,1,1)]
            s.mus('head',*s.ore)
    def cuerpo(s,mat,tris=(3000,2600),paso=.0075,fino=.0070,rel=None,relc=None,**f):
        L=[p for h,p in s.q if h!='head'];C=[p for h,p in s.q if h=='head'];s.Lt=[p for h,p in s.q if h in('body','hips')];s.Lh=C;s.Lb=L;s.V,s.NV=s.masa('cuerpo',None,L,mat,tris[0],paso,rel,1.,True,**f);s.Vh,s.Nh=s.masa('cabeza','head',C,mat,tris[1],fino,relc,1.7,**f);s.bt=_bvh(s.Lt,.014);s.bh=_bvh(C,.018)
    # ------------------------------------------------ cara de muñeco: rasgos dibujados sobre una cabeza lisa
    def disco_(s,nom,c,r,mat=None,e=.002,luz=None,giro=0.,sup=1.,n=28,m=5,esc=1.6,tris=170):
        """Óvalo pegado a la piel; sup<1 aplasta la mitad de arriba. Con luz= brilla."""
        V=[];F=[]
        for k in range(m+1):
            for a in np.linspace(0,2*pi,n,endpoint=False):
                x,y=r[0]*k/m*np.cos(a),r[1]*k/m*np.sin(a)*(sup if np.sin(a)>0 else 1);x,y=x*np.cos(giro)-y*np.sin(giro),x*np.sin(giro)+y*np.cos(giro);X,Y=c[0]+x,c[1]+y;V.append((X,Y,s.zf(X,Y)+e))
        F=[[k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j][::-1] for k in range(m) for j in range(n)];V=A_(V);F=[f[:3] for f in F]+[[f[0],f[2],f[3]] for f in F];F=[f for f in F if np.linalg.norm(np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]))>1e-10];g=(V,F,[V[f][:,:2] for f in F])
        if luz:s.luz(g,'head',luz,.95)
        else:s.pieza(nom,g,mat,s.rig('head'),tris,esc)
    def trazo(s,nom,P,r,mat,e=.003,tris=110):
        """Línea dibujada sobre la cara: P [(x, y)], r grosor (número o lista)."""
        P=corta(A_([(x,y,0) for x,y in P]),16);R=np.interp(np.linspace(0,1,16),np.linspace(0,1,np.size(r)),np.atleast_1d(r)) if np.size(r)>1 else r*np.interp(np.linspace(0,1,16),[0,.15,.85,1],[.45,1,1,.45]);P=A_([(x,y,s.zf(x,y)+e) for x,y,_ in P]);s.pieza(nom,tubo(P,R,8,arr=(0,0,1),plano=1.),mat,s.rig('head'),tris)
    def cara_j(s,iris,claro,ceja,gesto='feliz',cara=1.,ojo=(.044,.062),sep=.104,yo=1.378,grueso=.011,cejas=(.0,.018,.0),pestaña=0,pecas=False,linea='#2a1c28',rubor=.75,barbi=1.,nariz=True):
        L=[C_((0,1.05,0),(0,1.20,-.01),.058,.064,.03),E_((0,1.435,-.012),(.278,.262,.264),.10),E_((.080*cara,1.325,.045),(.165*cara,.118,.170),.09,1),E_((0,1.262,.085),(.092*barbi,.060,.105),.07)];O=[E_((.274,1.362,-.012),(.024,.046,.034),.018,1)]
        N=[E_((0,1.326,.232),(.019,.015,.022),.014)] if nariz else [];s.cy=1.40;s.bk=_bvh(L,.012);T=s.T;W=s.rig('head');v,f=_malla(L,.020);s.mV,s.mF=v,f;s.sk=[None,L[1],L[2]];s.cuerpo2(s.pel);s.bh=s.bk
        V,F=_malla(L+O+N,.0080);o=s.pieza('cabeza',(V,F.tolist(),_caja(V,F)),s.pel,W,2600,1.7);s.Vh=V;b=rubor*1.5*sua(1-np.hypot((np.abs(V[:,0])-.158)/.050,(V[:,1]-1.312)/.030),0,.9)*(V[:,2]>.05);b=np.maximum(b,.55*sua(1-np.linalg.norm((V-A_([0,1.330,.25]))/.030,axis=1),0,.8)) if nariz else b
        b=np.maximum(b,.6*sua(1-np.linalg.norm((np.abs(V)*[1,0,0]+V*[0,1,1]-A_([.290,1.358,.012]))/[.02,.028,.022],axis=1),0,.8))
        if pecas:b=np.maximum(b,.9*np.max([sua(.0062-np.hypot(np.abs(V[:,0])-a,V[:,1]-y),0,.003) for a,y in((.118,1.318),(.150,1.326),(.136,1.304),(.170,1.310))],0)*(V[:,2]>.1))
        bordea(o,np.clip(b,0,1));la=lambda c:T('laca',c,rug=.16,desgaste=0,hueco=0,rel=0.);ne=la(linea);rx,ry=ojo
        for k in(1,-1):
            t=str(k);x=k*sep
            if gesto=='guiño' and k<0:s.trazo('cierra',[(x-.042,yo-.010),(x,yo+.016),(x+.042,yo-.010)],.0085,ne)
            else:
                s.disco_('ojo'+t,(x,yo),(rx,ry),ne,.0020);s.disco_('iris'+t,(x,yo-ry*.10),(rx*.80,ry*.80),la(iris),.0036);s.disco_('luna'+t,(x,yo-ry*.42),(rx*.58,ry*.40),la(claro),.0050);s.disco_('pup'+t,(x,yo+ry*.08),(rx*.42,ry*.44),ne,.0062)
                s.disco_('',(x-rx*.28,yo+ry*.40),(rx*.30,ry*.25),e=.0080,luz='#ffffff',n=14,m=2);s.disco_('',(x+rx*.34,yo-ry*.34),(rx*.14,rx*.14),e=.0080,luz='#ffffff',n=10,m=1)
                P=[(x+k*rx*a,yo+ry*b_) for a,b_ in((-1.02,.42),(-.62,.90),(0,1.10),(.66,.92),(1.12+.22*bool(pestaña),.46+.12*bool(pestaña)))];s.trazo('pest'+t,P,[.004,.0085,.0095,.0095,.003],ne,.0045)
                for j in range(pestaña):a=.62+.42*j;p=(x+k*rx*(.78+.24*j),yo+ry*(.86-.36*j));s.trazo('pes%s%d'%(t,j),[p,(p[0]+k*.018,p[1]+.010-.004*j),(p[0]+k*.030,p[1]+.026-.008*j)],[.007,.005,.001],ne,.0045,60)
            a,b_,c=cejas;y=yo+ry*1.62;s.trazo('ceja'+t,[(x-k*rx*.95,y+a),(x,y+b_),(x+k*rx*1.15,y+c)],[grueso*.75,grueso,grueso*.95,grueso*.35],T('pelaje',ceja,rel=.2),.004)
        bo=la('#7c2c34');y=1.278
        if gesto in('feliz','guiño'):s.trazo('boca',[(-.046,y+.010),(-.022,y-.006),(0,y-.010),(.022,y-.006),(.046,y+.010)],.0056,bo)
        elif gesto=='dulce':s.trazo('boca',[(-.026,y+.006),(0,y-.006),(.026,y+.006)],.0052,bo)
        elif gesto=='pillo':s.trazo('boca',[(-.030,y-.004),(.008,y-.008),(.046,y+.014)],.0056,bo)
        elif gesto=='risa':
            g=[(.052*np.cos(a),(y+.012)+(.040 if np.sin(a)<0 else .004)*np.sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)];V=A_([(x_*q,(y+.0)+(y_-y)*q,0) for q in(.001,.4,.75,1) for x_,y_ in g]);V[:,2]=[s.zf(a,b_)+.0025 for a,b_ in V[:,:2]];F=[[k*30+j,(k+1)*30+j,(k+1)*30+(j+1)%30] for k in range(3) for j in range(30)]+[[k*30+j,(k+1)*30+(j+1)%30,k*30+(j+1)%30] for k in range(3) for j in range(30)];s.pieza('boca',(V,F,[V[f][:,:2] for f in F]),bo,W,180,1.5);s.disco_('lengua',(0,y-.016),(.024,.010),la('#f07c88'),.0045);s.trazo('dientes',[(-.036,y+.009),(0,y+.007),(.036,y+.009)],.0062,la('#fffaf0'),.0035)
    def cuerpo2(s,mat,tris=3000,paso=.0075):
        L=[p for h,p in s.q if h!='head'];s.Lt=[p for h,p in s.q if h in('body','hips')];s.Lh=[];s.Lb=L;s.V,s.NV=s.masa('cuerpo',None,L,mat,tris,paso,None,1.,True);s.bt=_bvh(s.Lt,.014)
    def concha(s,nom,mat,L,f,off=.014,gros=.010,tris=500,h=None,paso=.0095,esc=1.,rel=None,liso=14,vivo=None,rv=.0075,**fp):
        """Prenda sacada del volumen del cuerpo: tela alisada y borde continuo antes de darle grosor."""
        import scipy.sparse as sp
        V,F=_malla(L,paso,lambda P:-off+(rel(P) if rel else 0))
        def vec(F,n):a=np.r_[F[:,0],F[:,1],F[:,2]];e=np.r_[F[:,1],F[:,2],F[:,0]];M=sp.coo_matrix((np.ones(len(a)),(a,e)),(n,n)).tocsr();return ((M+M.T)>0).astype(float)
        M=vec(F,len(V));M=sp.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M
        for _ in range(liso):V=V+.55*(M@V-V);V=V-.56*(M@V-V)
        v=f(V)
        for _ in range(3):v=.5*v+.5*(M@v)
        F=F[(v[F]>0).any(1)];u,iv=np.unique(F,return_inverse=True);F=iv.reshape(-1,3);V=V[u];v=v[u];X=V.copy();ka=np.full(len(V),9.)
        for a,b in((0,1),(1,2),(2,0),(1,0),(2,1),(0,2)):
            i,j=F[:,a],F[:,b];m=(v[i]<0)&(v[j]>=0);i,j=i[m],j[m];t=v[j]/(v[j]-v[i])
            for x,y,z in zip(i,j,t):
                if z<ka[x]:ka[x]=z;X[x]=V[y]+(V[x]-V[y])*z
        F=F[~((v[F]<0)&(ka[F]>8)).any(1)];n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);F=F[np.linalg.norm(n,axis=1)>1e-9];u,iv=np.unique(F,return_inverse=True);F=iv.reshape(-1,3);X=X[u];v=v[u]
        E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);E,c=np.unique(E,axis=0,return_counts=True);E=E[c==1];B=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(X),)*2).tocsr();B=B+B.T;g=np.asarray(B.sum(1)).ravel();q=g==2
        for _ in range(10):Y=B@X;X[q]=.5*X[q]+.25*Y[q]
        bo=np.clip(1-np.maximum(v,0)/.022,0,1);o=s.pieza(nom,(X,F.tolist(),_caja(X,F)),mat,s.rig(h) if h else (s.pesa_manga if any(p is q for p in L for w,q in s.q if w=='arm_') else s.pesa_ropa),tris,esc);bordea(o,(bo>.01)*1.);s.pinta(o,X,**fp);return s.remata(o,mat,gros,tris,vivo,rv,1)
    def peina(s,nom,mat,L,h='head',tris=None,plano=.38,pega=.75,n=10,m=8,caida=.10,mueve=None):
        """Mechones que nacen en el cuero cabelludo y resbalan sobre el cráneo: (az, el, dirección, largo, ancho[, despegue])."""
        c=A_([0,1.44,-.015]);G=[];T=[]
        for q in L:
            az,el,d,l,w=q[:5];sale=q[5] if len(q)>5 else .0;p,nn=s.sup(az,el);d=A_(d,float);d/=np.linalg.norm(d);p=p+nn*.012;h_=l/(n-1);P=[p];N=[nn]
            for i in range(1,n):
                t=i/(n-1);d=d-nn*(d@nn)*(pega if t<.6 else pega*.4)+A_([0,-caida,0])*t+nn*sale*.45*t*(1-t);d/=np.linalg.norm(d);p=p+d*h_;e=p-c;R=np.linalg.norm(e);e/=R;hit=s.bk.ray_cast(Vector(c+e*2),Vector(-e))
                if hit[0] is not None:
                    k=np.linalg.norm(A_(hit[0])-c)+.016+.010*t
                    if R<k:p=c+e*k
                    if R<k+.012:m_=A_(hit[1]);nn=m_*(1 if m_@e>0 else -1)
                nn=nn-d*(nn@d);nn/=np.linalg.norm(nn)+1e-9;P.append(p);N.append(nn)
            P,N=A_(P),A_(N)
            for _ in range(2):P[1:-1]=.5*P[1:-1]+.25*(P[2:]+P[:-2])
            D=np.gradient(P,axis=0);D/=np.linalg.norm(D,axis=1)[:,None];S_=np.cross(N,D);S_/=np.linalg.norm(S_,axis=1)[:,None]+1e-9;N=np.cross(D,S_);t=np.linspace(0,1,n);W=w*np.interp(t,[0,.12,.40,.62,.82,1],[.35,.80,1,.86,.48,.02]);a=np.linspace(0,2*pi,m,endpoint=False)
            g=anillos([P[i]+S_[i]*(W[i]*np.cos(a))[:,None]+N[i]*(W[i]*plano*np.sin(a)+W[i]*.10*np.cos(a*2))[:,None] for i in range(n)]);q_=np.cross(g[0][m*4]-g[0][m*3],g[0][m*3+1]-g[0][m*3]);G.append(g if q_@(g[0][m*3]-P[3])>0 else gira(g));T.append(np.repeat(t,m))
        W_=s.rig(h)
        if mueve:
            i,j=s.N.index('head'),s.N.index(mueve);t0=np.concatenate(T);X0=np.concatenate([g[0][:n*m] for g in G]);kd=KDTree(len(X0));[kd.insert(Vector(x),k) for k,x in enumerate(X0)];kd.balance()
            def W_(X):u=t0[[kd.find(Vector(x))[1] for x in X]];u=sua(u,.25,.8);w=np.zeros((len(X),s.M));w[:,i]=1-u;w[:,j]=u;return w
        o=s.pieza(nom,une(*G),mat,W_,tris or 90*len(G),1.1);bordea(o,np.clip((np.concatenate(T)-.5)*2.2,0,1)) if len(o.data.vertices)==sum(len(t) for t in T) else None;return o
    def coraza_(s,mat,met,y0=.785,y1=1.005,off=.050,ancho=1.02,gros=.014,tris=560,col=.040):
        """Peto y espaldar lisos, abombados y con canto dorado."""
        for nm,a0 in(('peto',0.),('espaldar',pi)):
            hs=np.linspace(-ancho,ancho,29);L=[]
            for t in np.linspace(0,1,13):
                R=A_([s.radio(y0+(y1-y0)*t,a0+a) for a in hs]);R=np.maximum(R,.118)
                for _ in range(12):R[1:-1]=.5*R[1:-1]+.25*(R[2:]+R[:-2])
                q=np.abs(hs)/ancho;y=y0+.020*q**2+(y1-col*np.clip(1-(q/.62)**2,0,1)-y0-.020*q**2)*t;r_=R+off+.014*np.sin(pi*t)*(1-q**2);L.append(np.stack([r_*np.sin(a0+hs),y,r_*np.cos(a0+hs)],1))
            L=A_(L)
            for _ in range(6):L[1:-1]=.5*L[1:-1]+.25*(L[2:]+L[:-2])
            g=anillos(list(L),False);c=np.cross(g[0][29+15]-g[0][15],g[0][16]-g[0][15]);d=A_([np.sin(a0),0,np.cos(a0)]);o=s.pieza(nm,g if c@d>0 else gira(g),mat,s.rig('body'),tris);s.remata(o,mat,gros,tris,vivo=met,rv=.009)
    def remata(s,o,mat,gros,tris,vivo=None,rv=.0075,lado=1):
        """Aligera la lámina respetando su borde, cose el ribete y da grosor."""
        o.data.calc_loop_triangles();n=len(o.data.loop_triangles);m=int(tris*1.45/2.15)
        if n>m:modif(o,'DECIMATE',ratio=m/n);aplica(o)
        c=vivo or s.viv.get(mat.name) if mat else vivo
        if c:
            V=verts(o);F=[tuple(p.vertices) for p in o.data.polygons];E={}
            for f in F:
                for a,b in zip(f,f[1:]+f[:1]):E.setdefault((min(a,b),max(a,b)),[]).append((a,b))
            sig={}
            for v in E.values():
                if len(v)==1:sig.setdefault(v[0][0],v[0][1])
            G=[]
            while sig:
                a,b=sig.popitem();L=[a]
                while b!=a and b in sig:L.append(b);b=sig.pop(b)
                P=V[L]
                if len(P)<6 or np.linalg.norm(np.diff(P,axis=0),axis=1).sum()<.10:continue
                P=np.concatenate([P,P[:1]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k=int(np.clip(l[-1]/.022,14,56));P=np.stack([np.interp(np.linspace(0,l[-1],k,endpoint=False),l,P[:,j]) for j in range(3)],1)
                for _ in range(2):P=.5*P+.25*(np.roll(P,1,0)+np.roll(P,-1,0))
                G.append(tubo(P,rv,6,True))
            if G:
                g=une(*G);W=lambda X:next(w for p,w,_ in s.pr if p is o)(X);s.pieza('ribete%d'%len(s.pr),g,s.T('goma',c,rug=.55) if isinstance(c,str) else c,W,sum(len(x[1]) for x in G)*2);s.pr.append(s.pr.pop(next(i for i,q in enumerate(s.pr) if q[0] is o)))
        if gros:modif(o,'SOLIDIFY',thickness=gros,offset=lado);aplica(o)
        o.data.calc_loop_triangles();o['tris']=max(int(o['tris']),len(o.data.loop_triangles)+10);return o
    def falda_(s,nom,mat,y0,y1,vuelo,off=.02,pl=10,amp=.012,gros=.010,tris=420,rasga=0.,a0=0.,a1=2*pi,n=72,m=12):
        cer=a1-a0>6.2;hs=np.linspace(a0,a1,n,endpoint=not cer);R=A_([s.radio(y0,a) for a in hs]);co=rasga*np.abs(np.sin(hs*7+1)*np.sin(hs*3)) if rasga else 0*hs;L=[]
        for _ in range(3):R[1:-1]=.5*R[1:-1]+.25*(R[2:]+R[:-2])
        for t in np.linspace(0,1,m):y=y0+(y1+co-y0)*t;r=R+off+vuelo*t**.8+amp*np.sin(pl*hs+.6*np.sin(3*hs))*(.2+t);L.append(np.stack([r*np.sin(hs),y+0*hs,r*np.cos(hs)],1))
        g=anillos(L,cer);q=np.cross(g[0][n]-g[0][0],g[0][1]-g[0][0]);c=A_([np.sin(hs[0]),0,np.cos(hs[0])]);o=s.pieza(nom,g if q@c>0 else gira(g),mat,s.rig('body'),tris*1.5);return s.remata(o,mat,gros,tris*1.5,lado=-1)
    def cascara(s,nom,mat,f,off=.016,gros=.014,tris=900,h='head',sub=2,liso=4):
        """Gorro o base de pelo sacada de la propia cabeza: borde continuo donde f = 0."""
        import bmesh
        V,F=s.mV,s.mF;ore=np.zeros(len(V),bool);b=bmesh.new();vs=[b.verts.new(x) for x in V];[b.faces.new([vs[i] for i in q]) for q in F]
        for _ in range(sub-1):bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=1,use_grid_fill=True)
        bmesh.ops.triangulate(b,faces=b.faces[:]);b.verts.index_update();V=A_([v.co[:] for v in b.verts]);F=np.array([[v.index for v in q.verts] for q in b.faces]);b.free()
        c=s.sk[1][1];d=V-c;d/=np.linalg.norm(d,axis=1)[:,None];r=A_([(lambda q:np.linalg.norm(A_(q[0])-c) if q[0] else 0)(s.bk.ray_cast(Vector(c+x*2),Vector(-x))) for x in d]);V=c+d*(r+off)[:,None]
        import scipy.sparse as sp
        a=np.r_[F[:,0],F[:,1],F[:,2]];e=np.r_[F[:,1],F[:,2],F[:,0]];M=sp.coo_matrix((np.ones(len(a)),(a,e)),(len(V),)*2).tocsr();M=((M+M.T)>0).astype(float);M=sp.diags(1/np.asarray(M.sum(1)).ravel())@M
        for _ in range(liso):V=.5*V+.5*(M@V)
        v=f(V);F=F[(v[F]>0).any(1)];X=V.copy();ka=np.full(len(V),9.)
        for i,j in((0,1),(1,2),(2,0),(1,0),(2,1),(0,2)):
            i,j=F[:,i],F[:,j];m=(v[i]<0)&(v[j]>=0);i,j=i[m],j[m];t=v[j]/(v[j]-v[i])
            for x,y_,z in zip(i,j,t):
                if z<ka[x]:ka[x]=z;X[x]=V[y_]+(V[x]-V[y_])*z
        F=F[~((v[F]<0)&(ka[F]>8)).any(1)];n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);F=F[np.linalg.norm(n,axis=1)>1e-9];u,iv=np.unique(F,return_inverse=True);F=iv.reshape(-1,3);X=X[u]
        o=s.pieza(nom,(X,F.tolist(),_caja(X,F)),mat,s.rig(h),tris);return s.remata(o,mat,gros,tris)
    def L_(s,*h):return [p for q,p in s.q if q in h]
    # ------------------------------------------------ cara y pelo
    def rostro(s,gesto,iris,ceja,claro=None,x=.116,r=.094,w=.088,hb=.026,hue='r',rub=True,pecas=False,labio='#b8485c',yb=None,dy=-.012,extra=(),grueso=.024,cejas=True,ala=0.,linea='#33201c'):
        """Boca, ojos, dientes y rubor sobre la cara; pinta también el cuerpo."""
        s.boca(gesto,y=(s.cy-.172) if yb is None else yb,w=w,h=hb);F=[lambda V,N:.60*sua(1-np.hypot((np.abs(V[:,0])-.165)/.062,(V[:,1]-s.cy+.115)/.040),0,.9)*(V[:,2]>.08)] if rub else []
        if pecas:F.append(lambda V,N:.55*np.max([sua(.0075-np.hypot(np.abs(V[:,0])-a,V[:,1]-s.cy+b),0,.003) for a,b in((.120,.100),(.150,.112),(.137,.130),(.170,.098),(.105,.122))],0)*(V[:,2]>.1))
        s.cuerpo(s.pel,borde=suma(*F,*extra) if F or extra else None,borde2=dentro(s.bo,.010));y,h=s.bz(0);z=s.zf(0,y)
        if hb>.018:s.lengua('#e8607c')
        L=[[(X,yy+s.bd[3]*(X/w)**2*.9,s.zf(X,y+s.bd[3]*(X/w)**2)-.016-.5*X*X) for X in np.linspace(-w*.80,w*.80,11)] for yy in(y+h*1.1,y+h*.55,y+h*.12)];g=anillos(L,False);c=np.cross(g[0][11+5]-g[0][5],g[0][6]-g[0][5]);o=hb>.018 and s.pieza('dientes',g if c[2]>0 else gira(g),s.T('hueso','#fffdf8','#f4ece0',rug=.12),s.rig('head'),60)
        if o:modif(o,'SOLIDIFY',thickness=.012,offset=-1);aplica(o)
        s.mirada(gesto,iris,s.pel,x=x,y=s.cy+dy,r=r,claro=claro,hue=hue,ceja=ceja,grueso=grueso,hunde=.70,mira=(.10,.01,1),cejas=cejas);s.gs=gesto;s.pestañas(s.T('laca',linea,rug=.35),.0105 if ala else .0075,ala)
    def pestañas(s,mat,gr=.0075,ala=0.,gesto=None):
        """Línea oscura sobre el borde del párpado de arriba; ala > 0 la alarga hacia fuera."""
        x,y,z,r=s.oj;ab,ira=GESTO[gesto or s.gs][:2]
        for k in(1,-1):
            C=A_([k*x,y,z]);ax=A_([-k*ira,1.,.22]);ax/=np.linalg.norm(ax);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(ax,u);co=ab-.02;P=[]
            for g in np.linspace(0,2*pi,120,endpoint=False):
                p=C+r*1.165*(ax*co+np.sqrt(1-co*co)*(u*np.cos(g)+w*np.sin(g)))
                if p[2]>s.zf(p[0],p[1])-.004:P.append(p)
            P=sorted(P,key=lambda p:p[0]*k);P=corta(P,16)
            if ala:P=np.concatenate([P,[P[-1]+A_([k*.35,.45,-.35])*ala,P[-1]+A_([k*.65,1.05,-.75])*ala]])
            n=len(P);s.pieza('pest%d'%k,tubo(P,gr*np.interp(np.linspace(0,1,n),[0,.25,.75,1],[.35,1,1.25,.12]),8,arr=(0,0,1)),mat,s.rig('head'),90)
    def sup(s,az,el,o=(0,1.44,-.015)):
        """Punto y normal del cráneo en una dirección (az 0 = frente, el = altura)."""
        d=Vector((math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)));O=Vector(o);r=s.bk.ray_cast(O+d*2,-d);return A_(r[0]),A_(r[1])*(1 if A_(r[1])@A_(d)>0 else -1)
    def casquete(s,mat,frente=1.60,nuca=1.24,off=.016,lado=1.42,tris=900,gros=.016,nom='pelo'):
        """Base del pelo: cubre el cráneo por encima de la línea frente-lado-nuca."""
        def lin(V):a=np.abs(np.arctan2(V[:,0],V[:,2]))/pi;return np.interp(a,[0,.22,.34,.46,.60,1],[frente,frente-.02,lado+.06,lado,lado-.06,nuca])
        if hasattr(s,'mV'):return s.cascara(nom,mat,lambda V:V[:,1]-lin(V),off,gros,tris)
        s.concha(nom,mat,s.sk[1:3],lambda V:V[:,1]-lin(V),off,gros,tris,'head',.010)
    def filo(s,nom,mat,frente,nuca,lado,off=.03,r=.022,ondas=.10,tris=520):
        """Ribete por todo el borde de un casquete."""
        P=[]
        for a in np.linspace(0,2*pi,64,endpoint=False):
            u=min(a,2*pi-a)/pi;y=np.interp(u,[0,.22,.34,.46,.60,1],[frente,frente-.02,lado+.06,lado,lado-.06,nuca]);d=Vector((math.sin(a),0,math.cos(a)));q=s.bk.ray_cast(Vector((0,y,-.015))+d*2,-d);P.append(A_(q[0])+A_(d)*off)
        P=A_(P)
        for _ in range(3):P=.5*P+.25*(np.roll(P,1,0)+np.roll(P,-1,0))
        s.pieza(nom,tubo(P,r*(1+ondas*np.sin(np.arange(64)*2.4)),9,True),mat,s.rig('head'),tris)
    def mata(s,nom,mat,L,h='head',plano=.45,tris=None,perf=(.55,.85,1,1,.92,.75,.52,.27,.03),out=.010):
        """Mechones por (az, el, dirección tangente, largo, ancho, caída): nacen pegados al cráneo."""
        R=[]
        for az,el,d,l,w,c in L:p,n=s.sup(az,el);d=A_(d,float);d=d/np.linalg.norm(d);d=d-n*min(0,d@n)*1.0;R.append((p+n*out,d+n*.06,l,w,c))
        s.mechones(nom,R,mat,h,plano=plano,tris=tris,perf=perf)
    # ------------------------------------------------ ropa
    def bra_(s,V):
        """Recorrido por el brazo: 0 hombro, 1 codo, 2 muñeca; -1 fuera del brazo."""
        X=np.abs(np.asarray(V)*[1,0,0])+np.asarray(V)*[0,1,1];a,e,m=(es.P[k+'_L'] for k in('arm','fore','hand'));u=(e-a);v=(m-e);t=np.where((X-e)@(u/np.linalg.norm(u)+v/np.linalg.norm(v))<0,(X-a)@u/(u@u),1+(X-e)@v/(v@v));da=np.min([_dk(p,X) for p in s.L_('arm_','fore_','hand_')],0);db=np.min([_dk(p,X) for p in s.L_('body','hips')],0);return np.where(da<db,np.maximum(t,0),-1)
    def camisa(s,mat,y0=.60,y1=1.085,manga=1.9,off=.013,gros=.010,tris=1700,abre=None,nom='camisa',ar=.003,rel=None,paso=.0068):
        """Prenda de torso con mangas hasta `manga`; abre(y) = medio hueco por delante."""
        def f(V):
            t=s.bra_(V);r=np.minimum(np.where(t>=0,(manga-t)*.2,V[:,1]-y0),y1-V[:,1]);return np.minimum(r,np.where((V[:,2]>0)&(t<.4),np.abs(V[:,0])-abre(V[:,1]),1)) if abre else r
        L=s.L_('body','hips')+(s.L_('arm_','fore_') if manga>0 else []);return s.concha(nom,mat,L,f,off,gros,tris,paso=paso,rel=rel or (lambda P:ar*np.sin(P[...,1]*70+np.sin(P[...,0]*24)*2)))
    def calzon(s,mat,y0=.20,y1=.70,off=.016,tris=1100,ar=.004,nom='pantalon',gros=.011,hol=0.):
        s.concha(nom,mat,s.L_('hips','body','leg_','shin_'),lambda V:np.minimum(y1-V[:,1],V[:,1]-y0),off,gros,tris,paso=.0068,rel=lambda P:ar*np.sin(P[...,1]*62+np.sin(P[...,0]*26)*2)-hol*np.clip((.52-P[...,1])/.2,0,1))
    def botas(s,mat,suela,alto=.26,puño=None,w=1.,punta=1.,cana=.066,tris=520,plat=0.):
        x,_,z,_,_=s.pie;f=es.P['foot_L'];r=es.P['shin_L'];q=f+(r-f)*max(.05,(alto-f[1])/(r[1]-f[1]))
        L=[E_((x,.052,z+.004),(.064*w,.062,.118*punta),.03,1),E_((x,.050,z+.070*punta),(.062*w,.056,.066),.03,1),C_((f[0],.09,-.012),tuple(q),cana*.92,cana,.03,*M1)];V,F=_malla(L,.0085);V[:,1]=np.maximum(V[:,1],.012)
        o=s.pieza('botas',(V,F.tolist(),_caja(V,F)),mat,lambda X:s.pesa(X),tris*2);k=np.clip((V[:,1]-(alto-.012))/.012,0,1);bordea(o,k)
        G=[]
        for k in(1,-1):
            a=np.linspace(0,2*pi,28,endpoint=False);zc=z+.014*punta;pf=lambda y,e:[(k*x+(.066*w+e)*np.sin(t)*(1+.12*np.cos(t)),y,zc+(.129*punta+e)*np.cos(t)) for t in a];g=anillos([[(k*x,0,zc)]*28,pf(0,-.004),pf(.003,.002),pf(.030+plat,.004),pf(.034+plat,-.004),[(k*x,.030+plat,zc)]*28]);c=np.cross(g[0][28*3]-g[0][56],g[0][57]-g[0][56]);G.append(g if c@(g[0][56]-[k*x,.02,zc])>0 else gira(g))
        s.pieza('suelas',une(*G),suela,lambda X:np.where((X[:,0]>0)[:,None],s.rig('foot_L')(X),s.rig('foot_R')(X)),260)
        if puño:
            for q_,k in(('L',1),('R',-1)):s.pieza('vuelta'+q_,tubo([(k*(q[0]+(cana+.010)*np.sin(a)),q[1]-.006,q[2]+(cana+.010)*np.cos(a)) for a in np.linspace(0,2*pi,24,endpoint=False)],.022,8,True),puño,s.rig('shin_'+q_),190)
    def guante_(s,mat,hasta=1.72,off=.007,puño=None,tris=460,dedos=False):
        """Guantes hasta `hasta` del antebrazo; dedos=True deja las puntas al aire."""
        o=s.concha('guantes',mat,s.L_('hand_','fore_'),lambda V:np.minimum((s.bra_(V)-hasta)*.2,(2.42-s.bra_(V))*.2 if dedos else 1),off,.006,tris*2,paso=.007);s.pr[-1]=(s.pr[-1][0],s.pesa,s.pr[-1][2])
        if puño:
            a=es.P['fore_L']+(es.P['hand_L']-es.P['fore_L'])*(hasta-1)
            for q,k in(('L',1),('R',-1)):s.aro2_('puñog'+q,puño,a,s.dm,.050,.016,'fore_'+q,k)
    def aro2_(s,nom,mat,c,d,R,r,h,k=1,plano=1.,tris=170):
        d=A_(d)/np.linalg.norm(d);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);s.pieza(nom,tubo([(A_(c)+(u*np.cos(a)+v*np.sin(a))*R)*[k,1,1] for a in np.linspace(0,2*pi,24,endpoint=False)],r,8,True,arr=tuple(d*[k,1,1]),plano=plano),mat,s.rig(h),tris)
    def faldon(s,nom,mat,y0,y1,vuelo,pl=9,amp=.010,off=.016,tris=520,a0=0.,a1=2*pi,rasga=0.,gros=.010):
        """Falda o faldón: sigue a la cadera y, hacia abajo, a cada muslo."""
        o=s.falda_(nom,mat,y0,y1,vuelo,off,pl,amp,gros,tris,rasga,a0,a1);i=s.N.index
        def W(X):t=np.clip((y0-X[:,1])/max(.05,y0-.36),0,1)*.75;l=np.clip(X[:,0]/.16+.5,0,1);w=np.zeros((len(X),s.M));w[:,i('hips')]=1-t;w[:,i('leg_L')]=t*l;w[:,i('leg_R')]=t*(1-l);return w
        s.pr[-1]=(s.pr[-1][0],W,s.pr[-1][2]);return o
    def capa_h(s,mat,y0=1.03,y1=.26,vuelo=.20,ab=1.35,forro=None,pl=7,amp=.016,off=.022,tris=700):
        i=s.N.index
        def W(X):t=sua(X[:,1],.80,.56);t=t*t*(3-2*t);u=sua(X[:,1],y0-.10,y0-.02);w=np.zeros((len(X),s.M));w[:,i('cape')]=(1-t)*(1-u);w[:,i('cape2')]=t*(1-u);w[:,i('body')]=u;return w
        s.falda_('capa',mat,y0,y1,vuelo,off,pl,amp,.010,tris,0,pi-ab,pi+ab);s.pr[-1]=(s.pr[-1][0],W,s.pr[-1][2])
        if forro:s.falda_('forro',forro,y0-.01,y1+.012,vuelo-.012,off-.019,pl,amp,.005,tris*2//3,0,pi-ab+.03,pi+ab-.03);s.pr[-1]=(s.pr[-1][0],W,s.pr[-1][2])
    def cinto_h(s,mat,met,y=.685,r=.022,off=.024,heb=1.):
        s.aro_('cinto',mat,y,r,off,h='body',tris=300,plano=1.25);z=s.radio(y,0)+off+r*.9
        if heb:s.pieza('hebilla',tubo([(.036*heb*np.sign(np.cos(a))*abs(np.cos(a))**.4,y+.031*heb*np.sign(np.sin(a))*abs(np.sin(a))**.4,z) for a in np.linspace(0,2*pi,24,endpoint=False)],.0095,8,True,arr=(0,0,1)),met,s.rig('body'),170)
    def bolsa(s,mat,met,a=1.2,y=.64,k=1.,off=.045):
        R=s.radio(y,a)+off;c=A_([R*np.sin(a),y,R*np.cos(a)]);s.pieza('bolsa%d'%len(s.pr),pon(caja_((0,0,0),.046*k,.028*k,.048*k,.5),c,(0,1,0),(np.sin(a),0,np.cos(a))),mat,s.rig('body'),110);s.pieza('tapa%d'%len(s.pr),pon(caja_((0,.026*k,.004),.050*k,.032*k,.024*k,.5),c,(0,1,0),(np.sin(a),0,np.cos(a))),mat,s.rig('body'),90);s.pieza('broche%d'%len(s.pr),bola(c+A_([np.sin(a),0,np.cos(a)])*.038*k+[0,.012*k,0],[.010]*3,8,6),met,s.rig('body'),40)
    def banda_(s,nom,mat,P,r=.016,plano=1.6,tris=240,alza=.032):
        """Correa cruzada por el pecho y la espalda, pegada al torso; P: [(ángulo, altura)]."""
        Q=[]
        for a,y in P:R=s.radio(y,a)+alza;Q.append((R*np.sin(a),y,R*np.cos(a)))
        Q=corta(Q,40);G=[];s.pieza(nom,tubo(Q,r,7,arr=(0,0,1),plano=.6),mat,s.rig('body'),tris)
    def hombreras(s,mat,met,r=.078):
        for q,k in(('L',1),('R',-1)):
            c=es.P['arm_L']*[k,1,1]+[k*.020,.026,0];d=A_([k*.72,.70,0]);g=pon(torneado([(r*1.08,-.030),(r*1.10,-.018),(r*1.02,.004),(r*.82,.034),(r*.45,.056),(.001,.064)],22),c,d);W=lambda X,q=q:.5*s.rig('body_')(X) if 0 else (lambda w:w)(self_w(s,q,len(X)));s.pieza('hombrera'+q,g,mat,W,170);s.pieza('hombrerab'+q,pon(tubo([(r*1.10*np.sin(a),-.024,r*1.10*np.cos(a)) for a in np.linspace(0,2*pi,24,endpoint=False)],.011,7,True),c,d),met,W,170)
def self_w(s,q,n):w=np.zeros((n,s.M));w[:,s.N.index('body')]=.45;w[:,s.N.index('arm_'+q)]=.55;return w
PU=es.P['arma_L'];DM=es._g  # puño izquierdo y dirección del antebrazo en reposo
def tiro_(pos,mano,eje=(0,0,1),lado=(1,0,0),oculto=True):
    """Antes de nuevo(): dónde nace el proyectil y de qué mano cuelga."""
    es.P['tiro']=A_(pos,float);es.PA['tiro']='hand_'+mano;es.SUELTO['tiro']=.001 if oculto else 1.;es.TIRO_D[:]=[A_(eje,float),A_(lado,float)]
def orbe_(s,c1,c2,r=.055,n=0):
    """Bola de magia que sale del bastón; está escondida hasta que ataca."""
    p=es.P['tiro'];s.luz(bola(p,[r]*3,12,8),'tiro',c1,1.)
    for k in(1,-1):s.luz(tubo([p+A_([r*1.45*np.cos(a)*k,r*1.45*np.sin(a)*.45*k,r*1.45*np.sin(a)]) for a in np.linspace(0,2*pi,16,endpoint=False)],.007,5,True),'tiro',c2,.9)
def nuevo(id,est,piel='#f4c4a0',osc='#7c3c2c',cola=False,rubor='#ec8478'):
    s=Heroe(id,est,cola);s.piel(piel,rubor,osc,True)
    if not cola:s.pel=s.T('goma',piel,'#%02x%02x%02x'%tuple(int(x) for x in _hex(piel)*[.97,.93,.90]),rubor,borde2='#4c1018',borde3=osc,rel=.10,rug=.50)
    return s
ACERO=lambda s:s.T('hierro','#c4d0e4','#94a4c0','#f0f6ff',rug=.24)
DOR=lambda s:s.T('hierro','#fcc83c','#dc9820','#fff0a0',rug=.24)
CUERO=lambda s,a='#7c4824',b='#5c3014':s.T('cuero',a,b,'#c88c4c',rug=.5)
def TELA(s,a,b,c=None,**k):
    """Tela lisa; si lleva color de borde, cada prenda sale con un ribete cosido de ese color."""
    m=s.T('lino',a,b,b,rel=.42,esc=.045,**k)
    if c:s.viv[m.name]=c
    return m
if __name__=='__main__' and sys.argv[1]=='mani':
    # maniquí sin texturas para revisar las animaciones de un estilo
    from salida import escribe as esc,cuatro,normales
    est=sys.argv[2];s=Heroe('x_'+est,est);s.cuerpo_h();s.cara_h();ms=[]
    for h,L,mt in((None,[p for h,p in s.q if h!='head'],0),('head',[p for h,p in s.q if h=='head'],0)):
        V,F=_malla(L,.012);W=(s.rig('head') if h else s.pesa)(V);j,w=cuatro(W);ms.append(dict(V=V,N=-normales(V,F) if (np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*(V[F].mean(1)-V.mean(0))).sum()<0 else normales(V,F),J=j,W=w,I=F,mat=mt))
    def pal(q,L):
        c,k=s.mano_(q);d=A_([.10*k,.55,.75]);d/=np.linalg.norm(d);g=tubo([c-d*.12,c,c+d*L],[.02,.02,.015],8,arr=(1,0,0));V=np.asarray(g[0]);F=np.array(g[1]);F=np.concatenate([F[:,:3],F[:,[0,2,3]]]);j,w=cuatro(s.rig('hand_'+q)(V));ms.append(dict(V=V,N=normales(V,F),J=j,W=w,I=F,mat=1))
    for q in{'dagas':'LR','punos':'','arco':'L'}.get(est,'R'):pal(q,.45)
    g=tubo([es.P['cape']+[0,0,0],es.P['cape']+[0,-.17,-.035],es.P['cape2'],(0,.45,-.25),(0,.22,-.28)],[.12,.15,.17,.19,.21],12,plano=.06,arr=(0,0,1));V=np.asarray(g[0]);F=np.array(g[1]);F=np.concatenate([F[:,:3],F[:,[0,2,3]]]);t=sua(V[:,1],.78,.58);W=np.zeros((len(V),s.M));W[:,s.N.index('cape')]=1-t;W[:,s.N.index('cape2')]=t;j,w=cuatro(W);ms.append(dict(V=V,N=normales(V,F),J=j,W=w,I=F,mat=2))
    esc('n_x_%s.glb'%est,s.g,s.N,s.B,ms,[dict(name='a_'+n,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=c,metallicFactor=0,roughnessFactor=.6)) for n,c in(('p',[.8,.5,.35,1]),('w',[.7,.75,.85,1]),('c',[.7,.08,.06,1]))],[],'x');os._exit(0)
