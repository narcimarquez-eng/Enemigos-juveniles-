# Protagonistas, tercera tanda: ajolote buzo, caballero de papel, pez en su pecera, gólem de musgo, nube de tormenta, cactus pistolero, tetera maga y calabaza de paja.
from heroe import *
from fauna import _malla,_bvh,_caja
from heroes2 import ojitos,linea
CI=lambda n:np.linspace(0,2*pi,n,endpoint=False)
def arbol(g):return BVHTree.FromPolygons([Vector(x) for x in A_(g[0])],[list(map(int,f)) for f in g[1]])
def frente(s,g):
    """La cara se dibuja sobre esta malla."""
    b=arbol(g)
    def zf(x,y,_=None):r=b.ray_cast(Vector((x,y,3)),Vector((0,0,-1)));return r[0][2] if r[0] is not None else 0.
    s.zf=zf;s.Bv=b;return b
def sale(b,az,el,c):
    d=A_([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]);h=b.ray_cast(Vector(A_(c)+d*2),Vector(-d));p,n=A_(h[0]),A_(h[1]);return p,(n if n@d>0 else -n)
def cabeza(s,L,mat,tris=1500,paso=.0085,esc=1.5,nom='cara'):
    s.sk=L;s.bk=_bvh(L);V,F=_malla(L,paso);g=(V,F.tolist(),_caja(V,F));frente(s,g);return s.pieza(nom,g,mat,s.rig('head'),tris,esc),V
def mofletes(o,V,x,y,a=.042,b=.027,k=1.5):bordea(o,np.clip(1-np.hypot((np.abs(V[:,0])-x)/a,(V[:,1]-y)/b),0,1)*k*(V[:,2]>0))
def cuentas(s,x,y,r=.030,alto=1.4,col='#1c1828'):ojitos(s,x,y,s.zf(x,y)-.004,r,alto,col)
def sonrisa(s,w,y,c,r=.006,col='#7c3c34',e=.003):P=[(x,y+c*(x/w)**2,s.zf(x,y+c*(x/w)**2)+e) for x in(-w,-w*.5,0,w*.5,w)];linea(s,'boca',P,r,s.T('laca',col,rug=.4),n=16)
def risa(s,w,h,y,col='#7c2c34',len_='#f07c88'):
    g=[(w*np.cos(a),(h if np.sin(a)<0 else h*.12)*np.sin(a)) for a in CI(30)];V=[(x*q,y+Y*q,s.zf(x*q,y+Y*q)+.003) for q in(.001,.35,.7,1) for x,Y in g];F=[f for k in range(3) for j in range(30) for f in([k*30+j,(k+1)*30+j,(k+1)*30+(j+1)%30],[k*30+j,(k+1)*30+(j+1)%30,k*30+(j+1)%30])];V=A_(V);s.pieza('boca',(V,F,[V[f][:,:2] for f in F]),s.T('laca',col,rug=.3,rel=0,hueco=0),s.rig('head'),200,1.4);s.disco_('lengua',(0,y-h*.66),(w*.50,h*.26),s.T('laca',len_,rug=.3,rel=0,hueco=0),.0055)
def placa(P,g=.012):
    """Lámina plana de contorno P [(x, y)] con grosor, mirando a +z."""
    P=A_(P);c=P.mean(0);L=[[(x*q+c[0]*(1-q),y*q+c[1]*(1-q),z) for x,y in P] for q,z in((.001,-g),(.97,-g),(1,-g*.6),(1,g*.6),(.97,g),(.001,g))];r=anillos(L);V=A_(r[0]);k=len(P)*2;n=np.cross(V[k+len(P)]-V[k],V[k+1]-V[k]);return r if n@(V[k]-[c[0],c[1],0])>0 else gira(r)
def planta(g,c,d=(0,0,1),u=(0,1,0)):
    d=A_(d,float);d/=np.linalg.norm(d);u=A_(u,float);u-=d*(u@d);u/=np.linalg.norm(u);x=np.cross(u,d);return A_(g[0])@np.stack([x,u,d])+A_(c),g[1],g[2]
def aristas(g):
    """Separa las caras: cada una queda plana, como papel doblado o piedra tallada."""
    V=[];F=[];U=[]
    for f,u in zip(g[1],g[2]):
        for j in range(1,len(f)-1):
            t=[f[0],f[j],f[j+1]];P=A_([g[0][i] for i in t])
            if np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0]))<1e-7:continue
            n=len(V);V+=list(P);F.append([n,n+1,n+2]);U.append([u[0],u[j],u[j+1]])
    return A_(V),F,U
def roca(c,r,sem=0,n=9,m=6,k=.13):
    """Pedrusco: bola de pocas caras con bultos."""
    g=bola((0,0,0),[1,1,1],n,m);V=A_(g[0]);R=np.random.default_rng(sem);D=R.normal(size=(7,3));D/=np.linalg.norm(D,axis=1)[:,None];q=V/(np.linalg.norm(V,axis=1)[:,None]+1e-9);h=1+k*np.sin(q@D.T*3+R.uniform(0,6,7)).mean(1)*2;q=np.sign(q)*np.abs(q)**.78;return q*h[:,None]*A_(r)+A_(c),g[1],g[2]
def brazo(s,q):
    """Peso de lo que se calza en el brazo (rig('arm_') es para lo que se empuña)."""
    i=s.N.index('arm_'+q)
    def W(X):w=np.zeros((len(X),s.M));w[:,i]=1;return w
    return W
