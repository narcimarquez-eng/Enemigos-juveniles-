# Gólems, plantas, insectos y criaturas aladas: piel de roca, corteza o quitina en relieve, alas de insecto y brazos de más.
from criaturas import *
from bestias import _uv,_rota,_iris
# ------------------------------------------------------------------ piezas
def relieva(s,nom,q,mat,fn,off=.010,tris=2600,sub=2,suave=3,W=None,esc=1.5):
    """Concha del cuerpo con relieve propio: fn(puntos)->(altura en metros, borde 0..1)."""
    o=s.concha(nom,q,off,mat,suave,sub);v=verts(o);a=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('normal',a);n=a2(a.reshape(-1,3));h,b=fn(v);o.data.vertices.foreach_set('co',b2(v+n*h[:,None]).ravel());o.data.update();bordea(o,b);return s.pon(o,W or s.c.pesa,tris,esc)
def _pie(s,v):return np.clip((v[:,1]-s.pie*.4)*14,.25,1)
def peto(s,mat,margen=.018,tris=1000,vueltas=45,**k):
    """Coraza de chapa lisa: se alisa a fondo y luego se saca del cuerpo solo lo justo, sin copiar la anatomía."""
    s.coraza(mat,.024,tris=tris,**k);o=s.cor;v=verts(o);E=np.array([e.vertices[:] for e in o.data.edges]);cn=np.zeros(len(E),int);d={tuple(sorted(e)):i for i,e in enumerate(E.tolist())}
    for p in o.data.polygons:
        q=list(p.vertices)
        for a,b in zip(q,q[1:]+q[:1]):cn[d[tuple(sorted((a,b)))]]+=1
    bo=np.zeros(len(v),bool);bo[E[cn==1].ravel()]=True;I=np.r_[E[:,0],E[:,1]];J=np.r_[E[:,1],E[:,0]];ok=~bo[I]|bo[J];I=I[ok];J=J[ok];g=np.maximum(np.bincount(I,minlength=len(v)),1)
    B=BVHTree.FromPolygons([Vector(x) for x in s.V],[list(map(int,f)) for f in s.c.F if (s.tr|s.br)[f].all()])
    def alisa(v,n):
        for _ in range(n):v=.5*v+.5*np.stack([np.bincount(I,v[J,i],len(v)) for i in range(3)],1)/g[:,None]
        return v
    def saca(v,m):
        w=v.copy()
        for i,x in enumerate(v):
            p,n,_,di=B.find_nearest(Vector(x));p=np.array(p);n=np.array(n);h=(x-p)@n
            if h<m:u=np.array([x[0],0,x[2]]);u/=np.linalg.norm(u)+1e-9;w[i]=x+u*(m-h)/max(.5,u@n)
        return w
    for _ in range(4):v=saca(alisa(v,vueltas),margen)
    v=saca(alisa(v,14),margen*.8);v=alisa(v,3);o.data.vertices.foreach_set('co',b2(v).ravel());o.data.update();s.bc=None;return o
def rocas(s,alto=.028,an=.030,sep=.15,ladeo=.22,seed=5):
    """Bloques de piedra separados por grietas; el borde pinta la grieta."""
    rg=np.random.default_rng(seed);P=[]
    for p in s.V[rg.permutation(len(s.V))]:
        if all((p-q)@(p-q)>sep*sep for q in P):P.append(p)
    P=np.array(P);T_=rg.normal(0,1,P.shape);A=rg.uniform(.6,1.25,len(P))
    def f(v):
        h=np.zeros(len(v));b=h.copy()
        for a in np.array_split(np.arange(len(v)),max(1,len(v)//2500)):
            d=np.linalg.norm(v[a,None]-P[None],axis=2);i=d.argmin(1);e=np.sort(d,1)[:,:2];g=np.clip((e[:,1]-e[:,0])/an,0,1);h[a]=g**.6*(alto*A[i]+np.clip(np.einsum('ij,ij->i',v[a]-P[i],T_[i])*ladeo,-.02,.02));b[a]=g<.42
        return h*liso(s,v)*_pie(s,v),b
    return f
def liso(s,v):
    """Menos relieve bajo la falda, para que no la atraviese."""
    br=np.abs(v[:,0])>s.hx*1.02;return np.where(br&(v[:,1]>s.rod+.30),1,1-.85*np.clip((s.cin+.09-v[:,1])*12,0,1)*np.clip((v[:,1]-s.rod+.09)*9,0,1))
def corteza(s,alto=.020):
    def f(v):
        g=np.abs(np.sin(v[:,0]*42+2.2*np.sin(v[:,1]*7)+v[:,2]*33+1.2*np.sin(v[:,1]*19)));return alto*(g**.7)*(.7+.5*np.sin(v[:,1]*11+v[:,0]*5))*liso(s,v)*_pie(s,v),(g<.22)*1.
    return f
def quitina(s,paso=.095,alto=.016):
    """Placas solapadas: anillos a lo largo del tronco y de cada miembro."""
    def f(v):
        t=s.c.t_brazo(v);br=(np.abs(v[:,0])>s.hx*1.02)&(t>.05);x=np.where(br,t*.30/paso,(3-v[:,1])/paso);k=x%1;return alto*(1-k)**.5*(.35+.65*(k>.02))*liso(s,v),(k>.86)*1.
    return f
def cuerpo(s,brazo=1.82,abajo=None,arriba=None):return (s.tr&(s.y<(s.c.cuello-.0 if arriba is None else arriba)))|(s.br&(s.tb<brazo))|(s.c.pi&(s.y>(s.pie+.03 if abajo is None else abajo)))
def ala_insecto(s,nom,k,mat,pts,z=-.10,off=(0,0,0),comba=.10,borde=None,esc=1.,ang=.0,tris=300):
    """Ala plana de contorno pts (x hacia fuera, y arriba, desde el hombro)."""
    q='L' if k>0 else 'R';W0=s.B['Wing_'+q][:3,3];w=np.zeros(15);w[13+(q=='R')]=1;W=lambda V:np.tile(w,(len(V),1));B=np.array(pts+[pts[0]],float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))];u=np.linspace(0,t[-1],72,endpoint=False);B=np.stack([np.interp(u,t,B[:,j]) for j in(0,1)],1)
    for _ in range(4):B=.5*B+.25*(np.roll(B,1,0)+np.roll(B,-1,0))
    c=B.mean(0);pt=lambda p,dz=0:W0+np.array([k*(p[0]*np.cos(ang)+off[0]),p[1]+off[1],z*p[0]*1.2-abs(p[0])*np.sin(ang)-comba*np.sin(min(1,abs(p[0]))*pi*.8)+off[2]+dz])*esc
    R=np.linspace(.01,1,20);g=anillos([[pt(c+(b-c)*r) for b in B] for r in R]);n=np.cross(g[0][g[1][300][1]]-g[0][g[1][300][0]],g[0][g[1][300][2]]-g[0][g[1][300][0]]);g=g if n[2]>0 else gira(g);o=s.pieza(nom+q,g,mat,W,tris,1.6)
    r=np.repeat(R,72);h=np.tile(np.arange(72)/72*2*pi,20)
    if borde:bordea(o,borde(r,h))
    return W,pt,c
def brazos_extra(s,mat,baja=.27,k=.86,d1=(.55,-.75,.35),d2=(-.35,.25,.90)):
    """Segundo par de brazos, con el codo doblado y sujetos al tronco. Devuelve codo y muñeca de cada lado."""
    out={};W=s.rig('Torso_Main')
    for q,sg in(('L',1),('R',-1)):
        a,b,c=s.c.brazo[q];m=np.zeros(len(s.c.V),bool);m[:len(s.V)]=(s.br&(s.V[:,0]*sg>0))[:len(s.V)];F=np.array([f for f in s.c.F if m[f].all()]);u,inv=np.unique(F,return_inverse=True);F=inv.reshape(F.shape);V=s.c.V[u];uv=s.c.cil(V,F);t=s.c.t_brazo(V)
        D=lambda d:np.array([d[0]*sg,d[1],d[2]])/np.linalg.norm(d);R1=rot((b-a)/np.linalg.norm(b-a),D(d1));A=a+np.array([-.05*sg,-baja,.03]);G_=lambda x:A+((x-a)@R1.T)*k;e=G_(b);x2=R1@((c-b)/np.linalg.norm(c-b));R2=rot(x2,D(d2));w=np.clip((t-.86)/.28,0,1);w=(w*w*(3-2*w))[:,None];P_=G_(V);P2=e+(P_-e)@R2.T;o=obj('brazo2'+q,P_*(1-w)+P2*w,F,mat,uv);subdiv(o);s.pon(o,W,1000,1.2);out[q]=(A,e,e+R2@(G_(c)-e))
    return out
def anillo(p,ax,r,gr,mat,s,W,nom,tris=110):
    ax=ax/np.linalg.norm(ax);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(ax,u);s.pieza(nom,tubo([p+r*(np.cos(a)*u+np.sin(a)*v) for a in np.linspace(0,2*pi,24,endpoint=False)],gr,7,True,arr=ax),mat,W,tris)
def lianas(s,mat,n=9,L=(.35,.7),r=.012,W=None,y=None):
    G=[];rg=s.rg;y=s.cin if y is None else y
    for h in np.linspace(0,2*pi,n,endpoint=False)+rg.uniform(0,.4,n):R=s.c.radio(y,h)+.055;q=np.array([np.sin(h),0,np.cos(h)]);l=rg.uniform(*L);G.append(tubo([q*(R+.02*np.sin(t*7+h))+[.02*np.sin(t*9+h*3),y-l*t,0] for t in np.linspace(0,1,9)],np.linspace(r,r*.25,9),6,arr=q))
    s.pieza('lianas%d'%len(s.pr),une(*G),mat,lambda V:pesa_falda(s.c,V,s.cin),44*n)
def antenas(s,mat,pts,r,pluma=0,W=None):
    Q=par_tubo(s,'antenas',pts,r,mat,s.rig(s.H),200,6)
    if pluma:
        G=[]
        for i in range(4,29,1):
            for k in(1,-1):
                for e in(1,-1):p=Q[i];d=Q[min(i+1,29)]-Q[i-1];d/=np.linalg.norm(d);n=np.cross(d,[0,0,1.]);n/=np.linalg.norm(n);L=pluma*np.sin(pi*min(1,(i-2)/27))+.05;G.append(tubo([s.P(k*p[0],p[1],p[2]),s.P(k*(p+(n*e+d*.5)*L)[0],*(p+(n*e+d*.5)*L)[1:])],[.0055,.0015],3,arr=(0,0,1)))
        s.pieza('barbas',une(*G),mat,s.rig(s.H),900)