RAYO=[(.02,.50),(.20,.50),(.07,.12),(.22,.12),(-.12,-.52),(-.02,-.08),(-.18,-.08)]
def f_axo():
    s=nuevo('axo','baston','#ffb8c4',cola=True,rubor='#ff7c98');T=s.T;s.cuerpo_h(1.02,.94,.96,.94,1.02,1.06);pi_=T('goma','#ffc0cc','#f498ac','#ff7c98',rel=.08,rug=.42);s.cy=1.40;W=s.rig('head')
    Q,R=perfil([(0,.62,-.08),(0,.54,-.22),(0,.50,-.36),(0,.56,-.52),(0,.68,-.62)],[.050,.052,.044,.032,.012],14)
    for j in range(13):s.mus('cape' if Q[j][2]>-.32 else 'cape2',C_(tuple(Q[j]),tuple(Q[j+1]),R[j],R[j+1],.01))
    s.cuerpo2(pi_);o,V=cabeza(s,[C_((0,1.05,0),(0,1.20,0),.075,.10,.06),E_((0,1.385,-.01),(.330,.215,.250),.10),E_((0,1.300,.060),(.250,.125,.205),.08)],pi_,1700);mofletes(o,V,.215,1.318,.045,.028)
    cuentas(s,.190,1.400,.030,1.35);risa(s,.070,.052,1.318)
    # aleta de la cola
    q=A_(Q);P=[(-z,y+.115*np.sin(pi*t)**.7) for (x,y,z),t in zip(q,np.linspace(.12,.98,len(q)))]+[(-z,y-.085*np.sin(pi*t)**.7) for (x,y,z),t in list(zip(q,np.linspace(.12,.98,len(q))))[::-1]];g=planta(placa(P,.007),(0,0,0),(1,0,0));i,j=s.N.index('cape'),s.N.index('cape2')
    def Wc(X):t=sua(-X[:,2],.28,.38);w=np.zeros((len(X),s.M));w[:,i]=1-t;w[:,j]=t;return w
    ma=T('goma','#ff5c8c','#d83c74','#ffa0c0',rug=.4,rel=.1);s.pieza('aletac',g,ma,Wc,260)
    # branquias: tres plumas por lado
    G=[];H=[]
    for k in(1,-1):
        for a,l in((.72,.235),(.22,.255),(-.26,.215)):
            p0=A_([k*.285,1.440+.12*a,-.055]);d=A_([k*np.cos(a),np.sin(a)+.10,-.30]);d/=np.linalg.norm(d);n=np.cross(d,[0,0,1.]);n/=np.linalg.norm(n);P,r=perfil([p0-d*.03,p0+d*l*.5,p0+d*l*.9+A_([0,.035,0])],[.036,.026,.012],12);G.append(tubo(P,r,9))
            for t in np.linspace(.22,.95,8):
                c=P[int(t*11)]
                for u in(1,-1):e=n*u+d*.75;e/=np.linalg.norm(e);m=.092*np.sin(pi*(t*.72+.22));H.append(tubo([c,c+e*m*.55,c+e*m+d*.018],[.0135,.0135,.004],6))
    s.pieza('branquias',une(*G),pi_,W,560);s.pieza('plumas',une(*H),ma,W,1700)
    # chubasquero, gafas de bucear, botas de agua
    am=TELA(s,'#ffc82c','#e8a014','#fff0b0');s.camisa(am,.60,1.085,1.62,.026,.014,2000,None,'chubasquero',.002);s.faldon('vuelo',am,.665,.43,.080,6,.006,.034,620);na=T('goma','#ff6c2c','#dc4c14',rug=.35);bl=TELA(s,'#fff8e8','#e4d8c0')
    for y in(.96,.84,.72,.56):z=(s.radio(max(y,.62),0) if y>.6 else .20)+.040;s.pieza('boton%d'%int(y*100),pon(torneado([(.024,-.006),(.024,.006),(.014,.012),(.001,.010)],16),(0,y,z),(0,.05,1)),na,s.rig('body' if y>.6 else 'hips'),70)
    s.aro_('capucha',am,1.085,.050,.034,ondas=.05,h='body',tris=440,inc=-.030,plano=.9);s.pieza('capu',bola((0,1.02,-.18),(.120,.090,.070),18,12),am,s.rig('body'),200)
    for q,k in(('L',1),('R',-1)):s.aro2_('puñom'+q,na,es.P['fore_L']+(es.P['hand_L']-es.P['fore_L'])*.62,s.dm,.060,.016,'fore_'+q,k)
    s.calzon(TELA(s,'#2c74b0','#1c5488'),.30,.56,.014,ar=.002);s.botas(na,T('goma','#fff0d8','#e0ccb0',rug=.5),.27,T('goma','#ffc82c',rug=.4),1.18,1.10,.070,plat=.012)
    b=s.Bv;G=[];ne=T('goma','#24344c','#182438',rug=.4)
    for k in(1,-1):
        p,n=sale(b,k*.34,.80,(0,1.385,-.01));p=p+n*.018;s.pieza('gafa%d'%k,pon(torneado([(.001,-.02),(.066,-.02),(.076,.0),(.074,.026),(.058,.032),(.056,.018)],26),p,tuple(n)),na,W,260);s.pieza('cristal%d'%k,pon(torneado([(.058,.012),(.040,.024),(.001,.030)],24),p,tuple(n)),T('laca','#5cd8f0','#2ca8d0',rug=.06,rel=0),W,130)
    P=[sale(b,a,.80-.55*abs(a)/pi*1.2,(0,1.385,-.01)) for a in np.linspace(.62,2*pi-.62,26) if 1];P=[sale(b,(a if a<pi else a-2*pi),.80-.55*min(a,2*pi-a)/pi*1.2,(0,1.385,-.01)) for a in np.linspace(.62,2*pi-.62,26)];s.pieza('goma',tubo([p+n*.010 for p,n in P],.017,7),ne,W,260)
    # tridente
    or_=DOR(s);p,d=s.palo('R',T('cuero','#2c9c94','#1c7470',rug=.4),(.50,.38),.018,(.04,.98,.18),'asta');x=A_([1.,0,0]);x-=d*(x@d);x/=np.linalg.norm(x);s.pieza('tridente',une(tubo([p-d*.03,p+d*.07,p+d*.17,p+d*.23],[.022,.018,.020,.002],8),*[tubo([p+d*.02,p+d*.035+x*k*.055,p+d*.075+x*k*.080,p+d*.15+x*k*.078,p+d*.20+x*k*.074],[.016,.016,.016,.017,.002],8) for k in(1,-1)],bola(p,[.030]*3,12,8)),or_,s.rig('arm_R'),520);s.fin()
def f_pli():
    s=nuevo('pli','espada','#f4f0e6');T=s.T;s.cuerpo_h(.90,.90,.84,.84,.90,.94);s.cy=1.41;W=s.rig('head')
    pa=T('laca','#fbf8f0','#e4dccc','#9cc4f0',rug=.75,rel=.12,hueco=.1);ro=T('laca','#f0483c','#c82c28','#ffd0c0',rug=.70,rel=.12);az=T('laca','#3c84e0','#2460b4','#c0e0ff',rug=.70,rel=.12);am=T('laca','#ffcc3c','#e0a020',rug=.7,rel=.1);ti=T('laca','#28304c',rug=.5,rel=0);s.cuerpo2(T('laca','#e8e0d0','#ccc0ac',rug=.8))
    # cabeza plegada: prisma de ocho lados con la frente en pico
    def octo(y,a,b,f=0.):return [(a*x,y+f*max(z,0),b*z) for x,z in((0,1.10),(.72,.78),(1.05,0),(.66,-.80),(0,-1.02),(-.66,-.80),(-1.05,0),(-.72,.78))]
    g=anillos([octo(1.145,.03,.03),octo(1.170,.150,.150),octo(1.315,.285,.262),octo(1.480,.292,.270),octo(1.620,.200,.190),octo(1.640,.02,.02)]);g=g if np.cross(A_(g[0][24])-g[0][16],A_(g[0][17])-g[0][16])@A_(g[0][16])>0 else gira(g);frente(s,g);s.pieza('cabeza',aristas(g),pa,W,300,1.6)
    s.pieza('cuello',aristas(torneado([(.050,1.05),(.062,1.10),(.050,1.17)],6)),pa,W,60)
    cuentas(s,.105,1.395,.027,1.5,'#28304c');sonrisa(s,.040,1.292,.014,.0065,'#28304c');s.disco_('mof1',(.175,1.322),(.026,.016),T('laca','#ff9c94',rug=.7,rel=0),.003);s.disco_('mof2',(-.175,1.322),(.026,.016),T('laca','#ff9c94',rug=.7,rel=0),.003)
    # gorro de barco de papel
    def barco(k):
        P=[(-.43,1.555),(-.30,1.500),(0,1.475),(.30,1.500),(.43,1.555),(.215,1.690),(0,1.905),(-.215,1.690)];z=[.03,.225,.300,.225,.03,.120,.012,.120];return [(x,y,k*zz) for (x,y),zz in zip(P,z)]
    A=barco(1);B=barco(-1);V=A_(A+B);C=[(0,1.700,.170),(0,1.700,-.170)];V=np.vstack([V,C]);F=[[16,i,(i+1)%8] for i in range(8)]+[[17,8+(i+1)%8,8+i] for i in range(8)]+[[i,8+i,8+(i+1)%8,(i+1)%8] for i in(4,5,6,7)];g=(V,F,[V[f][:,:2] for f in F]);s.pieza('gorro',aristas(g),ro,W,200,1.5)
    s.pieza('vueltag',une(*[aristas((A_(V_:=[(-.445,1.545,k*.02),(-.30,1.478,k*.245),(0,1.452,k*.325),(.30,1.478,k*.245),(.445,1.545,k*.02),(.300,1.560,k*.232),(0,1.560,k*.290),(-.300,1.560,k*.232)]),[f if k>0 else f[::-1] for f in([0,1,7],[1,2,6,7],[2,3,5,6],[3,4,5])],[[(0,0),(.1,0),(.1,.1)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(0,0),(.1,0),(.1,.1)]])) for k in(1,-1)]),am,W,160)
    # cuerpo, mangas y perneras de papel doblado
    s.pieza('torso',aristas(torneado([(.001,.60),(.150,.60),(.125,.76),(.178,.985),(.095,1.085),(.001,1.09)],8)),az,s.rig('body'),160,1.5);s.pieza('estrella',planta(placa([((.058 if j%2==0 else .026)*np.sin(j*pi/5),(.058 if j%2==0 else .026)*np.cos(j*pi/5)) for j in range(10)],.008),(0,.905,.166),(0,-.15,1)),am,s.rig('body'),130)
    H=s.rig('hips');G=[]
    for j in range(8):
        a,b=j*pi/4,(j+1)*pi/4;P=lambda t,r,y:(r*np.sin(t),y,r*np.cos(t));V=A_([P(a,.150,.665),P(b,.150,.665),P(b,.245,.505),P((a+b)/2,.262,.420),P(a,.245,.505)]);V2=V*[.93,1,.93];V=np.vstack([V,V2]);F=[[0,4,3,2,1][::-1],[5,9,8,7,6]];F=[[0,1,2,3,4],[9,8,7,6,5]]
        n=np.cross(V[1]-V[0],V[4]-V[0]);F=F if n@(V[0]*[1,0,1])>0 else [f[::-1] for f in F];G.append(aristas((V,F,[V[f][:,:2] for f in F])))
    s.pieza('faldilla',une(*G),ro,H,220);a_,f_,h_=(es.P[k+'_L'] for k in('arm','fore','hand'))
    def tuboq(p,q,r0,r1,n=5,pl=1):
        p,q=A_(p),A_(q);l=np.linalg.norm(q-p);K=[(.001,0),(r0,0)]+[((r0+(r1-r0)*t)*(1 if j%2 else .86),l*t) for j,t in enumerate(np.linspace(0,1,pl+2)[1:-1])]+[(r1,l),(.001,l)];return aristas(pon(torneado(K,n),p,tuple(q-p)))
    l_,r_,t_=(es.P[k+'_L'] for k in('leg','shin','foot'))
    for q,k in(('L',1),('R',-1)):
        m=A_([k,1,1]);s.pieza('manga'+q,tuboq(a_*m+A_([-k*.02,.02,0]),(a_*.05+f_*.95)*m,.068,.086),ro,brazo(s,q),90);s.pieza('antebrazo'+q,tuboq(f_*m,(f_*.12+h_*.88)*m,.046,.064),pa,s.rig('fore_'+q),90)
        s.pieza('muslo'+q,tuboq((l_+A_([0,-.02,0]))*m,r_*m,.100,.086),pa,s.rig('leg_'+q),90);s.pieza('cana'+q,tuboq(r_*m,(t_+A_([0,.03,0]))*m,.078,.092),az,s.rig('shin_'+q),90)
        x=t_[0]*k;V=A_([(x-.078,.008,-.105),(x+.078,.008,-.105),(x+.092,.008,.095),(x,.008,.260),(x-.092,.008,.095),(x-.066,.155,-.080),(x+.066,.155,-.080),(x,.150,.115)]);F=[[0,1,2,3,4],[0,5,6,1],[1,6,7,2],[2,7,3],[3,7,4],[4,7,5,0],[5,7,6]];c=V.mean(0);F=[f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])@(V[f].mean(0)-c)>0 else f[::-1] for f in F];s.pieza('zapato'+q,aristas((V,F,[V[f][:,::2] for f in F])),ro,s.rig('foot_'+q),70)
    s.capa_h(az,1.03,.30,.24,1.15,am,pl=5,amp=.022,off=.040)
    c,k=s.mano_('R');d=A_([-.10,.55,.75]);d/=np.linalg.norm(d);u=np.cross(d,[1.,0,0]);A=s.rig('arm_R');x=np.cross(d,u);Y=lambda P:[A_(c)+d*y+u*a+x*b for a,b,y in P]
    V=A_(Y([(.050,0,.09),(0,.020,.09),(-.050,0,.09),(0,-.020,.09),(.044,0,.42),(0,.018,.42),(-.044,0,.42),(0,-.018,.42),(0,0,.56)]));F=[[i,(i+1)%4,4+(i+1)%4,4+i] for i in range(4)]+[[4+i,4+(i+1)%4,8] for i in range(4)]+[[0,1,2,3]];m=V.mean(0);F=[f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])@(V[f].mean(0)-m)>0 else f[::-1] for f in F];s.pieza('hoja',aristas((V,F,[V[f][:,:2] for f in F])),pa,A,60)
    s.pieza('guarda',aristas(tubo([c+d*.08-u*.115,c+d*.075,c+d*.08+u*.115],[.026,.020,.026],4,arr=tuple(d))),ro,A,60);s.pieza('mango',aristas(tubo([c-d*.10,c+d*.08],[.022,.020],5)),am,A,40);s.fin()