MUJER=macro('female','young',{'max':.35,'average':.65},{'average':1.},.6)
GUERRERA={'spine02':(1.12,1.02,1.08),'spine01':(1.16,1.02,1.10),'clavicle':(1.18,1.1),'upperarm':(1.08,1.15),'lowerarm':(1.14,1.18),'wrist':(1.3,1.25),'upperleg':(1.,1.08),'lowerleg':(1.,1.1),'foot':(1.15,1.15),'head':(1.06,1.06)}
COLOSO=dict(BESTIA,**{'upperarm':(1.2,2.0),'lowerarm':(1.35,2.05),'wrist':(1.9,1.9),'upperleg':(.72,1.55),'lowerleg':(.76,1.65),'foot':(1.5,1.5)})
FUEGO=lambda s,base,n,L,r,co,W,g=(.02,.05):s.luz(une(*[tubo([p,p+[w[0],l*.35,w[2]],p+[-w[0],l*.7,-w[2]],p+[w[0]*.7,l,0]],[r*.8,r,r*.6,.001],6,arr=(1,0,0)) for i in range(n) for p in[np.array(base)+s.rg.uniform(-1,1,3)*[g[1],0,g[1]]] for l in[s.rg.uniform(*L)] for w in[s.rg.normal(0,g[0],3)]]),W,co,1.)
# ------------------------------------------------------------------ gólem del glaciar
def f_cryon():
    ficha('cryon',COLOSO,MACHO,2.46,'middleage_caucasian_male','ice',{**TORSO},marca=.2,luzpiel=1.)
    s=Sastre('cryon');T=s.T;hi=T('laca','#a4c8dc','#6c9cb8','#3c7ca8',esc=.4,rel=.25,rug=.30,desgaste=.35);cu=T('cuero','#3c4650','#20282e');pl=T('pelaje','#8c9aa8','#5c6a78');br=T('hierro','#6c7c88','#3c4850');hu=T('hueso','#c8d4d8','#84949c')
    f=rocas(s,.034,.030,.165);relieva(s,'hielo',cuerpo(s,abajo=-1),hi,f,.012,4600);s.faldon(pl,s.rod+.14,.14,7,.016,.092,rasga=.22,tris=440);s.faldon(cu,s.rod+.02,.10,1,.006,.106,angs=(-.42,.42),rasga=.10,tris=200,n=40);s.cinto(cu,br,.12,.090);s.craneo(s.cuelga(0,.02,.135),.072,hu,s.rig('Pelvis_Chassis'),tris=240)
    cabeza(s,'cryon',hi,1.36,cz.grieta,'#5ce0ff',False,3200,fuerza=1.);P=s.P;c=s.c;rg=s.rg
    s.cristal([(P(.62*np.sin(a),.70+.10*np.cos(a),-.10+.30*np.cos(a)),[np.sin(a)*.8,1.,-.15],rg.uniform(.13,.20)+.12*(abs(a)<.3),.030) for a in(-1.3,-.85,-.42,0,.42,.85,1.3)],s.H,'#a8e8ff',.40)
    s.cristal([(P(x,-1.0,.62),[x*.4,-1.,.25],.10+.07*(1-abs(x)),.018) for x in(-.36,-.18,0,.18,.36)],MAND,'#b8ecff',.35)
    for q,k in(('L',1),('R',-1)):
        a,b,e=c.brazo[q];ax=(b-a)/np.linalg.norm(b-a);ab=(e-b)/np.linalg.norm(e-b);R=s.RB[q];o=np.array([k*.5,.86,0]);s.cristal([(a+ax*(.09*j-.08)+[0,R*.75,.06*z],[k*(.2+.35*j),1.,.45*z],rg.uniform(.20,.36),.038) for j in range(3) for z in(-1,1)]+[(a+ax*.02+[0,R*.8,0],[k*.35,1,0],.44,.052)],'Arm_Or_Foreleg_'+q,'#8cd8fa',.36)
        s.cristal([(b+(e-b)*t+o*R*.55,o+ab*.5+[0,0,.4*z],rg.uniform(.15,.24),.028) for t in(.15,.42,.68) for z in(-1,1)],'Elbow_Joint_'+q,'#8cd8fa',.36)
    y=c.hombro-.17;z=s.sup_z(0,y)+.030;s.cristal([([0,y-.10,z],[0,1,.12],.20,.062)],'Torso_Main','#4cc8ff',1.);s.cristal([([.09*np.sin(a),y+.10*np.cos(a)-.01,z-.015],[np.sin(a),np.cos(a),.5],.10,.022) for a in np.linspace(0,2*pi,7,endpoint=False)],'Torso_Main','#a8e8ff',.45)
    T_='Torso_Main';venas(s,'#5cd8ff',{T_:(7,lambda V:(V[:,2]>.04)&(V[:,1]>s.cin+.05)),'Arm_Or_Foreleg_L':(3,lambda V:V[:,1]>0),'Arm_Or_Foreleg_R':(3,lambda V:V[:,1]>0)},.022,.9)
    s.rostro(None,**LIMPIO);s.pinturas=[(grietas(s,.065,.007,.8),'#4c8cb0')];s.ve(False,False,(1.65,2.4),None,(-1,s.pie+.08));s.fin(srgb('#c0e4f8'),.99,1.2,tris=2800,brillo=.4,tapado=True)
# ------------------------------------------------------------------ coloso de lava
def f_magmor():
    ficha('magmor',dict(COLOSO,head=(1.15,1.15)),PANZA,2.56,'middleage_caucasian_male','brown',{**TORSO},marca=.3,luzpiel=.30)
    s=Sastre('magmor');T=s.T;ro=T('hueso','#332c2a','#1a1514','#ff5a0c',esc=.16,rel=.9,rug=.85,desgaste=.25);hi=T('hierro','#4c4644','#241f1e');br=T('hierro','#8c5024','#4c2810');cu=T('cuero','#2c1c16','#140c0a')
    relieva(s,'lava',cuerpo(s,abajo=-1),ro,rocas(s,.040,.040,.175,.25,9),.012,5200);s.faldon(cu,s.rod+.08,.13,8,.016,.066,rasga=.30,tris=460);s.cinto(hi,br,.14,.080);bt=s.sup(s.fal);s.tiras(hi,br,12,.30,.038,tris=420)
    cabeza(s,'magmor',ro,1.36,cz.grieta,'#ffb82c',False,3400,fuerza=1.);P=s.P;c=s.c;rg=s.rg
    s.luz(bola(P(0,-.42,.62),np.array([.52,.12,.42])*s.U,16,8),s.H,'#ff7a14',1.);dientes(s,[(x,-.34,1.0-.35*x,e) for x,e in((.10,.8),(.26,1.1),(.42,.8))],ro,.20,.075,s.rig(s.H),-1)
    for co,n,L,r in(('#ff4a08',12,(.16,.34),.036),('#ffc83c',8,(.10,.22),.024)):FUEGO(s,P(0,.80,-.15),n,L,r,co,s.H,(.022,.10))
    T_='Torso_Main'
    for q,k in(('L',1),('R',-1)):
        a,b,e=c.brazo[q];ax=(b-a)/np.linalg.norm(b-a);R=s.RB[q];hu='Arm_Or_Foreleg_'+q;G=[]
        for j,(u,L) in enumerate(((-.06,.20),(.05,.24),(.15,.17))):p=a+ax*u+np.array([k*.02,R*.80,0]);G.append(tubo([p,p+[k*.03,L*.5,0],p+[k*.05,L,0]],[.075,.055,.032],7,arr=(0,0,1)));FUEGO(s,p+np.array([k*.05,L*.92,0]),4,(.08,.17),.022,'#ff7a18',hu,(.012,.015))
        s.pieza('volcan'+q,une(*G),ro,s.rig(hu),260,liso=False);anillo(b+(e-b)*.35,e-b,R*.98,.026,hi,s,s.el(q),'gri'+q);anillo(b+(e-b)*.62,e-b,R*.92,.026,hi,s,s.el(q),'grj'+q)
    B={T_:(16,lambda V:(V[:,1]>s.cin))};B.update({'Arm_Or_Foreleg_'+q:(6,lambda V:V[:,1]>0) for q in'LR'});B.update({'Elbow_Joint_'+q:(5,lambda V:s.tb<1.7) for q in'LR'});B.update({'Knee_Hock_'+q:(3,lambda V:V[:,1]>s.pie) for q in'LR'});venas(s,'#ff7a14',B,.026,1.,8)
    y=c.hombro-.22;z=s.sup_z(0,y)+.03;s.luz(bola([0,y,z-.02],[.075,.09,.05],16,10),T_,'#ffae28',1.);G=[]
    for a in np.linspace(0,2*pi,8,endpoint=False):p=np.array([.10*np.sin(a),y+.115*np.cos(a),z-.01]);G.append(tubo([p-[0,0,.03],p+np.array([-.02*np.sin(a),-.02*np.cos(a),.05])],[.042,.014],6))
    s.pieza('crater',une(*G),ro,s.rig(T_),260,liso=False)
    s.rostro(None,**LIMPIO);s.pinturas=[(grietas(s,.065,.007,1.),'#ff5a0c')];s.ve(False,False,(1.65,2.4),None,(-1,s.pie+.08));s.fin(srgb('#2c2422'),.97,1.6,tris=2800,brillo=.3,tapado=True)