def f_burbu():
    s=nuevo('burbu','punos','#ff8c3c');T=s.T;s.cuerpo_h(1.10,1.06,1.10,1.08,1.08,1.22);s.cy=1.42;W=s.rig('head');bl=T('laca','#f4f4f0','#d4d8dc','#ff8c2c',rug=.32);na=T('goma','#ff8420','#e05c0c',rug=.34);gr=T('hierro','#9cacc4','#74849c',rug=.30);ne=T('goma','#34405c','#242c44',rug=.5);s.cuerpo2(ne)
    # pecera con agua hasta la mitad
    c=A_([0,1.420,0]);R=.310;P=[(R*np.cos(a),1.420+R*.97*np.sin(a)) for a in np.linspace(-1.32,-.08,16)];s.pieza('agua',torneado([(.001,P[0][1])]+P,44),T('laca','#34a8e8','#2c9cdc','#8ce4ff',rug=.05,rel=0,hueco=0),W,900,1.2)
    y=P[-1][1];V=[];n=48
    for k,r in enumerate((.001,.10,.19,.26,.309)):V+=[(r*np.sin(a),y+.006*np.sin(3*a+k)*(k<4),r*np.cos(a)) for a in CI(n)]
    s.pieza('superficie',anillos([V[i*n:(i+1)*n] for i in range(5)][::-1]) if 0 else torneado([(.309,y),(.26,y+.004),(.19,y-.003),(.10,y+.004),(.001,y)],n),T('laca','#7cdcf8','#4cbcec',rug=.05,rel=0,hueco=0),W,300)
    s.pieza('collar',une(*[tubo([(r*np.sin(a),h,r*np.cos(a)) for a in CI(40)],q,9,True) for r,h,q in((.150,1.118,.034),(.128,1.082,.028))]),gr,W,520);s.pieza('asiento',torneado([(.10,1.06),(.155,1.10),(.190,1.140),(.150,1.160),(.001,1.160)],36),na,W,240)
    s.pieza('borde',tubo([(.168*np.sin(a),1.690,.168*np.cos(a)) for a in CI(44)],.024,10,True),bl,W,420)
    f=lambda az:[(R*np.cos(a)*np.sin(az),1.420+R*.97*np.sin(a),R*np.cos(a)*np.cos(az)) for a in np.linspace(-.10,1.00,14)];s.pieza('varillas',une(*[tubo(f(az),.0095,7) for az in(1.05,-1.05,2.25,-2.25,pi)]),gr,W,460);s.pieza('ecuador',tubo([(R*np.sin(a),y+.002,R*np.cos(a)) for a in CI(52)],.0125,8,True),gr,W,420)
    # burbujas en el agua
    for az,el,r in((.55,-.45,.024),(.72,-.30,.015),(.40,-.72,.014),(-.70,-.62,.019),(-.85,-.40,.012),(1.6,-.5,.022),(-1.9,-.5,.022),(2.8,-.4,.020)):
        d=A_([np.sin(az)*np.cos(el),np.sin(el)*.97,np.cos(az)*np.cos(el)]);s.luz(pon(tubo([(r*np.sin(a),0,r*np.cos(a)) for a in CI(16)],r*.20,6,True),c+d*(R+.001),tuple(d)),'head','#c8f8ff',.7)
    # el pez asoma del agua
    pz=T('goma','#ff8428','#f05c10','#fff0d0',rug=.25,rel=.12);L=[E_((0,1.480,.030),(.150,.128,.150),.05),E_((0,1.455,-.110),(.075,.085,.110),.05)];o,V=cabeza(s,L,pz,900,.0075,1.5,'pez');bordea(o,np.maximum(sua(1-np.hypot(V[:,0]/.105,(V[:,1]-1.420)/.052),0,.35)*(V[:,2]>0),0))
    cuentas(s,.072,1.505,.032,1.25,'#1c2438');risa(s,.034,.030,1.448);al=T('goma','#ffb03c','#ff8420','#fff0b0',rug=.3,rel=.15);am=T('hierro','#f8c838','#d89820',rug=.25)
    s.pieza('cresta',une(*[tubo([(0,1.590-.02*abs(j),.045-.045*j),(0,1.640-.012*j*j,.010-.055*j),(0,1.672-.018*j*j,-.020-.060*j)],[.018,.015,.004],7) for j in(-1,0,1,2)]),al,W,220)
    for k in(1,-1):s.pieza('aletap%d'%k,une(*[tubo([(k*.135,1.445,.040),(k*(.190+.012*j),1.460+.030*j,.030),(k*(.225+.006*j),1.470+.052*j,.015)],[.020,.018,.005],7) for j in(-1,0,1)]),al,W,170)
    s.pieza('colap',une(*[tubo([(0,1.455,-.19),(.0,1.480+.045*j,-.235),(0,1.500+.075*j,-.262)],[.020,.022,.006],7) for j in(-1,0,1)]),al,W,150)
    # traje espacial
    s.camisa(bl,.60,1.09,1.70,.034,.016,2200,None,'traje',.004);s.calzon(bl,.18,.70,.030,ar=.004,hol=.008);s.cinto_h(na,gr,r=.030,off=.046);z=s.radio(.90,0)+.052
    s.pieza('mando',caja_((0,.880,z),.090,.026,.062,.4),gr,s.rig('body'),180)
    for x,h,cc in((-.048,.900,'#ff5c5c'),(0,.900,'#ffd43c'),(.048,.900,'#5cf07c')):s.luz(bola((x,h,z+.026),[.015,.015,.010],10,7),'body',cc,.85)
    s.luz(caja_((0,.857,z+.024),.055,.006,.010,.5,16),'body','#5ce0ff',.8);a_,f_,h_=(es.P[k+'_L'] for k in('arm','fore','hand'));l_,r_,t_=(es.P[k+'_L'] for k in('leg','shin','foot'))
    for q,k in(('L',1),('R',-1)):
        s.aro2_('hombro'+q,na,a_*.72+f_*.28,f_-a_,.088,.017,brazo(s,q),k);s.aro2_('codo'+q,gr,f_,s.dm,.072,.016,'fore_'+q,k);s.aro2_('rodilla'+q,na,r_*.94+t_*.06,t_-r_,.088,.018,'shin_'+q,k)
        s.pieza('tanque%d'%k,une(C_ and tubo([(k*.072,.70,-.215),(k*.072,.715,-.215),(k*.072,.96,-.215),(k*.072,1.00,-.215),(k*.072,1.012,-.215)],[.030,.062,.062,.040,.004],16,arr=(0,0,1)),tubo([(k*.072,1.00,-.215),(k*.075,1.06,-.205),(k*.070,1.10,-.150)],[.012]*3,7,arr=(1,0,0))),am if k>0 else am,s.rig('body'),300)
    s.guante_(na,1.40,.016,puño=gr);s.botas(na,T('goma','#34405c','#242c44',rug=.6),.24,gr,1.30,1.16,.080,plat=.024);s.fin()
def f_pedrusco():
    s=nuevo('pedrusco','martillo','#8c94a0');T=s.T;s.cuerpo_h(1.36,1.42,1.42,1.30,1.28,1.42);s.cy=1.40;W=s.rig('head');pd=T('hueso','#a4a8b4','#747a8c','#8cd850',rel=1.0,rug=.8);p2=T('hueso','#8c94a8','#646c80','#c4c8d4',rel=1.0,rug=.8);mu=T('pelaje','#6cbc3c','#4c9428','#b4f060',rel=.9,rug=.9);s.cuerpo2(p2);ci='#2cf0c0'
    # cabeza: un peñasco de esquinas redondas con la cara hundida
    g=caja_((0,1.395,-.005),.310,.255,.232,.66,44);V=A_(g[0]);V=V*[1,1,1];V[:,0]*=1+.10*(1.40-V[:,1]);V+=.010*np.stack([np.sin(V[:,1]*17+V[:,2]*9),np.sin(V[:,0]*13+V[:,2]*15),np.sin(V[:,0]*16+V[:,1]*12)],1);g=(V,g[1],g[2]);frente(s,g);s.pieza('cabeza',g,pd,W,900,1.6);s.pieza('cejas',une(*[(lambda g,k:(np.stack([A_(g[0])[:,0],A_(g[0])[:,1]-k*.06*(A_(g[0])[:,0]-k*.13),A_(g[0])[:,2]],1),g[1],g[2]))(roca((k*.130,1.505,.215),(.095,.030,.060),6,12,8,.05),k) for k in(1,-1)]),p2,W,300);s.pieza('nariz',roca((0,1.375,.255),(.030,.026,.030),3,10,7,.05),p2,W,90)
    for k in(1,-1):s.disco_('',(k*.125,1.400),(.050,.060),luz=ci,e=.005);s.disco_('',(k*.125-.014,1.424),(.016,.017),luz='#ffffff',e=.012,n=12,m=1);s.pieza('oreja%d'%k,roca((k*.318,1.390,-.01),(.050,.085,.070),7+k,10,7,.08),p2,W,120)
    s.trazo('boca',[(-.070,1.300),(-.035,1.280),(.035,1.280),(.070,1.300)],.0095,T('laca','#3c4458',rug=.6),.004)
    s.pieza('cuello',roca((0,1.120,.0),(.125,.085,.115),12,13,8,.06),p2,s.rig('body'),160)
    # musgo, seta y flor
    b=s.Bv;M=[]
    for az in np.linspace(-pi,pi,22,endpoint=False):
        p,n=sale(b,az,.72+.10*np.sin(az*3),(0,1.395,0));M.append(bola(p-n*.006,[.074,.036,.074],10,7))
    g=(np.vstack([A_([[0,0,0]])]),[],[]);s.pieza('musgo',une(torneado([(.001,1.590),(.262,1.590),(.268,1.612),(.215,1.650),(.110,1.668),(.001,1.672)],28),*M),mu,W,1100)
    for x,z,h,r in((.120,.070,.105,.062),(.185,.0,.065,.040)):s.pieza('tallo%d'%int(h*1e3),tubo([(x,1.62,z),(x+.012,1.65+h,z)],[.022,.016],9),T('goma','#fbf0dc','#e8d4b4',rug=.6),W,70);s.pieza('gorro%d'%int(h*1e3),pon(torneado([(.001,-.006),(r,-.012),(r*1.03,.004),(r*.72,.036),(r*.3,.050),(.001,.053)],20),(x+.014,1.655+h,z),(.12,1,.05)),T('goma','#f0504c','#c8302c','#ffffff',rug=.35),W,170)
    f0=A_([-.135,1.730,.060]);s.pieza('tallof',tubo([(-.13,1.63,.05),f0],[.008,.007],6),mu,W,40);s.pieza('petalos',une(*[bola(f0+A_([np.sin(a)*.036,np.cos(a)*.036,.004]),[.026,.026,.010],10,6) for a in CI(6)]),T('goma','#fff4fc','#f4c4e4',rug=.5),W,220);s.luz(bola(f0+A_([0,0,.010]),[.018,.018,.012],10,7),'head','#ffd43c',.8)
    # peñascos del cuerpo
    B=s.rig('body');s.pieza('pecho',roca((0,.915,.035),(.235,.165,.170),21,18,12,.06),pd,B,620,1.5);s.pieza('espalda',roca((0,.930,-.085),(.215,.165,.125),22,14,9,.08),p2,B,300);s.pieza('cadera',roca((0,.625,0),(.190,.110,.155),23,16,9,.06),pd,s.rig('hips'),320)
    a_,f_,h_=(es.P[k+'_L'] for k in('arm','fore','hand'));l_,r_,t_=(es.P[k+'_L'] for k in('leg','shin','foot'))
    for q,k in(('L',1),('R',-1)):
        m=A_([k,1,1]);s.pieza('hombro'+q,roca((a_+A_([.020,.030,0]))*m,(.115,.095,.110),30+k,13,8,.10),pd,brazo(s,q),260);e=(h_-f_)/np.linalg.norm(h_-f_);g=pon(roca((0,0,0),(.092,.115,.092),33+k,13,9,.09),((f_+h_)/2-e*.004)*m,tuple(e*m));s.pieza('ante'+q,g,pd,s.rig('fore_'+q),260)
        s.pieza('muslo'+q,roca((l_*.45+r_*.55)*m,(.098,.095,.098),36+k,12,8,.08),p2,s.rig('leg_'+q),200);s.pieza('pie'+q,roca((t_[0]*k,.092,.035),(.108,.088,.150),39,14,9,.06),pd,s.rig('foot_'+q),260);s.pieza('cana'+q,roca((r_*.5+t_*.5)*m,(.088,.105,.088),41+k,12,8,.08),pd,s.rig('shin_'+q),200)
        s.pieza('musgoh'+q,une(*[bola((a_+A_([.02+.055*np.cos(a),.108-.012*(a%2),.055*np.sin(a)]))*m,[.050,.028,.050],10,6) for a in CI(6)],bola((a_+A_([.02,.118,0]))*m,[.060,.030,.060],10,6)),mu,brazo(s,q),360)
    b=arbol(roca((0,.915,.035),(.235,.165,.170),21,18,12,.06));zz=lambda x,y:b.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))[0][2]+.004
    P=[(.060*(1-t/14)*np.cos(t*.62),.920+.060*(1-t/14)*np.sin(t*.62)) for t in np.linspace(0,13,34)];s.luz(tubo([(x,y,zz(x,y)) for x,y in P],.0085,7,arr=(0,0,1)),'body',ci,.9)
    for k in(1,-1):s.luz(tubo([(k*.110,.985,zz(k*.110,.985)),(k*.125,.930,zz(k*.125,.930)),(k*.105,.875,zz(k*.105,.875))],.0075,7,arr=(0,0,1)),'body',ci,.9)
    # maza: un tronco con piedra atada
    p,d=s.palo('R',T('cuero','#7c5434','#5c3c24',rug=.8),(.18,.36),.026,(.10,.55,.75));x=np.cross(d,[0,1.,0]);x/=np.linalg.norm(x);A=s.rig('arm_R');s.pieza('cabezam',pon(roca((0,0,0),(.100,.165,.100),50,14,9,.09),p,tuple(x),tuple(d)),pd,A,420);s.pieza('liana',une(*[pon(tubo([(.106*np.sin(a),e,.106*np.cos(a)) for a in CI(24)],.014,7,True),p,tuple(x),tuple(d)) for e in(-.05,.05)]),mu,A,300);s.luz(pon(tubo([(.022*np.sin(a)*(1+a/6),0,.022*np.cos(a)*(1+a/6)) for a in np.linspace(0,8,20)],.007,6),p+d*.098,tuple(d)),'hand_R',ci,.9);s.fin()
def f_trueno():
    s=nuevo('trueno','punos','#f4f8ff');T=s.T;s.cuerpo_h(1.,.98,.98,.94,1.,1.18);s.cy=1.42;W=s.rig('head');nu=T('goma','#f8fbff','#b8c8ec','#ffb0c0',rug=.75,rel=.05);s.cuerpo2(T('goma','#dce6fa','#b0c0e4',rug=.7,rel=.05));ci='#ffd42c'
    B=[((0,1.42,.02),.225),((.205,1.385,.0),.150),((-.205,1.385,.0),.150),((.150,1.555,-.01),.150),((-.120,1.575,.0),.160),((.020,1.640,-.03),.140),((.0,1.42,-.17),.185),((.170,1.45,-.14),.145),((-.170,1.45,-.14),.145),((.325,1.400,-.03),.085),((-.330,1.420,-.03),.090),((.085,1.285,.035),.125),((-.080,1.280,.030),.120),((0,1.29,-.10),.140)]
    o,V=cabeza(s,[E_(p,(r,r*.95,r),.030) for p,r in B]+[C_((0,1.05,0),(0,1.2,0),.066,.066,.02)],nu,2400,.0085);mofletes(o,V,.150,1.352,.040,.026)
    cuentas(s,.090,1.420,.031,1.4,'#28305c');sonrisa(s,.040,1.350,.014,.0065,'#28305c')
    for k in(1,-1):s.trazo('ceja%d'%k,[(k*.050,1.492),(k*.090,1.504),(k*.135,1.516)],.0105,T('goma','#7c90c8',rug=.6),.004)
    s.luz(planta(placa(A_(RAYO)*.26,.014),(.115,1.780,-.03),(0,0,1),(.22,1,0)),'head',ci,.9)
    # jersey, bermudas, botas de agua
    ma=TELA(s,'#2c3c8c','#1c2868','#ffd42c');s.camisa(ma,.61,1.085,1.55,.024,.014,2000,None,'jersey',.002);s.aro_('bajo',TELA(s,'#ffd42c','#e0a814'),.632,.022,.034,ondas=.03,h='body',tris=300,plano=1.2);s.aro_('cuello',ma,1.088,.030,.026,ondas=.05,h='body',tris=320);z=s.radio(.87,0)+.042;s.luz(planta(placa(A_(RAYO)*.20,.010),(0,.870,z),(0,.03,1),(-.12,1,0)),'body',ci,.85)
    s.calzon(TELA(s,'#5c84d8','#4064b4'),.34,.69,.018,ar=.002,hol=.006);ro=T('goma','#f0443c','#c82c2c',rug=.22);s.botas(ro,T('goma','#fff4e8','#e0d0c0',rug=.5),.29,T('goma','#fff4e8','#e0d0c0',rug=.4),1.20,1.10,.072,plat=.012)
    # puños de nube con chispas
    p=s.puño;d=s.dm
    for q,k in(('L',1),('R',-1)):
        m=A_([k,1,1]);c=es.P['fore_L']*.30+es.P['hand_L']*.70;u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);s.pieza('nubep'+q,une(*[bola((c+(u*np.cos(a)+v*np.sin(a))*.050)*m,[.044]*3,12,8) for a in CI(7)]),nu,s.rig('fore_'+q),420)
        for j,(a,t) in enumerate(((.4,.4),(2.5,.7),(4.6,.2))):n=(u*np.cos(a)+v*np.sin(a));s.luz(planta(placa(A_(RAYO)*.125,.007),(es.P['hand_L']+d*(.02+.05*t)+n*.098)*m,tuple(np.cross(d,n)*m),tuple((n+d*.3)*m)),'hand_'+q,ci,.95)
    s.fin()