# ------------------------------------------------------------------ gólem de la forja
def f_ferrum():
    ficha('ferrum',COLOSO,MACHO,2.52,'middleage_caucasian_male','brown',{**TORSO},marca=.3,luzpiel=.35)
    s=Sastre('ferrum');T=s.T;ne=T('hierro','#4c4a4c','#2a282a','#9c6c30',desgaste=.14);br=T('hierro','#a8743c','#5c3818');ox=T('hierro','#6c3c24','#341c12',desgaste=.3);cu=T('cuero','#3c2418','#1c100a');ro=T('hueso','#443c38','#241e1c','#e0480c',esc=.18,rel=.8)
    c=s.c;relieva(s,'nucleo',cuerpo(s,abajo=-1),ro,rocas(s,.016,.026,.12,.12,7),.010,3600);bt=tronco(s);s.faldon(cu,s.rod-.04,.13,10,.018,.040,rasga=.10,tris=520)
    for i in range(8):s.panel(ne,i*pi/4,.60,s.cin,s.rod+.10,.10,.072,.08,tris=110)
    s.cinto(br,ne,.12,.080);s.coraza(ne,.042,ancho=.92,tris=900,y0=s.cin+.12);s.hombreras(ne,br,4,'LR',1.30,tris=820);s.brazales(ne,br,1.12,1.9,.036);s.grebas(ne,br,.040)
    cabeza(s,'ferrum',ne,1.34,None,'#ff9a24',False,2800,fuerza=1.);P=s.P
    s.pieza('rejilla',une(*[tubo([P(x,-.22,1.06-.25*x*x),P(x,-.70,1.02-.25*x*x)],.013,6,arr=(1,0,0)) for x in(-.32,-.16,0,.16,.32)]),br,s.rig(s.H),130);s.luz(bola(P(0,-.44,.66),np.array([.44,.22,.20])*s.U,14,8),s.H,'#ff6a10',1.);s.pieza('remaches_c',une(*[bola(P(k*.80,y,.28),[.014]*3,7,5) for k in(1,-1) for y in(.75,.45,-.1,-.4)]),br,s.rig(s.H),200)
    # caldera en el pecho
    y=c.hombro-.20;z=s.sup_z(0,y)+.055;T_='Torso_Main';ar=lambda r,g,zz:tubo([[r*np.sin(a),y+r*np.cos(a),zz] for a in np.linspace(0,2*pi,32,endpoint=False)],g,8,True,arr=(0,0,1));s.pieza('boca_c',une(ar(.135,.026,z),ar(.095,.012,z+.012)),br,s.rig(T_),420);s.luz(bola([0,y,z-.012],[.118,.118,.022],22,8),T_,'#ff7a18',1.)
    s.pieza('barrotes',une(*[tubo([[x,y-np.sqrt(.12**2-x*x),z+.022],[x,y+np.sqrt(.12**2-x*x),z+.022]],.010,6,arr=(1,0,0)) for x in(-.07,-.024,.024,.07)]),ne,s.rig(T_),110);s.pieza('remaches',une(*[bola([.165*np.sin(a),y+.165*np.cos(a),s.sup_z(.165*np.sin(a),y+.165*np.cos(a))+.046],[.013]*3,7,5) for a in np.linspace(0,2*pi,10,endpoint=False)]),br,s.rig(T_),260)
    # chimeneas
    for k in(1,-1):
        b=np.array([k*.17,c.hombro-.10,espalda(s,c.hombro-.10,k*.17)-.02]);p=b+[k*.03,.52,-.05];s.pieza('chimenea%d'%k,une(tubo([b,b+(p-b)*.5,p-[0,.03,0],p],[.072,.064,.060,.064],14,arr=(0,0,1)),*[tubo([b+(p-b)*t+.070*np.array([np.sin(a),0,np.cos(a)]) for a in np.linspace(0,2*pi,18,endpoint=False)],.012,6,True) for t in(.25,.6,.97)]),ne,s.rig(T_),420);FUEGO(s,p-[0,.03,0],7,(.12,.26),.030,'#ff6a10',T_,(.014,.022));FUEGO(s,p-[0,.03,0],4,(.08,.16),.022,'#ffd048',T_,(.01,.015))
    # martillo de forja
    s.asta('R',T('madera','#3c281c'),-.40,.98,.026);p,d,f,l=s.eje('R');s.bloque('R',p+d*.98,f,.125,.115,.40,ne,240,'maza',.18);[s.bloque('R',p+d*.98+f*k*.17,f,.138,.128,.05,br,110,'banda',.2) for k in(1,-1)]
    for k in(1,-1):s.luz(tubo([p+d*.98+f*k*.215+l*.09*np.sin(a)+d*.09*np.cos(a) for a in np.linspace(0,2*pi,16,endpoint=False)],.009,5,True,arr=f),'Elbow_Joint_R','#ff6a10',1.)
    venas(s,'#ff6a10',{'Arm_Or_Foreleg_L':(6,lambda V:V[:,1]>0),'Arm_Or_Foreleg_R':(6,lambda V:V[:,1]>0),T_:(6,lambda V:V[:,1]<s.cin+.16),'Knee_Hock_L':(3,lambda V:V[:,1]>s.rod-.1),'Knee_Hock_R':(3,lambda V:V[:,1]>s.rod-.1)},.014,1.)
    s.rostro(None,**LIMPIO);s.pinturas=[(grietas(s,.065,.007,.9),'#d04a10')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#38302e'),.96,1.4,tris=2800,brillo=.4,tapado=True)
# ------------------------------------------------------------------ ent
def f_oldrun():
    ficha('oldrun',dict(COLOSO,neck=(.8,1.8)),MACHO,2.60,'old_caucasian_male','brown',{**TORSO},marca=.3,luzpiel=.40)
    s=Sastre('oldrun');T=s.T;ma=T('madera','#5c4630','#32241a','#1c120c',esc=.14,rel=.7);ho=T('cuero','#5c7c2c','#34501c',esc=.05);h2=T('cuero','#b0702c','#6c3c18',esc=.05);mu=T('burda','#4c6428','#2c3c18');so=T('burda','#5c4c30');sa='#ffa42c';rg=s.rg;c=s.c
    relieva(s,'corteza',cuerpo(s,abajo=-1),ma,corteza(s,.022),.012,4800);hojas_falda(s,(ho,mu),n=28,L=(.36,.56),an=.062,off=.055,filas=2);lianas(s,ho,8,(.3,.6),.012);soga_cinto(s,so,False)
    cabeza(s,'oldrun',ma,1.36,None,'#ffb83c',False,3600,fuerza=1.);P=s.P
    # copa: ramas que se bifurcan y hojas
    G=[];H_=[];H2=[]
    def rama(p,d,L,r,n):
        d=d/np.linalg.norm(d);q=p+d*L*.5+rg.normal(0,.02,3);e=p+d*L+[0,.04*L,0];G.append(tubo([p,q,e],[r,r*.8,r*.55],7,arr=(0,0,1)))
        if n:
            for _ in range(2 if n<3 else 3):rama(e,d+rg.normal(0,.55,3)*[1,.5,1]+[0,.15,0],L*rg.uniform(.62,.8),r*.55,n-1)
        else:
            for _ in range(5):v=rg.normal(0,1,3);(H_ if rg.random()<.72 else H2).append(hoja_(e+v*.025,v+[0,.2,0],rg.uniform(.07,.12),.026,rg.normal(0,1,3),.08))
    for k in(1,-1):rama(P(k*.66,1.30,-.1),np.array([k*.55,1.,-.1]),.24,.050,3)
    s.pieza('ramas',une(*G),ma,s.rig(s.H),900);s.pieza('hojas_v',une(*H_),ho,s.rig(s.H),13*len(H_));s.pieza('hojas_o',une(*H2),h2,s.rig(s.H),13*len(H2))
    # tocones y musgo en los hombros
    for q,k in(('L',1),('R',-1)):
        a,b,e=c.brazo[q];ax=(b-a)/np.linalg.norm(b-a);R=s.RB[q];G=[];H3=[]
        for j,(u,L) in enumerate(((-.08,.17),(.03,.30),(.13,.20))):
            p=a+ax*u+np.array([0,R*.75,.03*(j-1)]);d=np.array([k*(.25+.3*j),1.,.3*(j-1)]);d/=np.linalg.norm(d);G.append(tubo([p,p+d*L*.5+[k*.02,0,0],p+d*L],[.052,.036,.014],8,arr=(0,0,1)))
            for _ in range(5):v=rg.normal(0,1,3);H3.append(hoja_(p+d*L*rg.uniform(.7,1.),v+[0,.3,0],rg.uniform(.07,.11),.026,rg.normal(0,1,3),.08))
        s.pieza('tocon'+q,une(*G),ma,s.rig('Arm_Or_Foreleg_'+q),260);s.pieza('brote'+q,une(*H3),ho,s.rig('Arm_Or_Foreleg_'+q),13*len(H3))
        _,e1,e2=s._marco(b,e);s.pieza('raices'+q,une(*[tubo([b+(e-b)*t+(s.RB[q]*.92-.02*t)*(np.cos(o+t*7)*e1+np.sin(o+t*7)*e2) for t in np.linspace(-.05,.95,22)],np.linspace(.020,.010,22),6) for o in(0,2.1,4.2)]),ma,s.el(q),360)
    s.tonos('#2c3a18','#7c9440',50);s.pelambre(s.hombros(.16)&(c.N[:,1]>.2),420,(.05,.11),('#26341a','#7c9440'),off=.045,baja=.8,an=.05)
    setas(s,[(np.array([x,y,s.sup_z(x,y)+.035]),h) for x,y,h in((.17,c.hombro-.10,.02),(.21,c.hombro-.16,.02),(-.14,c.hombro-.30,.02))],s.rig('Torso_Main'),T('hueso','#c8b890'),T('goma','#c0602c','#7c3010'),1.3)
    y=c.hombro-.24;z=s.sup_z(0,y)+.022;s.luz(tubo([[.0,y+.13,z],[.025,y+.05,z+.006],[-.02,y-.03,z+.004],[.015,y-.15,z-.004]],[.008,.034,.030,.004],9,plano=.4,arr=(0,0,1)),'Torso_Main',sa,1.)
    B={'Torso_Main':(14,lambda V:(V[:,1]>s.cin+.02)&(V[:,2]>-.02))};B.update({'Arm_Or_Foreleg_'+q:(4,lambda V:V[:,1]>0) for q in'LR'});B.update({'Elbow_Joint_'+q:(3,lambda V:s.tb<1.7) for q in'LR'});venas(s,sa,B,.026,1.,9)
    # pies de raíz
    for q in'LR':
        a=c.pierna[q][2];s.pieza('raiz'+q,une(*[tubo([a+[0,.10,0],a+.07*np.array([np.sin(h),-.2,np.cos(h)]),np.array([a[0]+L*.65*np.sin(h),.035,a[2]+.03+L*.65*np.cos(h)]),np.array([a[0]+L*np.sin(h),.010,a[2]+.03+L*np.cos(h)])],[.045,.042,.030,.005],7) for h,L in zip(np.linspace(0,2*pi,9,endpoint=False),rg.uniform(.17,.28,9))]),ma,s.rig('Knee_Hock_'+q),380)
    ga=T('madera','#3c2c1e','#1c130c');dedos_garra(s,ga,1.6);s.rostro(None,**LIMPIO);s.pinturas=[(lambda Q:(np.abs(np.sin(Q[:,0]*60+Q[:,1]*20+Q[:,2]*50))<.3)*.7,'#1c120c')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#5c4630'),.95,1.5,tris=2800,brillo=.1,tapado=True)
# ------------------------------------------------------------------ micónido
def f_sporul():
    ficha('sporul',{**GORDO,'neck':(.7,1.5)},PANZA,2.10,'old_caucasian_male','ice',{**TORSO},marca=.4,luzpiel=.95)
    s=Sastre('sporul');T=s.T;ca=T('cuero','#c8b8a4','#94806c',esc=.18,rel=.5,rug=.7);so_=T('goma','#a0285c','#5c1438','#dcd0c0',rug=.35,rel=.2);la=T('hueso','#d8c8b0','#9c8468');mu=T('burda','#5c5a3c','#36341f');cu=T('cuero','#4c3828');so=T('burda','#8a7a54');ma=T('madera','#5c4838','#33261c');rg=s.rg;c=s.c
    fl=lambda v:(.012*liso(s,v)*np.abs(np.sin(v[:,0]*26+2*np.sin(v[:,1]*6)+v[:,2]*22)),(np.abs(np.sin(v[:,0]*26+2*np.sin(v[:,1]*6)+v[:,2]*22))<.12)*1.)
    relieva(s,'tallo',cuerpo(s),ca,fl,.008,3400);s.faldon(mu,s.rod-.02,.15,9,.018,.050,rasga=.34,tris=560,n=130);s.faldon(cu,s.rod+.18,.14,7,.014,.068,rasga=.20,tris=380);soga_cinto(s,so);s.tahali(cu,1,.034,_sobre(s,.028))
    cabeza(s,'sporul',ca,1.38,None,'#8affd8',False,3200,fuerza=.9);P=s.P
    # sombrero: cúpula, láminas y motas
    o=P(0,.80,-.10);R=.46;hs=np.linspace(0,2*pi,64,endpoint=False);on=lambda h:1+.05*np.sin(h*5)+.03*np.sin(h*9+1);an_=lambda r,y:[o+[r*R*on(h)*np.sin(h),y*R,r*R*on(h)*np.cos(h)] for h in hs]
    g=anillos([an_(np.sin(t),.78*np.cos(t)**.8 if t<pi/2 else 0) for t in np.linspace(.01,pi/2-.02,16)]+[an_(1.02,-.06),an_(1.0,-.13),an_(.93,-.12)]);n=np.cross(g[0][64*6]-g[0][64*5],g[0][64*5+1]-g[0][64*5]);s.pieza('sombrero',g if n[1]>0 or n@(g[0][64*5]-o)>0 else gira(g),so_,s.rig(s.H),900,1.6)
    s.pieza('laminas',une(*[tubo([o+[.30*R*np.sin(h),-.02*R,.30*R*np.cos(h)],o+[.65*R*np.sin(h),-.10*R,.65*R*np.cos(h)],o+[.95*R*np.sin(h),-.10*R,.95*R*np.cos(h)]],[.012,.030,.006],4,plano=.12,arr=(np.cos(h),0,-np.sin(h))) for h in np.linspace(0,2*pi,44,endpoint=False)]),la,s.rig(s.H),700)
    G=[]
    for h,t in((.3,.5),(1.2,.9),(2.2,.6),(3.1,1.0),(4.0,.55),(4.9,.95),(5.7,.75),(.8,1.2),(2.7,1.25),(5.3,1.28),(3.6,.2)):u=np.array([np.sin(t)*np.sin(h),.78*np.cos(t)**.8,np.sin(t)*np.cos(h)])*R;G.append(bola(o+u*1.0,np.array([.055,.026,.055])*rg.uniform(.6,1.1),10,6))
    s.pieza('motas',une(*G),la,s.rig(s.H),420)
    s.pieza('anillo',tubo([P(.98*np.sin(h),-1.18+.08*np.sin(h*6),-.2+.98*np.cos(h)) for h in np.linspace(0,2*pi,40,endpoint=False)],.030,8,True),la,_ANILLO(s),300)
    setas(s,[(np.array([k*x,y,s.sup_z(k*x,y)-.01]),h) for x,y,h,k in((.24,c.hombro+.02,.07,1),(.30,c.hombro+.0,.045,1),(.27,c.hombro+.01,.06,-1))],s.rig('Torso_Main'),la,so_,1.5)
    for q in'LR':a,b,e=c.brazo[q];sg=1 if q=='L' else -1;setas(s,[(a+(b-a)*t+[0,s.RB[q]*.9,z],h) for t,z,h in((.1,.02,.09),(.35,-.04,.06),(.55,.03,.045))],s.rig('Arm_Or_Foreleg_'+q),la,so_,1.35);s.vendas(mu,'Elbow_Joint_',.55,.92,4,90) if q=='L' else None
    # barba de hifas luminosas
    s.luz(une(*[tubo([P(x,-1.0,.78-.3*abs(x)),P(x*1.1,-1.5,1.02-.3*abs(x)),P(x*1.05,-1.5-L,1.02-.3*abs(x))],[.007,.006,.002],4,arr=(0,0,1)) for x,L in zip(np.linspace(-.6,.6,11),rg.uniform(.3,.9,11))]),s.H,'#5cf0c0',.7);s.luz(une(*[bola(P(x*1.05,-1.5-L,1.02-.3*abs(x)),[.011]*3,7,5) for x,L in zip(np.linspace(-.6,.6,11),rg.uniform(.3,.9,11))]),s.H,'#8affd8',1.)
    # maza de seta
    s.loft('R',[(-.30,.028,.028),(0,.024,.024),(.40,.036,.036),(.62,.070,.070),(.80,.105,.100),(.96,.095,.09),(1.04,.045,.045),(1.06,.004,.004)],ma,300);p,d,f,l=s.eje('R');s.pieza('puas',une(*[tubo([p+d*t+.085*n,p+d*t+n*.17],[.022,.001],6,arr=d) for t,o_ in((.68,0),(.80,.5),(.93,1)) for a in np.linspace(0,2*pi,6,endpoint=False)+o_ for n in[np.cos(a)*f+np.sin(a)*l]]),la,s.el('R'),300)
    s.farol('L',T('hierro','#5c5440','#3c3024'),'#8affc8',1.05)
    s.rostro(None,**LIMPIO);s.pinturas=[(lunares(s,.8,.6,.4),'#8c6c70')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#c4b09c'),.90,1.3,tris=2800,brillo=.3,tapado=True)
def _ANILLO(s):return lambda V:_rota(s,V,-.6,-2.)
# ------------------------------------------------------------------ mantis
def f_xylith():
    ficha('xylith',{**FLACO,'neck':(1.1,.9),'lowerarm':(1.45,1.),'upperarm':(1.2,1.),'upperleg':(1.05,.95),'lowerleg':(1.12,.92)},HOMBRE,2.12,'middleage_caucasian_male','brown',{},marca=.2,luzpiel=.6)
    s=Sastre('xylith');T=s.T;qu=T('laca','#5c8c2c','#36601c','#26400f',esc=.2,rel=.2,rug=.28);q2=T('laca','#88a83c','#546c20','#c8b45c',rug=.3);al=T('cuero','#90b048','#5c7c2c','#34501c',esc=.12,rel=.3,rug=.5);fi=T('hueso','#d8cc9c','#8c7c4c');cu=T('cuero','#4c3820');c=s.c;rg=s.rg
    relieva(s,'quitina',cuerpo(s),qu,quitina(s,.085,.016),.008,3400);s.coraza(q2,.030,ancho=.80,tris=520,y0=s.cin+.10,laminas=.07);s.hombreras(qu,q2,3,'LR',1.10,tris=520);picos(s,fi,'LR',1.05,3,.16)
    hojas_falda(s,(q2,qu),n=16,L=(.34,.50),an=.075,off=.05);s.cinto(cu,fi,.06,.060)
    cabeza(s,'xylith',qu,1.42,None,'#e8f08c',.55,2400,fuerza=.35);P=s.P;antenas(s,T('goma','#2c3c14'),[(.14,.62,.30),(.40,1.5,.42),(.90,2.3,.30),(1.6,2.7,.0),(2.2,2.55,-.35)],[.055,.035,.025,.018,.008])
    s.pieza('peto_c',une(*[tubo([P(.52*np.sin(a),-1.05-.22*j,-.18+.46*np.cos(a)) for a in np.linspace(0,2*pi,24,endpoint=False)],.022,7,True) for j in range(3)]),q2,_ANILLO(s),330)
    # guadañas dentadas en los antebrazos
    for q,k in(('L',1),('R',-1)):
        a,b,e=c.brazo[q];p,d,f,l=s.eje(q);t=np.linspace(0,1,22);X=.10-.46*np.sin(t*pi*.62)**1.2;Y=-.02+1.02*t;C=[p+d*y-f*x*.55+f*(.0) for x,y in zip(-X,Y)];s.pieza('guadana'+q,tubo(C,np.interp(t,[0,.15,.5,.85,1],[.030,.078,.074,.042,.002]),8,plano=.20,arr=l),q2,s.el(q),300);G=[]
        for i in range(3,19,2):v=C[i+1]-C[i-1];v/=np.linalg.norm(v);n=np.cross(l,v);n=n if n@f>0 else -n;G.append(tubo([C[i]+n*.050,C[i]+n*.115+v*.02],[.022,.001],6,arr=l))
        s.pieza('sierra'+q,une(*G),fi,s.el(q),240);s.brazales(q2,None,1.3,1.88,.016,q)
        ax=(e-b)/np.linalg.norm(e-b);o=np.array([k*.5,.3,-.9]);o-=ax*(o@ax);o/=np.linalg.norm(o);s.pieza('espina'+q,une(*[tubo([b+(e-b)*u+o*s.RB[q]*.6,b+(e-b)*u+o*(s.RB[q]+.09)-ax*.03],[.020,.001],6) for u in(.0,.25,.5)]),fi,s.el(q),120)
        a,b,e=c.pierna[q];s.pieza('espuela'+q,une(*[tubo([b+(e-b)*u+[0,0,-.03],b+(e-b)*u+[k*.02,.03,-.03-L]],[.026,.001],6,arr=(1,0,0)) for u,L in((-.02,.16),(.22,.12),(.42,.09))]),fi,s.rig('Knee_Hock_'+q),100)
        ner=lambda r,h:((np.abs(np.sin(h*7))<.10)|(r>.93))*1.;ala_insecto(s,'ala',k,al,[(.02,.10),(.30,.22),(.62,.10),(.80,-.25),(.74,-.62),(.50,-.88),(.26,-.72),(.08,-.30)],z=-.25,comba=.08,borde=ner,esc=1.05,ang=.35,tris=320);ala_insecto(s,'alb',k,q2,[(.0,.06),(.20,.12),(.38,-.10),(.44,-.55),(.34,-1.02),(.18,-.90),(.05,-.40)],z=-.35,off=(0,0,-.05),comba=.02,borde=ner,esc=1.05,ang=.6,tris=260)
    # abdomen de insecto
    Q,R=cola(s,qu,[(0,0,0),(0,-.06,-.20),(0,-.22,-.42),(0,-.40,-.56),(0,-.56,-.60)],[.10,.125,.115,.080,.010],560,anillado=.07,nom='abdomen')
    ga=T('hueso','#26360f');dedos_garra(s,ga,1.7);garras_pie(s,ga);s.rostro(None,**LIMPIO);s.pinturas=[(lunares(s,1.2,.5,.5),'#26400f')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#5c8c2c'),.95,1.,tris=2600,brillo=.6,tapado=True)
# ------------------------------------------------------------------ escarabajo hércules
def f_kheprion():
    ficha('kheprion',COLOSO,MACHO,2.30,'middleage_caucasian_male','brown',{**TORSO},marca=.2,luzpiel=.14)
    s=Sastre('kheprion');T=s.T;ne=T('laca','#33280f','#171106','#0c0904',esc=.25,rel=.22,rug=.20);ol=T('laca','#8c8430','#54501c','#241c0a',rug=.24,rel=.2);or_=T('hierro','#c09838','#74561c');cu=T('cuero','#4c3018','#28180c');ro=T('lana','#5c3c18','#33200c','#b08a3c');c=s.c;rg=s.rg;Tm='Torso_Main'
    relieva(s,'quitina',cuerpo(s),ne,quitina(s,.115,.022),.010,3800);s.faldon(ro,s.rod+.02,.12,9,.016,.050,rasga=.12,tris=520);s.tiras(ne,or_,12,.30,.040);s.cinto(ne,or_,.12,.066);s.coraza(ol,.040,ancho=.62,tris=560,y0=s.cin+.10,y1=c.cuello-.10,laminas=.10)
    cabeza(s,'kheprion',ne,1.36,None,'#ffb428','r',2800,fuerza=.6);P=s.P
    # cuernos: el superior sale del pronoto y el inferior de la cabeza
    U=s.U;pr=s.pieza('pronoto',bola(P(0,-.15,-.55),np.array([1.55,1.10,.95])*U,28,16),ne,s.rig(Tm),560,1.5);v=verts(pr);bordea(pr,(np.abs(v[:,1]-P(0,-.80,0)[1])<.03)*1.)
    N1=[P(0,.70,-.40),P(0,1.45,.05),P(0,1.95,.85),P(0,2.00,1.75),P(0,1.65,2.50)];t=np.linspace(0,1,24);cu_=lambda N:np.stack([np.interp(t,np.linspace(0,1,len(N)),np.array(N)[:,i]) for i in range(3)],1);sm=lambda Q:[Q.__setitem__(slice(1,-1),.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])) for _ in range(6)] and Q
    A_=sm(cu_(N1));B_=sm(cu_([P(0,.75,.75),P(0,1.0,1.25),P(0,1.05,1.85),P(0,1.45,2.30)]));s.pieza('cuerno_a',une(tubo(A_,np.interp(t,[0,.3,.8,1],[.42,.27,.14,.02])*U,12,arr=(1,0,0)),*[tubo([A_[i],A_[i]+[k*.05,-.045,.01]],[.13*U,.004],7) for i in(11,16) for k in(1,-1)]),ne,s.rig(Tm),420);s.pieza('cuerno_b',une(tubo(B_,np.interp(t,[0,.7,1],[.28,.13,.02])*U,11,arr=(1,0,0)),*[tubo([B_[i],B_[i]+[0,.07,-.02]],[.11*U,.004],7,arr=(1,0,0)) for i in(9,15)]),ne,s.rig(s.H),320)
    s.tonos('#3c2408','#c08c34',40);G=[]
    # élitros sobre la espalda
    zb=espalda(s,s.cin+.25);
    for k in(1,-1):
        L=[]
        for t_ in np.linspace(0,1,18):
            y=c.hombro+.02-(c.hombro-s.rod+.02-.12)*t_;w=.36*np.sin(pi*(.10+.90*(1-t_))**.8)**.7+.01 if t_>.02 else .20;L.append([np.array([k*(.012+w*(1-np.cos(a))*.5*1.),y,zb-.02-(.17*np.sin(pi*min(1,.2+t_*.85))+.03)*np.sin(a)**.8]) for a in np.linspace(.001,pi-.001,18)])
        g=anillos(L,False);n=np.cross(g[0][18*6]-g[0][18*5],g[0][18*5+1]-g[0][18*5]);g_=g if g and (np.cross(g[0][18*8+9]-g[0][18*7+9],g[0][18*7+10]-g[0][18*7+9])[2]<0) else gira(g);o=s.pieza('elitro%d'%k,g_,ol,s.rig(Tm),420,1.5);v=verts(o);bordea(o,(np.sin(v[:,0]*31+3)*np.sin(v[:,1]*23)>.62)*1.)
    s.hombreras(ol,ne,3,'LR',1.26,tris=620);picos(s,or_,'LR',1.30,3,.17);s.brazales(ol,or_,1.2,1.88,.036);s.grebas(ol,or_,.040)
    # patas medias
    for q,k in(('L',1),('R',-1)):
        a=np.array([k*(s.hx*.82),s.cin+.22,.04]);L=[a,a+[k*.17,-.02,.12],a+[k*.10,-.12,.30],a+[k*.02,-.10,.42]];s.pieza('pata_m'+q,une(tubo(L,[.040,.036,.026,.010],9),*[tubo([L[1]+(L[2]-L[1])*u,L[1]+(L[2]-L[1])*u+[k*.06,.01,.0]],[.014,.001],5) for u in(.1,.45,.8)],*[tubo([L[3]-[0,0,.03],L[3]+[k*.03*e,-.03,.05]],[.012,.001],5) for e in(1,-1)]),ne,s.rig(Tm),260)
    s.pelambre(s.hombros(.05)&(c.N[:,1]>.1),160,(.07,.12),('#3c2408','#c08c34'),off=.05,baja=.8);ga=T('hueso','#1c1408');dedos_garra(s,ga,1.4);garras_pie(s,ga);s.rostro(None,**LIMPIO);s.pinturas=[(manchas(31,27,.5,.5),'#0c0804')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#33280f'),.96,1.,tris=2800,brillo=.7,tapado=True)
# ------------------------------------------------------------------ polilla de la luna
def f_selenyx():
    ficha('selenyx',{**FLACO,'upperleg':(1.08,.95),'lowerleg':(1.1,.95),'neck':(.8,1.1)},HOMBRE,2.02,'middleage_caucasian_male','ice',{},marca=.2,luzpiel=.95)
    s=Sastre('selenyx');T=s.T;pl=T('pelaje','#c8b498','#94806a','#f0e4cc',esc=.085,rel=.6);cr=T('fieltro','#d0bc98','#a08a68','#6c4c34',esc=.05,rel=.5);ma=T('fieltro','#8c6448','#5c3e2c','#d8c8a4',esc=.05,rel=.5);mo=T('fieltro','#7c4458','#4c2434','#d0b48c',esc=.05,rel=.5);ne=T('fieltro','#2c2024','#140e10',esc=.05);pt=T('hierro','#b8bcc8','#6c7080');li=T('lino','#b0a4b8','#7c7088','#e8e0d0');az=T('lino','#4c4870','#2c2a48','#c8c4d8');c=s.c;rg=s.rg
    pelo_cuerpo(s,pl,cuerpo(s),2400,.010);s.faldon(az,s.rod-.20,.14,13,.020,.030,rasga=.10,tris=620,n=130);s.faldon(li,s.rod+.10,.13,9,.014,.046,rasga=.16,tris=460);s.cinto(pt,pt,.055,.058);p=s.cuelga(0,-.10,.10);s.luz(anillos([[p+[r*np.sin(a)-.018*(r>.02)*0,r*np.cos(a),z] for a in np.linspace(0,2*pi,22,endpoint=False)] for r,z in((.001,.012),(.03,.010),(.040,.0))]),'Pelvis_Chassis','#e8f0ff',.9)
    cabeza(s,'selenyx',pl,1.42,None,'#e878d0',False,2400,fuerza=.55);P=s.P;antenas(s,cr,[(.22,.78,.30),(.60,1.35,.50),(1.10,1.85,.45),(1.60,2.05,.20)],[.05,.045,.035,.015],.34)
    s.tonos('#a8947c','#fff4e0',50);s.pelambre(s.hombros(.22),760,(.12,.24),('#a08c74','#fff6e4'),off=.03,baja=.9);s.pelambre(s.tr&(s.V[:,2]>.03)&(s.y>c.hombro-.24)&(s.y<c.cuello),420,(.12,.22),off=.03,baja=1.1);s.pelambre(s.br&(s.tb>1.45)&(s.tb<1.8),140,(.06,.10),off=.02,baja=1.);s.pelambre(c.pi&(s.y<s.rod-.02)&(s.y>s.pie+.03),160,(.06,.10),off=.014,baja=1.)
    # alas: dos pares con ojos falsos
    up=[(.0,.02),(.30,.38),(.72,.78),(1.12,.98),(1.28,.92),(1.20,.50),(1.02,.08),(.62,-.10),(.20,-.12)];lo=[(.02,-.02),(.45,-.06),(.86,-.22),(.96,-.55),(.84,-.95),(.62,-1.10),(.40,-.80),(.14,-.36)]
    for k in(1,-1):
        b1=lambda r,h:((np.abs(r-.72)<.045)|(r>.95)|((r<.70)&(np.abs(np.sin(h*4.5))<.09)))*1.;W,f1,c1=ala_insecto(s,'alaS',k,cr,up,z=-.14,comba=.05,borde=b1,esc=1.10,tris=420);W,f2,c2=ala_insecto(s,'alaI',k,mo,lo,z=-.14,off=(0,0,-.03),comba=.05,borde=b1,esc=1.10,tris=380);q='LR'[k<0]
        esc_=[(f1,(.86,.52),.135),(f2,(.62,-.55),.115),(f1,(.42,.16),.060)];G={0:[],1:[],2:[]}
        for f_,p_,r_ in esc_:
            for j,(rr,dz) in enumerate(((1.,.006),(.78,.010),(.52,.014))):
                for sg in(1,-1):
                    g=anillos([[np.array(f_((p_[0]+r_*rr*e*np.cos(a),p_[1]+r_*rr*e*np.sin(a)*1.05),dz*sg)) for a in np.linspace(0,2*pi,26,endpoint=False)] for e in(.02,1)]);n=np.cross(g[0][27]-g[0][1],g[0][2]-g[0][1]);G[j].append(g if n[2]*sg>0 else gira(g))
        for j,m in((0,ne),(1,T('fieltro','#d0a848','#a07c2c',esc=.05)),(2,ne)):s.pieza('ojo%d%s'%(j,q),une(*G[j]),m,W,60*len(G[j]))
        # brillo de los ojos falsos
        for f_,p_,r_ in esc_[:2]:
            for sg in(1,-1):g=anillos([[np.array(f_((p_[0]-.01+r_*.30*e*np.cos(a),p_[1]+.01+r_*.30*e*np.sin(a)),.018*sg)) for a in np.linspace(0,2*pi,16,endpoint=False)] for e in(.02,1)]);n=np.cross(g[0][17]-g[0][1],g[0][2]-g[0][1]);s.luces.append(_luz_w(g if n[2]*sg>0 else gira(g),W,'#f0a0e0',.8))
    s.hombreras(pt,None,2,'LR',.98,tris=300);s.brazales(pt,None,1.25,1.7,.018);baculo(s,pt,pt,'#e8d0ff',-.95,.86,4);p,d,f,l=s.eje('R');s.pieza('luna',tubo([p+d*(.98+.16*np.cos(a))+f*.16*np.sin(a) for a in np.linspace(.7,2*pi-.7,28)],.022*np.sin(np.linspace(.12,pi-.12,28))+.002,8,plano=.6,arr=l),pt,s.el('R'),260)
    ga=T('hueso','#5c4838');dedos_garra(s,ga,1.3);garras_pie(s,ga);s.rostro(None,**LIMPIO);s.pinturas=[(manchas(33,29,.5,.4),'#8c7860')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#b8a088'),.9,1.2,tris=2600,brillo=.4,tapado=True)
def _luz_w(g,W,color,fuerza):
    V_=[];N_=[];I=[]
    for q in g[1]:P_=np.asarray(g[0])[q];nn=np.cross(P_[1]-P_[0],P_[2]-P_[0]);nn=nn/(np.linalg.norm(nn)+1e-12);b_=len(V_);V_+=list(P_);N_+=[nn]*len(q);I+=[[b_,b_+k,b_+k+1] for k in range(1,len(q)-1)]
    V_=np.array(V_);j,w=cuatro(W(V_));return dict(V=V_,N=np.array(N_),UV=np.zeros((len(V_),2)),J=j,W=w,I=np.array(I)),color,fuerza
# ------------------------------------------------------------------ simio de cuatro brazos
def f_rakshan():
    ficha('rakshan',{**BESTIA,'upperarm':(1.25,1.95),'lowerarm':(1.35,1.9),'wrist':(1.75,1.75)},MACHO,2.28,'middleage_caucasian_male','brown',{**TORSO},marca=.4,luzpiel=.28)
    s=Sastre('rakshan');T=s.T;pl=T('pelaje','#6c2c18','#3c160c','#2c1c18',esc=.085,rel=.6);or_=T('hierro','#c89438','#7c561c');az=T('lana','#c06c1c','#7c4010','#e0b850');cu=T('cuero','#3c2014','#1c0e08');di=T('hueso','#e4d8bc','#a08c68');ro=T('laca','#a82c1c','#64140c');c=s.c;rg=s.rg;Tm='Torso_Main'
    pelo_cuerpo(s,pl,cuerpo(s),2800);s.faldon(az,s.rod+.04,.12,11,.016,.034,rasga=.18,tris=560);s.faldon(cu,s.rod-.02,.08,1,.004,.052,angs=(-.30,.30),tris=170,n=40);s.cinto(or_,or_,.11,.052);bt=tronco(s)
    cara=lambda V:np.clip((V[:,2]-.42)*6,0,1)*np.clip((.62-np.hypot(V[:,0]*.9,V[:,1]+.05))*7+1,0,1);cabeza(s,'rakshan',pl,1.44,cara,'#ffc83c','r',3200,fuerza=.6);P=s.P
    dientes(s,[(.34,-.62,1.04,1.6),(.20,-.62,1.12,.7),(.07,-.62,1.16,.7)],di,.17,.065,s.rig(s.H),-1);dientes(s,[(.42,-.66,1.0,1.7),(.26,-.66,1.10,.7),(.10,-.66,1.14,.7)],di,.17,.065,s.rig(MAND))
    s.pieza('diadema',tubo([P(.90*np.sin(h),.66,-.12+.94*np.cos(h)) for h in np.linspace(0,2*pi,36,endpoint=False)],.020,8,True),or_,s.rig(s.H),220);s.pieza('gema',bola(P(0,.68,.86),[.032,.038,.020],12,8),ro,s.rig(s.H),90);collar(s,(or_,ro,or_),bt,.135,.036)
    G=brazos_extra(s,pl)
    for q in'LR':
        a,b,e=G[q];anillo(e+(b-e)*.20,e-b,.078,.020,or_,s,s.rig(Tm),'pul2'+q);anillo(e+(b-e)*.36,e-b,.084,.020,or_,s,s.rig(Tm),'pul3'+q);x=s.c.brazo[q];s.aro(*x[:2],.55,'Arm_Or_Foreleg_'+q,'braz'+q,or_,.030,.018,170)
    s.brazales(or_,ro,1.35,1.88,.026);s.hombreras(or_,cu,3,'L',1.20,tris=420);picos(s,di,'L',1.24,2,.16)
    s.tonos('#2c0e08','#a04c28',60);s.pelambre(s.hombros(.24),560,(.10,.19),('#2c0e08','#a04c28'));s.pelambre(s.br&(s.tb>.3)&(s.tb<1.3),340,(.08,.15),off=.02,baja=1.3);s.pelambre(c.pi&(s.y<s.rod+.05)&(s.y>s.pie+.05),260,(.07,.13),off=.016,baja=1.2)
    for i in range(34):h=rg.uniform(-1.9,1.9);b=s.P(.9*np.sin(h),rg.uniform(-.6,.1),-.25-.62*abs(np.cos(h*.6)));w=np.zeros(13);w[n_(s.H)]=1;s.ca.carta(np.array([b,b+[np.sin(h)*.06,-.05,-.03],b+[np.sin(h)*.09,-.15,-.04]]),np.array([np.cos(h),0,-np.sin(h)]),[.045,.05,.04],s._m('p'),w,b-[0,0,.1])
    p,d,f,l=s.eje('R');s.loft('R',[(-.30,.024,.024),(0,.022,.022),(.45,.030,.030),(.70,.030,.030)],T('madera','#4c2c18'),140);s.pieza('gada',une(bola(p+d*.86,[.145]*3,22,14),*[tubo([p+d*(.86+.145*np.cos(t))+.148*np.sin(t)*(np.cos(a)*f+np.sin(a)*l) for t in np.linspace(.15,pi-.15,14)],.012,6) for a in np.linspace(0,2*pi,8,endpoint=False)],tubo([p+d*1.0,p+d*1.12],[.030,.002],8,arr=f)),or_,s.el('R'),560);[anillo(p+d*t,d,.036,.014,or_,s,s.el('R'),'an%d'%i,90) for i,t in enumerate((.66,.72))]
    ga=T('hueso','#1c1210');garras_pie(s,ga);s.rostro(None,**LIMPIO);s.pinturas=[(manchas(33,29,.5,.4),'#140c0a')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#3c2620'),.94,1.4,tris=2800,brillo=.4,tapado=True)
# ------------------------------------------------------------------ murciélago
def f_strigor():
    ficha('strigor',{**ATLETA,'lowerarm':(1.45,1.35),'neck':(.7,1.4),'upperleg':(.85,1.15),'lowerleg':(.85,1.2)},MACHO,2.10,'middleage_caucasian_male','brown',{**TORSO},marca=.7,luzpiel=.40)
    s=Sastre('strigor');T=s.T;pl=T('pelaje','#4c3026','#281812','#7c5040',esc=.085,rel=.6);me=T('cuero','#5c302a','#341814',esc=.2,rug=.6);hu=T('cuero','#3c221c','#20100c',esc=.2);cu=T('cuero','#33201a','#180e0a');ro=T('lana','#64141c','#380a10','#a8804c');hi=T('hierro','#74685c','#3c342e');di=T('hueso','#ece0c8','#a8946c');c=s.c;rg=s.rg
    pelo_cuerpo(s,pl,(s.tr&(s.y>s.cin-.06))|(s.br&(s.tb<1.8)),1900);s.pantalon(cu,s.rod-.18,.020,460);s.faldon(ro,s.rod-.02,.12,9,.018,.026,rasga=.36,sobre=(s.pan,),tris=540,n=130);s.cinto(cu,hi,.09,.050);bt=tronco(s);[s.tahali(cu,k,.032,bt) for k in(1,-1)];s.brazales(cu,hi,1.3,1.88,.018);s.vendas(cu,t0=.45,t1=.92,vueltas=5,tris=130)
    ho=lambda V:np.clip((V[:,2]-.95)*6,0,1)+np.clip((V[:,1]-1.0)*5,0,1)*np.clip((V[:,2]+.12)*20,0,1);cabeza(s,'strigor',pl,1.42,ho,'#ff3c28',False,3200,fuerza=1.);P=s.P
    dientes(s,[(.12,-.42,1.20,2.2),(.24,-.42,1.02,1.),(.30,-.42,.82,.8)],di,.17,.05,s.rig(s.H),-1);dientes(s,[(.10,-.60,1.10,1.4),(.20,-.58,.95,.9)],di,.15,.045,s.rig(MAND));s.pieza('boca',bola(P(0,-.50,.72),np.array([.26,.10,.36])*s.U,14,7),T('goma','#8c2c30','#4c1014'),s.rig(MAND),90)
    s.alas(hu,me,1.42);s.tonos('#1c0e0a','#8c5c44',60);s.pelambre(s.hombros(.24),760,(.10,.21),('#1c0e0a','#94644a'));s.pelambre(s.tr&(s.V[:,2]>.05)&(s.y>c.hombro-.20)&(np.abs(s.V[:,0])<.16),200,(.09,.15),off=.025,baja=1.1)
    s.craneo(s.cuelga(.0,-.02,.09),.052,di,s.rig('Pelvis_Chassis'),tris=190);L=cuentas(s,cu,11,.010,.22,1.3,.045,None,3,20);s.pieza('dientecitos',une(*[tubo([p,p+[0,-.065,.012]],[.015,.001],6,arr=(0,0,1)) for p in L]),di,c.pesa,180)
    ga=T('hueso','#1c1210');dedos_garra(s,ga,2.1);garras_pie(s,ga);s.rostro(None,**LIMPIO);s.pinturas=[(manchas(33,29,.5,.5),'#1c0e0a')];s.ve(False,False,(1.65,2.4),None,(-1,s.rod));s.fin(srgb('#4c3028'),.92,1.4,tris=3000,brillo=.35,tapado=True)
# ------------------------------------------------------------------ perezoso colosal
def f_megath():
    ficha('megath',{**GORDO,'upperarm':(1.3,1.9),'lowerarm':(1.5,1.85),'wrist':(1.7,1.7),'neck':(.7,1.8)},PANZA,2.44,'middleage_caucasian_male','brown',{**TORSO},marca=.3,luzpiel=.40)
    s=Sastre('megath');T=s.T;pl=T('pelaje','#8c6440','#5c3e26','#d8c4a0',esc=.10,rel=.6);os=T('pelaje','#33241a','#1c130d',esc=.085);cu=T('cuero','#4c3422','#281a10');bu=T('burda','#7c6c44','#4c4028');so=T('burda','#8a7648');ho=T('cuero','#5c7830','#384c1c',esc=.05);ga=T('hueso','#dcccA0'.lower(),'#8c7850');c=s.c;rg=s.rg
    pelo_cuerpo(s,pl,cuerpo(s),3000,.014);s.faldon(cu,s.rod+.06,.13,8,.016,.050,rasga=.22,tris=520);s.faldon(bu,s.rod+.22,.13,7,.014,.066,rasga=.24,tris=360);soga_cinto(s,so)
    mz=lambda V:np.clip((V[:,2]-.55)*4,0,1)*np.clip((V[:,1]+.75)*4,0,1);cabeza(s,'megath',pl,1.36,mz,'#ffd05c','r',3000,fuerza=.35);P=s.P;s.pieza('trufa',bola(P(0,.02,1.45),np.array([.22,.13,.10])*s.U,14,8),T('goma','#241a16','#0c0806',rug=.3),s.rig(s.H),110)
    s.pieza('antifaz',une(*[_parche(s,k) for k in(1,-1)]),os,s.rig(s.H),260)
    s.tonos('#3c2816','#b88c5c',60);s.pelambre(s.hombros(.28),820,(.16,.30),('#3c2816','#c09868'));s.pelambre(s.br&(s.tb>.3)&(s.tb<1.75),460,(.13,.24),off=.022,baja=1.5);s.pelambre(s.tr&(s.V[:,2]>.05)&(s.y>s.cin+.06)&(s.y<c.hombro),260,(.10,.18),off=.022,baja=1.2);s.pelambre(c.pi&(s.y<s.rod+.06)&(s.y>s.pie+.05),340,(.10,.17),off=.02,baja=1.3)
    # musgo que le crece en el lomo
    s.pelambre(s.hombros(.20)&(c.N[:,1]>.35),200,(.06,.12),('#34461c','#8ca04c'),off=.055,baja=.7,pre='v',an=.05,y=0) if 0 else None
    G=[];V=s.V;ix=rg.choice(np.where(s.hombros(.16)&(c.N[:,1]>.25))[0],34,False)
    for i in ix:G.append(hoja_(V[i]+c.N[i]*.05,c.N[i]*.5+rg.normal(0,.6,3),rg.uniform(.07,.12),.028,c.N[i],.08))
    s.pieza('hojarasca',une(*G),ho,c.pesa,13*34);setas(s,[(np.array([k*x,c.hombro+.03,-.02]),h) for k,x,h in((1,.26,.07),(1,.33,.05),(-1,.30,.06))],s.rig('Torso_Main'),T('hueso','#c8b890'),T('goma','#b06c30','#6c3c14'),1.5)
    # garras de guadaña
    for q in'LR':
        p,d,f,l=s.eje(q);a,b,e=c.brazo[q];ax=(e-b)/np.linalg.norm(e-b);lat=np.cross(ax,[0,0,1.]);lat/=np.linalg.norm(lat);G=[]
        for j in(-1,0,1):o=p+np.array([0,0,1.])*j*.050;L=[o-ax*.03,o+ax*.12+lat*.035,o+ax*.27+lat*.035,o+ax*.42-lat*.015*(1 if q=='L' else 1)];G.append(tubo(L,[.030,.027,.018,.001],8,plano=.7))
        s.pieza('zarpa'+q,une(*G),ga,s.el(q),260);s.vendas(bu,'Elbow_Joint_',.60,.92,4,100) if q=='L' else None
    s.tahali(cu,1,.040,_sobre(s));s.craneo(s.cuelga(.55,-.05,.13),.056,ga,s.rig('Pelvis_Chassis'),tris=180);s.pieza('zurron',bola(s.cuelga(-.85,-.14,.14),[.10,.11,.07],14,9),cu,s.rig('Pelvis_Chassis'),150)
    garras_pie(s,ga);s.rostro(None,**LIMPIO);s.pinturas=[(manchas(33,29,.5,.4),'#2c1c12')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#5c4028'),.92,1.3,tris=2800,brillo=.3,tapado=True)
def _sobre(s,e=.05):return BVHTree.FromPolygons([Vector(x) for x in s.V+s.c.N[:len(s.V)]*e],[list(map(int,f)) for f in s.c.F if s.tr[f].all()])
def _parche(s,k):
    """Mancha oscura alrededor del ojo, pegada a la cabeza."""
    b=BVHTree.FromPolygons([Vector(x) for x in verts(s.pr[[o.name.startswith('cabeza') for o,_,_ in s.pr].index(True)][0])],[list(p.vertices) for p in s.pr[[o.name.startswith('cabeza') for o,_,_ in s.pr].index(True)][0].data.polygons]);L=[]
    for r in(.40,.7,1.):
        R=[]
        for a in np.linspace(0,2*pi,22,endpoint=False):x,y=k*(.46+r*.27*np.cos(a)+.10*r*np.cos(a)*(np.cos(a)>0)),.14+r*(.20*np.sin(a))-.10*r*max(0,np.cos(a));q=P0=s.P(x,y,3.);h=b.ray_cast(Vector(q),Vector((0,0,-1)));R.append(np.array(h[0])+[0,0,.006] if h[0] is not None else s.P(x,y,.5))
        L.append(R)
    g=anillos(L);n=np.cross(g[0][22]-g[0][0],g[0][1]-g[0][0]);return g if n[2]>0 else gira(g)
# ------------------------------------------------------------------ planta carnívora
def f_dionae():
    ficha('dionae',{**ATLETA,'neck':(.8,1.2),'upperleg':(.85,1.2),'lowerleg':(.85,1.2)},HOMBRE,2.20,'middleage_caucasian_male','brown',{},marca=.2,luzpiel=.55)
    s=Sastre('dionae');T=s.T;ta=T('cuero','#4c8430','#2c581c','#1c3c10',esc=.2,rel=.35,rug=.36);tr=T('cuero','#5c9434','#38681e','#b02c44',esc=.2,rel=.3,rug=.30);h1=T('cuero','#5c8c2c','#34581a','#a8b04c',esc=.06,rel=.4);h2=T('cuero','#88a03c','#54701f',esc=.06);es=T('hueso','#e0dca8','#9c9c58');ro=T('goma','#b8304c','#6c1428',rug=.26);ra=T('madera','#5c4a2c','#33281a');c=s.c;rg=s.rg
    f=lambda v:(.010*np.abs(np.sin(np.arctan2(v[:,0],v[:,2])*6+v[:,1]*4)),(np.abs(np.sin(np.arctan2(v[:,0],v[:,2])*6+v[:,1]*4))<.14)*1.);relieva(s,'tallo',cuerpo(s,abajo=-1),ta,f,.008,3000);hojas_falda(s,(h1,h2,h1),n=18,L=(.46,.70),an=.105,off=.05,filas=3);lianas(s,ra,10,(.45,.85),.012);s.pieza('soga',cinturon(c,s.cin+.02,.06,.022,.060),ra,s.rig('Pelvis_Chassis'),240)
    bo=lambda V:np.clip((np.hypot(V[:,0]/1.02,(V[:,2]-.55)/1.05)<.97)*1.*((V[:,1]<.24)&(V[:,1]>-.42)),0,1);cabeza(s,'dionae',tr,1.44,bo,'#ffffff',False,3600);P=s.P
    A_=np.linspace(-1.35,1.35,15);G1=[];G2=[]
    for a in A_:b=np.array([1.14*np.sin(a),.14,.30+1.18*np.cos(a)]);d=np.array([np.sin(a)*.22,0,np.cos(a)*.22]);G1.append(tubo([P(*b),P(*(b+d*.9+[0,-.22,0])),P(*(b+d*.7+[0,-.52,0]))],np.array([.055,.045,.004])*s.U,6,arr=(0,0,1)))
    for a in A_[:-1]+.095:b=np.array([1.05*np.sin(a),-.14,.27+1.08*np.cos(a)]);d=np.array([np.sin(a)*.24,0,np.cos(a)*.24]);G2.append(tubo([P(*b),P(*(b+d+[0,.20,0])),P(*(b+d*.8+[0,.46,0]))],np.array([.05,.042,.004])*s.U,6,arr=(0,0,1)))
    s.pieza('puas_a',une(*G1),es,s.rig(s.H),26*15);s.pieza('puas_b',une(*G2),es,s.rig(MAND),26*14);s.pieza('lengua',tubo([P(.05,-.20,.5),P(.08,-.12,1.1),P(.12,-.32,1.55),P(.15,-.80,1.62),P(.12,-1.15,1.72)],np.array([.24,.24,.20,.15,.03])*s.U,10,plano=.35,arr=(0,0,1)),ro,s.rig(MAND),190)
    s.luz(une(*[bola(P(*p),[r]*3,8,6) for p,r in(((.50,-.02,.75),.016),((-.45,-.02,.85),.013),((.18,.0,1.05),.012),((-.12,-.02,.62),.017),((.72,.0,.35),.012))]),MAND,'#ffe05c',.9)
    s.pieza('gorguera',une(*[hoja_(P(.55*np.sin(a),-1.05,-.35+.55*np.cos(a)),[np.sin(a),-.28,np.cos(a)],.30,.085,[0,1,0],.10) for a in np.linspace(0,2*pi,11,endpoint=False)]),h1,s.rig('Torso_Main'),420)
    for q,k in(('L',1),('R',-1)):
        a,b,e=c.brazo[q];ax=(b-a)/np.linalg.norm(b-a);s.pieza('hombrera'+q,une(*[hoja_(a+ax*(-.06+.05*j)+[0,s.RB[q]*.85,z],[k*(.55+.25*j),.50-.35*j,z*7],.34-.03*j,.085,[-k*.5,1,0],.10) for j in range(3) for z in(-.05,.05)]),h2,s.rig('Arm_Or_Foreleg_'+q),280)
        _,e1,e2=s._marco(b,e);s.pieza('zarcillo'+q,une(*[tubo([b+(e-b)*t+(s.RB[q]*.78)*(np.cos(o+t*9)*e1+np.sin(o+t*9)*e2) for t in np.linspace(.05,.92,24)],.009,5) for o in(0,pi)]),ra,s.el(q),240)
        # cepos en las manos
        p,d,f_,l=s.eje(q);d=(e-b)/np.linalg.norm(e-b);n=np.array([0,0,1.])-d*d[2];n/=np.linalg.norm(n);m=np.cross(d,n);o=p+d*.04;V_=[];H_=[];D_=[]
        for sg in(1,-1):
            g=anillos([[o+d*(.13+.15*r*np.cos(a))+m*(.125*r*np.sin(a))+n*sg*(.030+.075*np.sqrt(max(0,1-r*r))+.05*r*(np.cos(a)*.5+.5)) for a in np.linspace(0,2*pi,24,endpoint=False)] for r in np.linspace(.02,1,8)]);nn=np.cross(g[0][24*3]-g[0][24*2],g[0][24*2+1]-g[0][24*2])@(n*sg);V_.append(g if nn>0 else gira(g));u=(g[0]-n*sg*.012,g[1],g[2]);H_.append(gira(u) if nn>0 else u)
            for a in np.linspace(-1.9,1.9,9):x=o+d*(.13+.15*np.cos(a))+m*(.125*np.sin(a))+n*sg*(.030+.05*(np.cos(a)*.5+.5));r_=d*np.cos(a)+m*np.sin(a);D_.append(tubo([x,x+r_*.035-n*sg*.02,x+r_*.045-n*sg*.06],[.007,.006,.001],5))
        s.pieza('cepo'+q,une(*V_),tr,s.el(q),300);s.pieza('cepod'+q,une(*H_),ro,s.el(q),220);s.pieza('cepop'+q,une(*D_),es,s.el(q),300)
        a=c.pierna[q][2];s.pieza('raiz'+q,une(*[tubo([a+[0,.12,0],a+.06*np.array([np.sin(h),-.2,np.cos(h)]),np.array([a[0]+L*.65*np.sin(h),.030,a[2]+.03+L*.65*np.cos(h)]),np.array([a[0]+L*np.sin(h),.010,a[2]+.03+L*np.cos(h)])],[.034,.034,.022,.004],7) for h,L in zip(np.linspace(0,2*pi,8,endpoint=False),rg.uniform(.15,.25,8))]),ra,s.rig('Knee_Hock_'+q),320)
    ix=rg.choice(np.where((s.br&(s.tb<1.7))|(s.tr&(s.y>s.cin+.1)&(s.V[:,2]<.02)))[0],46,False);N=c.N;V=s.V;s.pieza('espinas',une(*[tubo([V[i],V[i]+N[i]*rg.uniform(.04,.075)],[.011,.001],5) for i in ix]),es,c.pesa,460)
    s.rostro(None,**LIMPIO);s.pinturas=[(lunares(s,1.,.5,.5),'#24481a')];s.ve(False,False,(1.7,2.4),None,(-1,s.pie+.08));s.fin(srgb('#4c8430'),.95,1.,tris=2600,brillo=.5,tapado=True)
# ------------------------------------------------------------------ gorgona de jade
CARA_F={'head/head-oval':.4,'chin/chin-bones-incr':.3,'cheek/*-cheek-bones-incr':.8,'nose/nose-scale-horiz-decr':.3,'mouth/mouth-upperlip-volume-incr':.35,'mouth/mouth-lowerlip-volume-incr':.4,'eyes/*-eye-corner2-up':.6,'x:eyebrows-*-down':.7}
def serpientes(s,mat,n,L,r,ojo,vientre=None):
    """Melena de serpientes vivas."""
    rg=s.rg;G=[];E_=[];C_=[]
    I=s.raices(lambda u,x,z,N:u>.60 and z<.35 or (u>.35 and z<-.1),n)
    for j,i in enumerate(I):
        p=s.V[i];nn=s.c.N[i];l=rg.uniform(*L);d=nn*1.+np.array([0,.25,-.1]);d/=np.linalg.norm(d);u=np.cross(d,[0,1.,.2]);u/=np.linalg.norm(u);f=rg.uniform(0,6);t=np.linspace(0,1,16);Q=[p-nn*.02+d*l*x+u*.05*np.sin(x*8+f)*x**.5+np.array([0,(-.30 if j%3 else .10)*l*x*x*1.3,0]) for x in t];Q=np.array(Q);e=Q[-1]-Q[-2];e/=np.linalg.norm(e);R=np.interp(t,[0,.75,.86,.94,1],[r*1.15,r*.75,r*1.25,r*1.05,r*.35]);G.append(tubo(Q,R,8,plano=.85,arr=u));w=np.cross(e,[0,1.,0]);w/=np.linalg.norm(w)+1e-9;h=np.cross(w,e)
        E_+=[bola(Q[-2]+w*k*r*.75+h*r*.45,[r*.30]*3,6,5) for k in(1,-1)];C_.append(tubo([Q[-1]-e*.005,Q[-1]+e*.03],[.003,.0015],4,arr=(1,0,0)))
    s.pieza('serpientes',une(*G),mat,s.rig(s.H),110*len(G));s.luz(une(*E_),s.H,ojo,.9);s.pieza('lenguas',une(*C_),s.T('goma','#a02838'),s.rig(s.H),8*len(C_))
def f_esthenya():
    ficha('esthenya',GUERRERA,MUJER,2.14,'young_caucasian_female','green',CARA_F,marca=.2,luzpiel=.85)
    s=Sastre('esthenya');T=s.T;es=T('escamas','#4c8c6c','#2c5c48','#a8c89c',esc=.07,rel=.8,rug=.45,metal=0);or_=T('hierro','#d0a040','#845c20');mo=T('lino','#5c3c84','#362250','#d0a040');m2=T('lino','#7c5ca4','#4c3470');ja=T('laca','#2c9c74','#145c44',rug=.2);ma=T('madera','#4c3020');c=s.c;rg=s.rg
    s.pantalon(es,s.rod-.30,.012,420,0);s.tunica(es,manga=.10,off=.010,y1=c.cuello-.10,tris=460,arruga=0);peto(s,or_,ancho=.86,tris=1000,y0=s.cin+.10,y1=c.cuello-.06,escote=.05);bt=s.sup();s.faldon(mo,s.pie+.10,.20,15,.022,.024,sobre=(s.pan,),tris=720,angs=(.62,2*pi-.62),n=130);s.faldon(m2,s.pie+.22,.10,3,.012,.034,angs=(-.34,.34),tris=260,n=50);s.faldon(or_,s.rod+.26,.11,20,.004,.088,tris=360,sim=False);s.cinto(or_,ja,.075,.080)
    collar(s,(or_,ja,or_),bt,.090,.026);s.hombreras(or_,ja,3,'LR',1.02,tris=440);s.brazales(or_,ja,1.25,1.88,.014)
    for q in'LR':s.aro(*c.brazo[q][:2],.60,'Arm_Or_Foreleg_'+q,'ar'+q,or_,.012,.011,130)
    s.rostro('eyebrow004',('#1c3c2c','#3c6c50'),ojos='#d8ffb0',dientes=False)
    serpientes(s,es,34,(.20,.36),.021,'#ffe04c');s.pieza('tiara',une(tubo([s.domo(.30+.18*np.cos(h)*(np.cos(h)>0),h,1.0,s.cy,.014) for h in np.linspace(-1.5,1.5,30)],.009,7,arr=(0,1,0)),bola(s.domo(.50,0,1.0,s.cy,.020),[.020,.026,.012],10,7)),or_,s.rig(s.H),240)
    Q,R=cola(s,es,[(0,0,0),(0,-.12,-.22),(.06,-.55,-.50),(.22,-.88,-.78),(.52,-.96,-.95),(.78,-.95,-.80)],[.085,.075,.060,.044,.028,.004],560)
    lanza(s,ma,ja,-1.0,.95,.42,.060,.017);p,d,f,l=s.eje('R');s.pieza('sierpe',une(tubo([p+d*(.30+.60*t)+.034*(np.cos(t*16)*f+np.sin(t*16)*l) for t in np.linspace(0,1,40)],np.interp(np.linspace(0,1,40),[0,.9,1],[.005,.013,.016]),7)),or_,s.el('R'),300)
    dedos_garra(s,T('hueso','#1c3c2c'),1.1);s.pinturas=[(ESC(150,.55),'#1c4c38'),(lunares(s,1.2,.62,.45),'#a0c08c')];s.ve(True,True,(.0,2.4),(c.cuello-.24,9),(-1,s.rod-.10));s.fin(srgb('#5c9c78'),.86,1.2,tris=5200,brillo=.3)
# ------------------------------------------------------------------ naga
def f_ishara():
    ficha('ishara',GUERRERA,MUJER,2.20,'young_caucasian_female','green',{**CARA_F,'head/head-triangular':.3},marca=.2,luzpiel=.75)
    s=Sastre('ishara');T=s.T;es=T('escamas','#1c6c60','#0f3c38','#c8b884',esc=.10,rel=.9,rug=.42,metal=0,desgaste=.05);or_=T('hierro','#d0a040','#845c20');ro=T('lino','#8c2430','#541018','#d0a040');tq=T('laca','#2ca0a0','#145c60',rug=.2);c=s.c;rg=s.rg;Pv='Pelvis_Chassis'
    s.tunica(es,manga=.10,off=.010,y0=s.cin-.12,y1=c.cuello-.10,tris=460,arruga=0);peto(s,or_,ancho=.86,tris=1000,y0=s.cin+.12,y1=c.cuello-.06,escote=.05);bt=s.sup()
    # cola: baja del talle, apoya en el suelo y se enrosca
    y=s.cin+.02;R0=(c.radio(y,pi/2)+c.radio(y,-pi/2))/2+.02;h=lambda a,r,yy:np.array([r*np.sin(a),yy,-.12+r*np.cos(a)]);K=[np.array([0,y+.05,.01]),np.array([0,y-.14,.0]),np.array([0,y-.40,.02]),np.array([0,.50,.05]),np.array([.02,.28,.10]),np.array([.12,.175,.24])]+[h(a,r,yy) for a,r,yy in((.9,.42,.155),(1.7,.46,.150),(2.6,.48,.145),(3.5,.50,.135),(4.4,.52,.125),(5.2,.55,.115),(5.9,.62,.100),(6.5,.74,.080),(6.9,.92,.055),(7.15,1.08,.030))]
    K=np.array(K);tt=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))];tt/=tt[-1];t=np.linspace(0,1,120);Q=np.stack([np.interp(t,tt,K[:,i]) for i in range(3)],1)
    for _ in range(14):Q[1:-1]=.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    R=np.interp(t,[0,.05,.12,.25,.45,.75,.92,1],[R0*.98,R0*1.10,R0*1.12,R0*1.0,.150,.115,.060,.006]);Q[:,1]=np.maximum(Q[:,1],R*.96)
    # cuerpo con marco sin torsión para que el vientre quede siempre delante o debajo
    Ta=np.gradient(Q,axis=0);Ta/=np.linalg.norm(Ta,axis=1)[:,None];n=np.array([0,0,1.]);L=[];hs=np.linspace(0,2*pi,30,endpoint=False);w=np.interp(t,[0,.10],[.84,1.])
    for q_,ta,r_,w_ in zip(Q,Ta,R,w):n=n-ta*(n@ta);n/=np.linalg.norm(n);m=np.cross(ta,n);L.append([q_+r_*(np.cos(a)*n*w_+np.sin(a)*m) for a in hs])
    g=anillos(L);nn=np.cross(g[0][30*20]-g[0][30*19],g[0][30*19+1]-g[0][30*19])@(g[0][30*19]-Q[19]);o=s.pieza('cola',g if nn>0 else gira(g),es,s.rig(Pv),2600,1.6);a=np.tile(hs,120);s_=np.repeat(np.arange(120),30);bordea(o,((np.cos(a)>.42))*(.75+.25*(s_%2))*1.)
    G=[]
    for i in range(6,118,3):n_a=L[i];r_=R[i];G.append(tubo([n_a[j]+(n_a[j]-Q[i])*.02 for j in(-5,-4,-3,-2,-1,0,1,2,3,4,5)],[.003]+[.0085*min(1,r_/.1)]*9+[.003],5))
    s.pieza('vientre',une(*G),T('hueso','#c8b884','#8c7c50',esc=.2,rel=.2),s.rig(Pv),1100)
    s.faldon(ro,s.cin-.42,.11,9,.016,.062,angs=(.55,2*pi-.55),rasga=.10,tris=420,n=110,sim=False);s.faldon(or_,s.cin-.18,.09,20,.004,.082,tris=340,sim=False);s.cinto(or_,tq,.085,.074)
    collar(s,(or_,tq,or_,ro),bt,.090,.028);s.hombreras(or_,tq,2,'LR',1.0,tris=360);s.brazales(or_,tq,1.2,1.88,.014)
    for q in'LR':s.aro(*c.brazo[q][:2],.58,'Arm_Or_Foreleg_'+q,'ar'+q,or_,.012,.012,130);s.aro(*c.brazo[q][:2],.70,'Arm_Or_Foreleg_'+q,'as'+q,or_,.012,.010,130)
    s.rostro('eyebrow004',('#0c2c28','#2c5c50'),ojos='#ffe08c',dientes=False)
    # corona de rayos y melena trenzada
    s.tonos('#04201c','#2c7468',60);s.melena((.34,.52),220,.05,.97,.45,copa=130,caida=.7,fuera=.25,onda=.10,cae=.02);s.pieza('corona',une(tubo([s.domo(.62,h_,1.03,s.cy,.022) for h_ in np.linspace(0,2*pi,40,endpoint=False)],.013,8,True),*[tubo([s.domo(.62,h_,1.03,s.cy,.020),s.domo(.62,h_,1.03,s.cy,.020)+np.array([np.sin(h_)*.35,1.,np.cos(h_)*.25])*l_] ,[.013,.001],6,arr=(0,0,1)) for h_,l_ in zip(np.linspace(-1.5,1.5,9),(.08,.11,.14,.17,.20,.17,.14,.11,.08))]),or_,s.rig(s.H),460);s.luz(bola(s.domo(.62,0,1.03,s.cy,.034),[.016,.021,.010],10,7),s.H,'#4cf0e0',.9)
    baculo(s,or_,or_,'#5cf0e0',-.95,.86,5);dedos_garra(s,T('hueso','#0f3c38'),1.2)
    s.pinturas=[(ESC(140,.55),'#0c3c36'),(lunares(s,1.1,.62,.4),'#6cb0a0')];s.ve(True,True,(.0,2.4),(c.cuello-.24,9));s.fin(srgb('#34887c'),.86,1.2,tris=4600,brillo=.3)
# ------------------------------------------------------------------ arpía
def f_celaeno():
    ficha('celaeno',{**GUERRERA,'lowerarm':(1.25,1.1),'wrist':(1.4,1.3)},MUJER,2.02,'middleage_caucasian_female','brown',{**CARA_F,'nose/nose-hump-incr':.7,'nose/nose-point-down':.5,'cheek/*-cheek-inner-decr':.7,'ears/*-ear-shape-pointed':1.,'x:mouth-open':.25},marca=.5,luzpiel=.95)
    s=Sastre('celaeno');T=s.T;p1=T('cuero','#4c3422','#2a1c12',esc=.04,rel=.5);p2=T('cuero','#8c6438','#5c3e20',esc=.04,rel=.5);p3=T('cuero','#c8a468','#8c6c3c',esc=.04,rel=.5);or_=T('hierro','#c09038','#74521c');cu=T('cuero','#4c2e1c','#28170e');pa=T('escamas','#c08c3c','#7c561f',esc=.05,rel=.7,metal=0,rug=.6);ga=T('hueso','#241a12');ma=T('madera','#4c3422');c=s.c;rg=s.rg
    s.tunica(cu,manga=.12,off=.012,y1=c.cuello-.08,tris=480,arruga=0);s.coraza(cu,.026,ancho=.84,tris=640,y0=s.cin+.02,y1=c.cuello-.06,escote=.05);bt=s.sup();s.pantalon(cu,s.rod-.06,.014,420);hojas_falda(s,(p1,p2,p3),n=22,L=(.34,.52),an=.050,off=.045,filas=3);s.cinto(cu,or_,.07,.055);s.tahali(cu,1,.026,bt);s.brazales(or_,cu,1.25,1.88,.014)
    G={0:[],1:[],2:[]};V=s.V;N=c.N;q=np.where(s.hombros(.10)&~((V[:,2]>.03)&(np.abs(V[:,0])<.12)))[0]
    for j,i in enumerate(rg.choice(q,120)):o=np.sign(V[i,0])*min(1,abs(V[i,0])*4);G[j%3].append(hoja_(V[i]+N[i]*(.028+.006*(j%3)),np.array([o*.8,-.75,V[i,2]*3])+N[i]*.25,rg.uniform(.12,.20),.030,N[i],.10))
    for j in G:s.pieza('plumas%d'%j,une(*G[j]),(p1,p2,p3)[j],c.pesa,24*len(G[j]))
    s.alas=None;alas_pluma(s,(p2,p1,p3),1.42);pata_ave(s,pa,ga)
    s.rostro('eyebrow010',('#2c1c10','#6c4c2c'),ojos='#ffd870')
    s.tonos('#22140c','#94683c',60);s.melena((.24,.40),220,.05,.97,.45,copa=150,caida=.35,fuera=.6,onda=.14,cae=.02);G=[]
    for i,h in enumerate(np.linspace(-2.4,2.4,19)):b=s.domo(.70+.35*np.cos(h),h,1.0,s.cy,.0);G.append(hoja_(b,[np.sin(h)*.6,1.,-.75],rg.uniform(.16,.26),.028,[np.sin(h),.2,np.cos(h)],.10))
    s.pieza('penacho',une(*G[::2]),p1,s.rig(s.H),260);s.pieza('penacho2',une(*G[1::2]),p3,s.rig(s.H),240)
    lanza(s,ma,or_,-.90,.90,.36,.050);p,d,f,l=s.eje('R');s.pieza('flecos',une(*[hoja_(p+d*.86+n*.02,-d+n*.35,.18,.024,n,.12) for a in np.linspace(0,2*pi,8,endpoint=False) for n in[np.cos(a)*f+np.sin(a)*l]]),p3,s.el('R'),190)
    dedos_garra(s,ga,1.7);s.pinturas=[(manchas(33,29,.6,.35),'#6c4c34')];s.ve(True,True,(.0,2.4),(c.cuello-.20,9));s.fin(srgb('#b08c6c'),.45,1.2,tris=4600,brillo=.25)
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