def f_pincho():
    u_=A_([0,1.,0])-DM*DM[1];u_/=np.linalg.norm(u_);es.EJE['L']=(DM,u_);tiro_(PU+u_*.050+DM*.27,'L',DM,u_);s=nuevo('pincho','arco','#5cb85c');T=s.T;s.cuerpo_h(1.04,.96,.98,.92,1.,1.04);s.cy=1.42;W=s.rig('head');ve=T('goma','#4cb05c','#3c9c50','#7cd070',rug=.5,rel=.08);s.cuerpo2(ve);es_=T('hueso','#fff4d0','#e8d4a0',rug=.5)
    def costillas(P,n,k,c=(0,0,0),e=(1,1),N=96):
        Q=corta(A_([(r,y,0) for r,y in P]),26);g=torneado([(max(q[0],.001),q[1]) for q in Q],N);V=A_(g[0]);a=np.arctan2(V[:,0],V[:,2]);h=1+k*(np.abs(np.cos(a*n/2))**.7-.6);V[:,0]*=h*e[0];V[:,2]*=h*e[1];return (V+A_(c),g[1],g[2]),h
    g,h=costillas([(.09,1.08),(.175,1.130),(.245,1.230),(.262,1.380),(.262,1.580),(.232,1.730),(.130,1.825),(.001,1.845)],12,.17);frente(s,g);o=s.pieza('cabeza',g,ve,W,2600,1.4);bordea(o,sua(h-1,.018,.034))
    b=s.Bv;E=[]
    for j in range(12):
        a=(j+.0)*2*pi/12
        for y in(1.23,1.33,1.43,1.53,1.63,1.73):
            if abs(((a+pi)%(2*pi))-pi)<.75 and y<1.58:continue
            r=b.ray_cast(Vector((np.sin(a)*2,y,np.cos(a)*2)),Vector((-np.sin(a),0,-np.cos(a))))
            if r[0] is None:continue
            p=A_(r[0]);n=A_([np.sin(a),.25,np.cos(a)]);E+=[tubo([p-n*.004,p+n*.034+A_([np.cos(a)*u,v,-np.sin(a)*u])],[.0065,.0008],5) for u,v in((-.024,.008),(.024,.008),(0,-.022))]+[bola(p,[.013,.013,.013],8,5)]
    s.pieza('puas',une(*E),es_,W,2600)
    for k,y0,l in((1,1.42,.15),(-1,1.50,.11)):
        P,R=perfil([(k*.235,y0,-.02),(k*.330,y0+.005,-.02),(k*.375,y0+.06,-.02),(k*.375,y0+.06+l,-.02),(k*.372,y0+.085+l,-.02)],[.058,.062,.064,.054,.008],18);s.pieza('brazo%d'%k,tubo(P,R,16,arr=(0,0,1)),ve,W,420)
    cuentas(s,.092,1.420,.031,1.4);sonrisa(s,.042,1.328,.016,.0065,'#1c4c30',.005);[s.pieza('mof%d'%k,bola((k*.150,1.338,s.zf(k*.150,1.338)-.002),[.026,.017,.010],14,8),T('laca','#ff9c84',rug=.6,rel=0),W,70) for k in(1,-1)]
    # flor
    c=A_([.085,1.825,.050]);n=A_([.35,1,.35]);n/=np.linalg.norm(n);G=[]
    for r,l,m,f in((.0,.105,8,0),(.0,.070,6,.4)):
        for a in CI(m)+f:u=pon(([[np.sin(a),0,np.cos(a)]],[],[]),(0,0,0),tuple(n))[0][0];q=.35 if m==8 else .9;G.append(tubo([c,c+u*l*.5+n*l*q*.35,c+u*l*.9+n*l*q*.75,c+u*l+n*l*q],[.012,.030,.024,.004],9,arr=tuple(n),plano=.30))
    s.pieza('flor',une(*G),T('goma','#ff5ca4','#e0347c','#ffc0dc',rug=.4),W,900);s.luz(bola(c+n*.030,[.026]*3,12,8),'head','#ffd43c',.75)
    # poncho, cinturón, botas
    cu=CUERO(s,'#94582c','#6c3c1c');or_=DOR(s);po=TELA(s,'#e8643c','#c04424','#ffe08c');az=TELA(s,'#2c9ca8','#1c747c','#ffe08c');s.calzon(TELA(s,'#4c6ca4','#385080'),.16,.69,.014,ar=.003,hol=.006);s.camisa(TELA(s,'#fbecc8','#e0cc9c'),.62,1.07,1.60,.010)
    def pon_cho(nom,y0,y1,r0,r1,mat,off,W_=None):
        L=[]
        for t in np.linspace(0,1,14):
            y=y0+(y1-y0)*t;K=[]
            for a in np.linspace(0,2*pi,72):
                ca=abs(np.cos(a));sn=abs(np.sin(a));r=(r0+(r1-r0)*t**.72)*(1+.34*sn*t)+.006*np.sin(a*9)*t+off;K.append((r*np.sin(a),y-.045*ca**4*t+.030*sn**2*t,r*np.cos(a)*(.88)))
            L.append(K)
        g=anillos([k[:-1] for k in L]);V=A_(g[0]);i=71*7;c=np.cross(V[i+71]-V[i],V[i+1]-V[i]);g=g if c@(V[i]*[1,0,1])>0 else gira(g);i_=s.N.index
        def Wp(X):w=np.zeros((len(X),s.M));t=np.clip((np.abs(X[:,0])-.13)/.16,0,1)*.62;w[:,i_('body')]=1-t;w[:,i_('arm_L')]=t*(X[:,0]>0);w[:,i_('arm_R')]=t*(X[:,0]<=0);return w
        o=s.pieza(nom,g,mat,Wp,900);s.remata(o,mat,.012,900,rv=.010);return Wp
    pon_cho('poncho',1.095,.750,.084,.268,po,.0);pon_cho('esclavina',1.105,.930,.082,.204,az,.018);s.cinto_h(cu,or_,y=.665,r=.028,heb=1.25);s.bolsa(cu,or_,-1.25);s.botas(cu,T('cuero','#4c2c14','#2c180c',rug=.7),.27,or_,1.04,1.18)
    # pistola de púas de juguete en la mano izquierda
    m=s.puño;d=s.dm;u=A_([0,1.,0]);u-=d*(u@d);u/=np.linalg.norm(u);A=s.rig('hand_L');c=m+u*.050;ro=T('laca','#f0443c','#c02c2c',rug=.25);s.pieza('canon',pon(torneado([(.001,-.07),(.040,-.07),(.046,-.05),(.046,.05),(.034,.07),(.034,.20),(.050,.215),(.052,.250),(.034,.255),(.030,.215),(.001,.215)],24),c,tuple(d)),ro,A,420);s.pieza('anillosc',une(*[pon(tubo([(r*np.sin(a),h,r*np.cos(a)) for a in CI(24)],.009,7,True),c,tuple(d)) for r,h in((.048,.0),(.036,.11),(.036,.15))]),or_,A,300);s.pieza('deposito',bola(c+u*.066-d*.01,[.040,.040,.040],16,10),T('laca','#7cf07c','#3cb84c',rug=.08,rel=0),A,160);s.pieza('culata',tubo([c-d*.02-u*.03,m-u*.020,m-u*.075-d*.02],[.024,.022,.026],9),cu,A,110);s.luz(bola(c+d*.222,[.026,.026,.026],12,8),'hand_L','#ffd43c',.8);q=es.P['tiro'];s.luz(tubo([q-d*.03,q+d*.03,q+d*.16],[.014,.024,.001],8,arr=tuple(u)),'tiro','#d8ffb0',.8);s.luz(une(*[tubo([q+d*.02+v*.016,q-d*.03+v*.05],[.009,.001],5) for v in(u,-u,np.cross(u,d),-np.cross(u,d))]),'tiro','#7cf07c',.8);s.fin()
def f_tila():
    tiro_(PU*[-1,1,1]+A_([0.04, 0.98, 0.18])*0.5,'R');s=nuevo('tila','baston','#f8f4ec');T=s.T;s.cuerpo_h(.94,.90,.88,.90,1.02,.94);s.cy=1.40;W=s.rig('head');po=T('laca','#fffaf2','#e4dcd4','#ff9cac',rug=.14,rel=0);s.cuerpo2(T('laca','#fff4ea','#e4d8cc',rug=.35,rel=0));or_=DOR(s);az=T('laca','#3c6cd0','#2448a0','#9cc4ff',rug=.16,rel=0)
    P=[(.001,1.130),(.105,1.130),(.112,1.150),(.150,1.165),(.262,1.250),(.312,1.370),(.292,1.490),(.205,1.585),(.170,1.605),(.001,1.606)];Q=corta(A_([(a,b,0) for a,b in P[2:9]]),30);g=torneado([P[0],P[1]]+[(q[0],q[1]) for q in Q]+[P[-1]],56);frente(s,g);V=A_(g[0]);o=s.pieza('tetera',g,po,W,1700,1.5);mofletes(o,V,.172,1.318,.042,.026,1.3)
    s.pieza('cuello',tubo([(0,1.05,0),(0,1.15,0)],[.056,.070],14),po,W,60);cuentas(s,.104,1.392,.031,1.4,'#24305c');sonrisa(s,.036,1.312,.013,.0062,'#c84c64')
    s.pieza('tapa',torneado([(.001,1.600),(.212,1.600),(.220,1.614),(.190,1.644),(.110,1.682),(.040,1.700),(.001,1.702)],44),az,W,520);s.anillo('arot',.214,1.608,.012,or_,tris=280);s.pieza('pomo',une(torneado([(.022,1.695),(.018,1.715),(.030,1.728),(.044,1.750),(.040,1.776),(.022,1.792),(.001,1.796)],22)),or_,W,220);s.anillo('arob',.114,1.140,.013,or_,tris=220)
    P,R=perfil([(-.25,1.330,.0),(-.350,1.360,.0),(-.395,1.450,.0),(-.420,1.545,.0),(-.470,1.600,.0)],[.082,.062,.046,.038,.044],24);s.pieza('pitorro',tubo(P,R,18,arr=(0,0,1)),po,W,560);dd=A_([-.75,.62,0]);dd/=np.linalg.norm(dd);s.pieza('arop',pon(tubo([(.044*np.sin(a),0,.044*np.cos(a)) for a in CI(22)],.011,7,True),(-.470,1.600,0),tuple(dd)),or_,W,150)
    P,R=perfil([(.255,1.500,0),(.360,1.545,0),(.445,1.480,0),(.440,1.360,0),(.365,1.285,0),(.270,1.270,0)],[.026,.028,.030,.028,.026,.022],28);s.pieza('asa',tubo(P,R,12,arr=(0,0,1)),az,W,460)
    # vapor
    P,R=perfil([(-.500,1.640,0),(-.545,1.700,.01),(-.500,1.765,.0),(-.560,1.835,-.01),(-.530,1.900,0)],[.018,.036,.032,.024,.003],24);s.luz(tubo(P,R,12,arr=(0,0,1)),'head','#c8f0ff',.6);s.luz(une(bola((-.610,1.740,.02),[.020]*3,10,7),bola((-.460,1.850,.0),[.014]*3,10,7)),'head','#c8f0ff',.6)
    # flores pintadas en los lados y la espalda
    b=s.Bv;fl=T('laca','#ff7c94','#e0546c',rug=.2,rel=0);G=[];H=[]
    for az_,el,k in((1.05,-.42,1.),(-1.02,-.44,1.),(pi,.0,1.5),(2.45,-.15,1.),(-2.45,-.15,1.),(.0,-.72,.8),(.55,.62,.75),(-.55,.62,.75)):
        p,n=sale(b,az_,el,(0,1.38,0));G.append(pon(une(*[bola((.026*k*np.sin(a),.0,.026*k*np.cos(a)),[.018*k,.004,.018*k],10,5) for a in CI(5)]),p,tuple(n)));H.append(pon(bola((0,.003,0),[.013*k,.005,.013*k],10,5),p,tuple(n)))
    s.pieza('flores',une(*G),fl,W,1100);s.pieza('centros',une(*H),or_,W,260)
    # vestido con mandil de encaje
    az_t=TELA(s,'#3c6cd0','#2850a8','#fff4e4');bl=TELA(s,'#fffaf0','#e8dccc','#ffc0cc');s.camisa(az_t,.60,1.075,1.25,.016);s.falda=0;s.faldon('falda1',bl,.690,.330,.150,14,.012,.020,640);s.faldon('falda2',az_t,.695,.400,.150,10,.012,.030,640);s.faldon('mandil',bl,.700,.450,.150,6,.006,.062,460,a0=-.85,a1=.85)
    s.aro_('cuello',bl,1.075,.040,.030,ondas=.22,h='body',tris=380,plano=1.0);s.cinto_h(TELA(s,'#ff7c94','#e0546c'),or_,r=.028)
    s.pieza('lazo',une(*[tubo([(0,.700,-.17),(k*.07,.745,-.21),(k*.14,.735,-.22),(k*.13,.675,-.22),(k*.05,.680,-.20),(0,.700,-.17)],[.014,.030,.034,.032,.022,.014],9,arr=(0,0,1),plano=.35) for k in(1,-1)],bola((0,.700,-.185),[.032,.032,.028],12,8)),TELA(s,'#ff7c94','#e0546c'),s.rig('body'),420)
    G=[]
    for q,k in(('L',1),('R',-1)):a_,f_=es.P['arm_L'],es.P['fore_L'];s.pieza('farol'+q,bola((a_*.72+f_*.28)*[k,1,1],[.088,.080,.084],18,12),az_t,brazo(s,q),260);s.aro2_('punog'+q,bl,a_*.36+f_*.64,f_-a_,.064,.018,brazo(s,q),k)
    s.calzon(bl,.33,.66,.010,ar=.002);s.botas(az,T('cuero','#24305c','#182040',rug=.5),.18,or_,1.02,.98,.060)
    # cuchara mágica
    p,d=s.palo('R',or_,(.48,.36),.016,(.04,.98,.18),'mangoc');x=A_([1.,0,0]);x-=d*(x@d);x/=np.linalg.norm(x);z=np.cross(x,d);A=s.rig('arm_R');c=p+d*.10;g=bola((0,0,0),[1,1,1],22,14);V=A_(g[0]);V=np.where(V[:,2:3]>0,V*[1,1,-.55],V);r=c+V[:,:1]*x*.078+V[:,1:2]*d*.112+V[:,2:3]*z*.036;s.pieza('cuchara',(r,g[1],g[2]),or_,A,360);s.pieza('bordec',tubo([c+x*.078*np.sin(a)+d*.112*np.cos(a) for a in CI(30)],.009,7,True),or_,A,260);s.luz(bola(c+z*.012,[.034,.034,.034],14,10),'hand_R','#ff8cb4',.85);orbe_(s,'#ffd0e4','#7cc4ff');s.fin()
def f_calabo():
    s=nuevo('calabo','martillo','#ff8c1c');T=s.T;s.cuerpo_h(1.,1.02,.94,.96,.96,1.04);s.cy=1.40;W=s.rig('head');na=T('goma','#ff8c1c','#dc5c08','#ffc04c',rug=.38,rel=.12);pj=T('pelaje','#f0cc5c','#cc9c2c',rel=.6,rug=.85);s.cuerpo2(T('lana','#d8b458','#b48c34',rel=.8));ci='#ffd020'
    Q=corta(A_([(r,y,0) for r,y in((.001,1.180),(.090,1.160),(.200,1.170),(.300,1.260),(.330,1.395),(.300,1.530),(.200,1.612),(.085,1.605),(.001,1.575))]),26);g=torneado([(max(q[0],.001),q[1]) for q in Q],110);V=A_(g[0]);a=np.arctan2(V[:,0],V[:,2]);h=1+.12*(np.abs(np.cos(a*5))**.55-.72);V[:,0]*=h;V[:,2]*=h*.93;g=(V,g[1],g[2]);frente(s,g);o=s.pieza('calabaza',g,na,W,2800,1.5);bordea(o,sua(h-1,.022,.036)*.7)
    def talla(P,e=.004,col=ci,n=7):
        P=A_(P);K=[]
        for i in range(len(P)):K+=[P[i]*(1-t)+P[(i+1)%len(P)]*t for t in np.linspace(0,1,6,endpoint=False)]
        K=A_(K);c=K.mean(0);m=len(K);V=[(*(c+(k-c)*q),) for q in np.linspace(.001,1,n) for k in K];V=A_([(x,y,s.zf(x,y)+e) for x,y in V]);F=[f for r in range(n-1) for j in range(m) for f in([r*m+j,(r+1)*m+j,(r+1)*m+(j+1)%m],[r*m+j,(r+1)*m+(j+1)%m,r*m+(j+1)%m])];A=np.cross(V[F[1][1]]-V[F[1][0]],V[F[1][2]]-V[F[1][0]]);v=V[A_(F[m*2])];z=np.cross(v[1]-v[0],v[2]-v[0])[2];F=F if z>0 else [f[::-1] for f in F];g=(V,F,[V[f][:,:2] for f in F])
        if col:s.luz(g,'head',col,.95)
        else:s.pieza('tallan%d'%len(s.pr),g,osn,W,260)
    osn=T('laca','#7c2c0c','#5c1c08',rug=.6,rel=0);gr_=lambda P,k:[(A_(p)-np.mean(P,0))*k+np.mean(P,0) for p in P]
    for k in(1,-1):P=[(k*.108+.036*np.cos(t),1.430+.052*np.sin(t)) for t in CI(16)];talla(gr_(P,1.26),.003,None);talla(P,.007);s.trazo('ceja%d'%k,[(k*.062,1.512),(k*.108,1.530),(k*.158,1.512)],.009,osn,.004)
    P=[(0,1.378),(.018,1.350),(-.018,1.350)];talla(gr_(P,1.5),.003,None);talla(P,.007)
    def luna(m,e,col):
        x=np.linspace(-1,1,17);w,a=.118*m,.040;V=[];F=[]
        for t in np.linspace(0,1,5):V+=[(w*u,1.318-.030*(1-u*u)-(m-1)*-.05*(1-u*u)-t*.050*m*(1-u*u)**.8-(0 if m==1 else .000),0) for u in x]
        V=A_([(p,q,s.zf(p,q)+e) for p,q,_ in V]);F=[f for r_ in range(4) for c in range(16) for f in([r_*17+c,(r_+1)*17+c,(r_+1)*17+c+1],[r_*17+c,(r_+1)*17+c+1,r_*17+c+1])];g=(V,F,[V[f][:,:2] for f in F])
        if col:s.luz(g,'head',col,.95)
        else:s.pieza('labios',g,osn,W,240)
    luna(1.17,.003,None);luna(1.,.007,ci);s.pieza('dientes',une(*[caja_((x,y,s.zf(x,y)+.004),.013,.007,.012,.4,12) for x,y in((-.045,1.286),(.045,1.286),(0,1.246))]),na,W,120)
    # rabillo y sombrero de paja
    s.pieza('sombrero',torneado([(.001,1.600),(.190,1.585),(.400,1.560),(.412,1.572),(.400,1.584),(.240,1.612),(.205,1.640),(.190,1.720),(.150,1.765),(.001,1.775)],52),pj,W,900,1.2);s.pieza('cinta',torneado([(.216,1.622),(.226,1.640),(.216,1.672),(.206,1.672),(.206,1.622)],44) if 0 else tubo([(.212*np.sin(a),1.648,.212*np.cos(a)) for a in CI(44)],.024,8,True,plano=1.3),TELA(s,'#7c3ca0','#5c2480'),W,360);ve=T('goma','#5c9c3c','#40742c','#a4e060',rug=.5)
    s.pieza('rabo',tubo([(0,1.76,0),(.010,1.81,0),(.045,1.860,.01),(.095,1.875,.015)],[.042,.030,.026,.030],10),ve,W,170);H=[]
    for a in CI(22):r=.402+.010*np.sin(a*5);H.append(tubo([(r*np.sin(a),1.572,r*np.cos(a)),((r+.045)*np.sin(a+.04),1.560+.02*np.sin(a*7),(r+.045)*np.cos(a+.04))],[.010,.002],5))
    s.pieza('hebras',une(*H),pj,W,300)
    # ropa remendada con paja en puños y cuello
    vi=TELA(s,'#7c3ca0','#5c2480','#ffc84c');cu=CUERO(s,'#8c5830','#643c1c');s.camisa(TELA(s,'#4c8c5c','#306840'),.60,1.075,1.72,.016);s.concha('chaleco',vi,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.64,1.060-V[:,1]),np.where(V[:,2]>0,np.abs(V[:,0])-.040-.20*np.clip(V[:,1]-.85,0,1),1)),.036,.012,760);s.calzon(TELA(s,'#8c6c4c','#6c5034'),.20,.69,.018,ar=.004,hol=.006)
    def paja(nom,c,d,r,l,h,n=16,k=1):
        d=A_(d,float);d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.]) if abs(d[2])<.9 else A_([1.,0,0]);u/=np.linalg.norm(u);v=np.cross(d,u);G=[]
        for j,a in enumerate(CI(n)):e=u*np.cos(a)+v*np.sin(a);q=l*(1+.25*np.sin(j*2.4));G.append(tubo([A_(c)+e*r*.8,A_(c)+e*(r+q*.30)+d*q*.6,A_(c)+e*(r+q*.42)+d*q],[.011,.012,.002],5))
        g=une(*G);s.pieza(nom,g if k>0 else ((A_(g[0])*[-1,1,1]),[f[::-1] for f in g[1]],[f[::-1] for f in g[2]]),pj,s.rig(h),n*12)
    f_,h_=es.P['fore_L'],es.P['hand_L'];r_,t_=es.P['shin_L'],es.P['foot_L']
    for q,k in(('L',1),('R',-1)):paja('pajap'+q,f_*.30+h_*.70,s.dm,.046,.070,'fore_'+q,14,k);paja('pajab'+q,(r_*.42+t_*.58),t_-r_,.062,.070,'shin_'+q,14,k)
    paja('pajac',(0,1.095,0),(0,-1,0),.090,.105,'body',22);s.aro_('panuelo',TELA(s,'#f0443c','#c42c2c'),1.098,.026,.028,ondas=.10,h='body',tris=320);s.cinto_h(T('lana','#d8b458','#a88038',rel=.8),DOR(s),r=.020,heb=.8);s.botas(cu,T('cuero','#3c2414','#24140c',rug=.7),.21,None,1.10,1.14)
    z=s.radio(.74,.55)+.052;s.pieza('parche',planta(placa([(-.036,-.036),(.036,-.034),(.034,.036),(-.034,.034)],.006),(.095,.745,s.radio(.745,.62)*.80+.046),(.55,0,.83)),TELA(s,'#ffc84c','#dc9c24'),s.rig('body'),60)
    # mazo de madera
    p,d=s.palo('R',cu,(.18,.40),.022,(.10,.55,.75));x=np.cross(d,[0,1.,0]);x/=np.linalg.norm(x);A=s.rig('arm_R');c=p-d*.01;s.pieza('mazo',pon(torneado([(.001,-.155),(.082,-.155),(.092,-.140),(.098,0),(.092,.140),(.082,.155),(.001,.155)],26),c,tuple(x),tuple(d)),T('cuero','#b07c48','#845428',rug=.7),A,360);s.pieza('zunchos',une(*[pon(tubo([(.097*np.sin(a),e,.097*np.cos(a)) for a in CI(28)],.014,8,True,plano=1.4),c,tuple(x),tuple(d)) for e in(-.105,.105)]),T('hierro','#8c94a8','#646c80',rug=.4),A,420);s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
