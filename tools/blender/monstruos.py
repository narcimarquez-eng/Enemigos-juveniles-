# Monstruos vestidos: cabezas esculpidas sobre la base humana, con la misma sastrería que fichas.py.
from fichas import *
ec=lambda s:s.oj[0]
def cf(s,x,y,e=0.):
    """Punto de la cara visto de frente; x,y en unidades de ojo."""
    u=ec(s);r=s.c.b.ray_cast(Vector((x*u,s.oj[1]+y*u,3)),Vector((0,0,-1)));return np.array([x*u,s.oj[1]+y*u,(r[0][2] if r[0] is not None else s.zf)+e*u])
MAND='Articulated_Lower_Jaw'
def colmillos(s,mat,x=.95,y=-2.75,L=1.5,r=.27,abre=.25,baja=False,n=60):
    u=ec(s);k_=-1 if baja else 1;G_=[]
    for k in(1,-1):p=cf(s,k*x,y,-.25);G_.append(tubo([p,p+[k*abre*.5*u,k_*L*.35*u,.32*u],p+[k*abre*u,k_*L*.7*u,.38*u],p+[k*abre*.9*u,k_*L*u,.22*u]],[r*u,r*.85*u,r*.55*u,.02*u],9,arr=(0,0,1)))
    s.pieza('colmillos',une(*G_),mat,s.rig(s.H if baja else MAND),n)
def cuernos(s,mat,puntos,radios,nom='cuernos',tris=260,par=True,anillado=0):
    """puntos en unidades de ojo, con origen entre los ojos."""
    u=ec(s);t=np.linspace(0,1,len(puntos));T_=np.linspace(0,1,28);Q=np.array(puntos,float);Q=np.stack([np.interp(T_,t,Q[:,k]) for k in range(3)],1);kr=np.ones(5)/5;Q=np.stack([np.convolve(np.pad(Q[:,k],2,'edge'),kr,'valid') for k in range(3)],1);R=np.interp(T_,np.linspace(0,1,len(radios)),radios)*(1+anillado*np.sin(T_*70))
    o=np.array([0,s.oj[1],s.oj[2]]);s.pieza(nom,une(*[tubo(o+Q*[k,1,1]*u,R*u,10,arr=(0,0,1)) for k in((1,-1) if par else (1,))]),mat,s.rig(s.H),tris)
def hoja_(p,d,L,w,n,g=.10):
    d=np.array(d,float);d/=np.linalg.norm(d);n=np.array(n,float);n-=d*(n@d);n/=np.linalg.norm(n);t=np.array([0,.2,.45,.7,.9,1]);return tubo([np.array(p)+d*L*x+n*L*.12*np.sin(pi*x) for x in t],w*np.array([.12,.75,1,.8,.35,.03]),6,plano=g,arr=n)
def cuentas(s,mat,n=17,r=.03,baja=.16,hasta=1.9,sep=.036,mat2=None,cada=3,tris=44):
    nz=s.c.J('neck01');G1=[];G2=[];L=[]
    for h in np.linspace(-hasta,hasta,n):
        y=s.c.cuello+.0-baja*max(0,np.cos(h*.8))**1.5;q=np.array([np.sin(h),0,np.cos(h)]);a=s.c.b.ray_cast(Vector(np.array([0,y,nz[2]])+q),Vector(-q));L.append(np.array([0,y,nz[2]])+q*(min(1-(a[3] or .85),.27)+sep))
    for i,p in enumerate(L):(G2 if mat2 and i%cada==1 else G1).append(bola(p,[r]*3,10,7))
    s.pieza('cuentas',une(*G1),mat,s.c.pesa,tris*len(G1))
    if G2:s.pieza('cuentas2',une(*G2),mat2,s.c.pesa,tris*len(G2))
    s.pieza('hilo',tubo(L,.006,5),mat,s.c.pesa,70);return L
def pelliza(s,mat,baja=.17,sep=.026,q=None,tris=420):
    """Piel curtida sobre los hombros; debajo del pelo para que no se vea la espalda entre mechones."""
    q=s.hombros(baja) if q is None else q;o=s.concha('pelliza%d'%len(s.pr),q,sep,mat,5);s.pon(o,s.c.pesa,tris);return o
def orco(b,morro=1.):
    """Mandíbula de ogro: ancha, adelantada y con ceño."""
    b.escala((0,-3.0,-.4),(2.6,1.3,2.2),(1.28,1.05,1.10)).mueve((0,-3.0,.8),(1.5,.8,1.),(0,.05,.42*morro)).mueve((.95,.85,.5),(.9,.45,.8),(0,-.18,.42)).mueve((0,-1.25,1.),(.75,.55,.7),(0,.12,.05)).escala((0,-1.2,.9),(.95,.6,.8),(1.55,1.05,1.05))
ORCO={**MED,**DURO,'mouth/mouth-scale-horiz-incr':.8,'mouth/mouth-lowerlip-volume-incr':.5,'nose/nose-flaring-incr':1.,'nose/nose-nostrils-width-incr':.6,'mouth/mouth-laugh-lines-in':.8,'eyes/*-eye-bag-incr':.6}
def manchas(f=33,g=29,u=.7,k=.5):return lambda Q:np.clip(np.sin(Q[:,0]*f+Q[:,1]*25)*np.sin(Q[:,1]*g+Q[:,2]*f)*1.8-u,0,1)*k
def delantal(s,mat,sep=.02):
    V=s.V;q=s.tr&(s.y>s.cin-.02)&(s.y<s.c.cuello-.17)&(V[:,2]>-.02);o=s.concha('delantal',q,sep,mat,9);s.pon(o,s.c.pesa,460);s.cor=o
    va=verts(o);nv=len(s.V);return BVHTree.FromPolygons([Vector(x) for x in np.r_[s.V,va]],[list(map(int,f)) for f in s.c.F if s.tr[f].all()]+[[nv+i for i in p.vertices] for p in o.data.polygons])
def tronco(s):return BVHTree.FromPolygons([Vector(x) for x in s.V],[list(map(int,f)) for f in s.c.F if s.tr[f].all()])
def dedos_garra(s,mat,L=.9):
    for q in'LR':
        f=lambda b:(s.h.H[s.h.b(b+'.'+q)],s.h.T[s.h.b(b+'.'+q)])
        s.pieza('garras'+q,une(*[tubo([b-(b-a)*.30,b+(b-a)*.25,b+(b-a)*L],[.011,.009,.001],6,arr=(0,0,1)) for a,b in [f('finger%d-3'%i) for i in range(2,6)]]),mat,s.el(q),90)
# ---------------------------------------------------------------- cíclope
def f_brontes():
    def esc(b):
        b.alisa((1,0,0),(1.35,1.1,2.4),400).mueve((0,.35,.6),(1.5,1.1,1.),(0,0,.10)).orejas(1.9,(.95,.30,-.2),1.15);orco(b,.8);b.mueve((0,1.55,.5),(1.6,.5,1.),(0,0,.45)).mueve((0,-1.2,1.),(.8,.7,.7),(0,.0,.35)).escala((0,2.8,-1),(3,1.5,3),(1.12,1.0,1.05))
    ficha('brontes',BESTIA,MACHO,2.42,'middleage_caucasian_male','brown',{**TORSO,**ORCO,'nose/nose-volume-incr':1.,'ears/*-ear-shape-pointed':1.},marca=.6,esculpe=esc)
    s=Sastre('brontes');T=s.T;cu=T('cuero','#4e2c18','#2c180c','#2a160c');ne=T('cuero','#241a16');hi=T('hierro','#5c5f66','#34363c');br=T('hierro','#a87c38','#6c4c1c');li=T('burda','#4c4438');ma=T('madera','#4a2e1a');hu=T('hueso','#8a7a5c','#4c4030');pi_=T('cuero','#cc7c50','#a05836',esc=.25,rel=.3,rug=.6)
    s.pantalon(li,None,.018,460);s.botas(ne,None,.15,doblez=cu);bt=delantal(s,cu);s.faldon(cu,s.rod-.14,.07,5,.012,.026,rasga=.10,angs=(-1.5,1.5),sobre=(s.pan,),tris=420,n=80);s.cinto(ne,br,.085,.042)
    for k in(1,-1):s.tahali(ne,k,.032,bt)
    s.brazales(ne,hi,1.15,1.9,.012);s.vendas(T('burda','#7a6a50'),'Arm_Or_Foreleg_',.55,.85,4,110) if 0 else None
    # ojo único: globo, párpados y pliegues de piel
    s.rostro(None,pest=False,ojos='#ffd070');u=ec(s);ce=cf(s,0,.30,-.62)+[0,0,.42*ec(s)];R=1.10*u
    for m_ in(s.ojo,s.ojo2):
        q=m_['V'][:,0]>0;m_['I']=m_['I'][q[m_['I']].all(1)];s.compacta(m_);a,b=m_['V'].min(0),m_['V'].max(0);m_['V']=(m_['V']-(a+b)/2*[1,1,0]-[0,0,b[2]])*(2*R/(b[0]-a[0]))+ce+[0,0,R]
    def parpado(a0,a1,r1,gr):
        L=[]
        for t in np.linspace(0,1,9):
            f=a0+(a1-a0)*t;L.append([ce+R*(r1+gr*t)*np.array([np.sin(h)*(.35+.65*np.cos(f*.6)),np.sin(f)*np.cos(h*.92)**.7,np.cos(f)*np.cos(h)]) for h in np.linspace(-1.5,1.5,30)])
        g=anillos(L,False);v=g[0];n=np.cross(v[30+15]-v[15],v[16]-v[15])@(v[15]-ce);return g if n>0 else gira(g)
    o=s.pieza('parpados',une(parpado(.42,1.45,1.15,.03),parpado(-.50,-1.45,1.13,.04)),pi_,s.rig(s.H),340);modif(o,'SOLIDIFY',thickness=.05*u,offset=-1);aplica(o)
    s.pieza('pliegues',une(*[tubo([ce+R*np.array([k_*np.sin(h),sg*(k_*.92)*np.cos(h),.42-.30*(k_-1)-.62*np.sin(h)**2*k_]) for h in np.linspace(-1.35,1.35,20)],gr*u*np.sin(np.linspace(.35,pi-.35,20)),7,arr=(0,0,1)) for sg,k_,gr in((1,1.22,.22),(1,1.55,.17),(-1,1.18,.17))]),pi_,s.rig(s.H),420)
    cuernos(s,hu,[(0,3.1,.3),(0,3.9,.75),(0,4.8,.85),(0,5.8,.55)],[.62,.50,.32,.03],par=False,anillado=.05,tris=170)
    s.tonos('#5a1c08','#c4581c',60);s.barba((.18,.30),170,.06,onda=.08);s.pieza('bigotera',une(*[tubo([[k*.05,s.menton-.06,s.zf+.02],[k*.05,s.menton-.10,s.zf+.04]],.030,10,arr=(1,0,0)) for k in(1,-1)]),br,s.rig(MAND),70) if 0 else None
    p,d,f,l=s.eje('R');s.asta('R',ma,-.30,.70,.024);h=p+d*.76;s.bloque('R',h,f,.125,.125,.18,hi)
    for k in(1,-1):
        s.bloque('R',h+f*k*.175,f,.145,.145,.14,hi);a=h+f*k*.248;q=[a+l*x*.108+d*y*.108 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];s.luz((np.array([z+f*k*.004 for z in q]),[[0,1,2,3] if np.cross(q[1]-q[0],q[2]-q[0])@(f*k)>0 else [3,2,1,0]],[np.zeros((4,2))]),'Elbow_Joint_R','#ff7a18',.9)
    s.bloque('R',h,f,.132,.132,.07,br,60)
    for i,h_ in enumerate((-1.0,-.8,.8,1.0)):p=s.cuelga(h_,0,.08);s.pieza('util%d'%i,une(tubo([p,p+[0,-.16,.01]],.010,6,arr=(1,0,0)),tubo([p+[-.028,-.16,.01],p+[.028,-.16,.01]],.017,6)),hi if i%2 else br,s.rig('Pelvis_Chassis'),50)
    s.ve(True,True,(0,2.4),(s.cin-.05,9));s.pinturas=[(manchas(37,31,.7,.45),'#2a1a12')];s.fin((.82,.60,.46,1),arr=.95,tris=5000,brillo=.15)
# ---------------------------------------------------------------- orco
def f_drogath():
    ficha('drogath',ATLETA,MACHO,2.26,'middleage_caucasian_male','brownlight',{**TORSO,**ORCO,'nose/nose-hump-incr':.5,'ears/*-ear-shape-pointed':1.},marca=.7,esculpe=lambda b:orco(b.orejas(2.0,(.92,.42,-.3))),emp={'L':ESCUDO,'R':[-.12,.35,.93]})
    s=Sastre('drogath');T=s.T;hi=T('hierro','#4c4f56','#2a2c31');br=T('hierro','#8a5c34','#54361c');cu=T('cuero','#46301e','#281a10');ne=T('cuero','#201814');pi_=T('pelaje','#4a3828','#2a1e14');hu=T('hueso','#cfc4a4','#948660');ma=T('madera','#3e2a1a');ro=T('lana','#5a1a14','#340e0a')
    s.pantalon(T('burda','#3c3428'),None,.018,460);s.botas(ne,None,.12,.04);s.grebas(hi,br,.02);bt0=tronco(s)
    V=s.V;o=s.concha('peto',s.tr&(s.y>s.cin-.03)&(s.y<s.c.cuello-.24),.024,cu,9);s.pon(o,s.c.pesa,520);s.cor=o;s.faldon(cu,s.rod+.02,.10,7,.012,.03,rasga=.20,sobre=(s.pan,),tris=460);s.faldon(ro,s.rod-.20,.10,3,.01,.045,rasga=.12,angs=(-.42,.42),tris=150,n=40);s.tiras(ne,hi,12,.22);s.cinto(ne,None,.085,.044);s.craneo(s.cuelga(0,.02,.09),.066,hu,s.rig('Pelvis_Chassis'),tris=240)
    s.tahali(ne,-1,.036,bt0);s.brazales(ne,hi,1.2,1.9,.012);s.hombreras(hi,br,4,'L',1.14,tris=480)
    a,b=s.c.brazo['L'][:2];ax=(b-a)/np.linalg.norm(b-a);up=np.array([.4,.9,0.]);R=(s.RB['L']+.03)*1.12;s.pieza('puas',une(*[tubo([a+ax*(-.03+.075*j)+up*R*.85+[0,0,z],a+ax*(-.03+.075*j)+up*(R+.17-.03*j)+[.03,0,z*1.9]],[.028,.001],8,arr=(0,0,1)) for j in range(3) for z in(-.055,.055)]),hu,s.rig('Arm_Or_Foreleg_L'),170)
    s.tonos('#1a130e','#5c4630',60);q=s.hombros(.16)&(V[:,0]<.05);pelliza(s,pi_,q=q);s.pelambre(q,420,(.10,.17),('#1e150e','#75593a'))
    colmillos(s,hu,.98,-2.75,1.7,.30,.30)
    # moño de guerra, pendientes y pintura
    s.cuero_pelo(lambda u,x,z:float(u>.86 and abs(x)<.45 and z<.35),.8)
    for i in s.raices(lambda u,x,z,N:(u>.88 and abs(x)<.4 and -.6<z<.3),90):x=s.V[i,0]/s.rx;s.tira(i,s.rg.uniform(.20,.32),[x*.9,1.5,-.5],.05,s._m('m'),6,.75,.4,onda=.1,cae=.02)
    p=s.domo(1.35,pi,1.02,s.cy,.02);s.pieza('anillo',tubo([p+[0,-.01,.0],p+[0,.045,-.02]],[.05,.042],12,arr=(1,0,0)),br,s.rig(s.H),60)
    i=s.h.V[:13380,0].argsort()[-1] if 0 else max(range(13380),key=lambda j:s.V[j,0] if s.cabV[j] else -9);p=s.V[i]+[-.028,-.022,0]
    for q,k in(('i',1),('d',-1)):s.pieza('aro'+q,tubo([(p+[0,-.016+.022*np.cos(a),.022*np.sin(a)])*[k,1,1] for a in np.linspace(0,2*pi,16,endpoint=False)],.0055,6,True,arr=(1,0,0)),T('hierro','#b08a3c'),s.rig(s.H),60)
    p,d,f,l=s.eje('R')
    m,h=hacha(p,d,f,1.18,.36);_,h2=hacha(p,d,-f,1.18,.24);s.pieza('mango',m,ma,s.el('R'),130);s.pieza('hoja',h,hi,s.el('R'),280,liso=False);s.pieza('hoja2',h2,hi,s.el('R'),200,liso=False);s.loft('R',[(1.18,.02,.02),(1.36,.001,.001)],hi,30)
    s.redondo(T('madera','#5c3a22','#3a2212','#1c1410'),hi,.43,lambda x,y:((np.abs(x)<.06)|(np.abs(y)<.06))*1.);s.umbo(hi,.10);ce,nr,dd,fo,cp,R=s.esc;s.pieza('pinchos',une(*[tubo([cp(R*.86,a,-.01),cp(R*.86,a,.0)+nr*.09],[.022,.001],7,arr=dd) for a in np.linspace(0,2*pi,8,endpoint=False)]),hi,s.el('L'),130)
    s.rostro('eyebrow012',('#120c08','#2e2014'),ojos='#ff9050');s.pinturas=[(manchas(31,27,.6,.5),'#1e2a14'),(lambda Q:((np.abs(np.abs(Q[:,0])-s.oj[0])<.014)&(Q[:,1]>s.oj[1]-.10)&(Q[:,1]<s.oj[1]+.13)&(Q[:,2]>s.cc[2]))*.75,'#c8c0a8')]
    s.ve(True,True,(0,2.4),(s.cin-.05,9));s.fin(srgb('#6c8448'),.72,.95,tris=4600,brillo=.3)
# ---------------------------------------------------------------- oni
def f_shuten():
    def esc(b):orco(b.orejas(1.5,(.85,.6,-.25)),.8);b.mueve((.9,.75,.6),(.7,.4,.7),(0,.02,.25))
    ficha('shuten',ATLETA,MACHO,2.36,'middleage_asian_male','brownlight',{**TORSO,**ORCO,'x:mouth-open':.25,'ears/*-ear-shape-pointed':1.,'cheek/*-cheek-bones-incr':1.},marca=.8,esculpe=esc)
    s=Sastre('shuten');T=s.T;ne=T('hierro','#2c2c32','#161619');or_=T('hierro','#b48c3a','#74561e');ti=T('pelaje','#c08434','#8a5a1e','#1c1410');so=T('burda','#cfc6ae','#988e74');hu=T('hueso','#c8b88c','#6c5a3c');neg=T('laca','#17151a');paja=T('burda','#8c7a50');ama=T('laca','#c09030')
    s.pantalon(T('lino','#3a1a18'),hasta=s.c.cadera-.13,tris=150);fa=s.faldon(ti,s.rod+.06,.12,6,.014,.02,rasga=.14,tris=620,franja=0,sobre=(s.pan,));v=verts(fa);th=np.arctan2(v[:,0],v[:,2]);w=np.sin(v[:,1]*70+2.2*np.sin(th*5)+1.3*np.sin(th*11+v[:,1]*20));bordea(fa,((w>.35)&(np.sin(th*7+np.floor(v[:,1]*11.1)*2.1)>-.45))*1.)
    # shimenawa: soga trenzada con cuerdas y papeles
    y=s.cin+.02;L=[]
    for h in np.linspace(0,2*pi,90,endpoint=False):L.append(np.array([(s.c.radio(y,h)+.062)*np.sin(h),y,(s.c.radio(y,h)+.062)*np.cos(h)]))
    L=np.array(L);n_v=np.array([[np.sin(h),0,np.cos(h)] for h in np.linspace(0,2*pi,90,endpoint=False)]);a=np.linspace(0,2*pi*13,90,endpoint=False);s.pieza('soga',une(*[tubo(L+.026*(np.cos(a+k*pi)[:,None]*n_v+np.sin(a+k*pi)[:,None]*np.array([0,1.,0])),.030,8,True) for k in(0,1)]),so,s.rig('Pelvis_Chassis'),1000)
    for i,h in enumerate((-.75,-.25,.25,.75)):
        p=s.cuelga(h,-.03,.10);q=np.array([np.sin(h),0,np.cos(h)]);la=np.array([np.cos(h),0,-np.sin(h)]);P_=[p]
        for j in range(4):P_+=[p+la*.026*(-1)**j+[0,-.045*(j+.6),0]+q*.012*j,p+la*.026*(-1)**j+[0,-.045*(j+1.2),0]+q*.012*j]
        s.pieza('papel%d'%i,correa(P_,[q]*len(P_),.020,.0025,False),T('lino','#d8d0bc'),s.rig('Pelvis_Chassis'),60)
    s.brazales(ne,or_,1.2,1.9,.016);s.vendas(T('burda','#8a7c66'),t0=.45,t1=.93,vueltas=6,tris=140);s.botas(so,paja,.0,.02,tris=260)
    cuentas(s,neg,15,.044,.20,1.75,.05,ama,4,60);dedos_garra(s,T('hueso','#2c2420'),.8);colmillos(s,hu,.95,-2.7,1.35,.25,.2)
    cuernos(s,hu,[(1.35,2.0,.0),(1.75,2.9,.45),(2.0,4.0,.55),(1.75,5.2,.25),(1.5,6.0,.0)],[.60,.52,.40,.22,.02],anillado=.05,tris=340)
    s.rostro('eyebrow012',('#a8a296','#f0ece2'),ojos='#ffe060');s.tonos('#8e8a84','#f2efe8',60);s.melena((.26,.42),220,.06,.96,.5,copa=150,caida=.35,fuera=.6,onda=.1,cae=.025,zc=.80);s.barba((.05,.10),50,.035,bigote=False)
    # kanabo
    s.loft('R',[(-.18,.024,.024),(.12,.024,.024),(.16,.040,.040),(.4,.052,.052),(.9,.082,.082),(1.12,.092,.092),(1.17,.075,.075),(1.18,.01,.01)],ne,220);p,d,f,l=s.eje('R');G_=[]
    for j,t in enumerate(np.linspace(.42,1.08,7)):
        for a in np.linspace(0,2*pi,6,endpoint=False)+j*.52:q=np.cos(a)*f+np.sin(a)*l;r=np.interp(t,[.4,1.12],[.044,.082]);G_.append(tubo([p+d*t+q*r,p+d*t+q*(r+.045)],[.017,.001],6,arr=d))
    s.pieza('puas',une(*G_),T('hierro','#8a8c92'),s.el('R'),420);s.loft('R',[(-.21,.036,.036),(-.17,.036,.036)],or_,40);s.vendas
    s.ve(True,True,(0,2.4),(s.cin-.05,9),(s.pie+.09,s.c.cadera));s.pinturas=[(manchas(33,29,.7,.45),'#2c0808')];s.fin(srgb('#a83024'),.80,1.,tris=5200,brillo=.4)
# ---------------------------------------------------------------- rey esqueleto
def calavera(s,mat,mat2):
    """Cráneo modelado con cuencas, pómulos, dientes y mandíbula articulada."""
    r=s.hh*.47;p=np.array([0,s.oj[1]+.13*r,s.cc[2]-.005]);g=bola([0,0,0],[1,1,1],84,56);v=g[0].copy();x,y,z=v.T.copy();lo=np.clip((-.05-y)/.9,0,1);fr=np.clip(z,0,1)
    v[:,0]=x*(.80-.22*lo**1.2);v[:,1]=np.where(y<0,y*(.62+.40*fr**.5),y*.92);v[:,2]=np.where(z<0,z*1.08*(1-.35*lo),z*(.98-.06*lo))
    def gs(a,b,w,h=None):h=h or w;return np.exp(-(((v[:,0]-a)/w)**2+((v[:,1]-b)/h)**2)**1.4)*(z>.05)
    X=v.copy()
    for k in(1,-1):
        X[:,2]-=.46*gs(k*.32,-.13,.215,.185);X[:,2]+=.07*gs(k*.34,.11,.26,.07)+.10*gs(k*.44,-.40,.15,.10);c=np.exp(-(((v[:,1]+.36)/.11)**2+((v[:,2]-.45)/.33)**2))*(x*k>.3);X[:,0]+=k*.13*c;c=np.exp(-(((v[:,1]-.02)/.25)**2+((v[:,2]-.42)/.22)**2))*(x*k>.4);X[:,0]-=k*.09*c
    X[:,2]-=.30*gs(0,-.43,.085,.15)+.10*gs(0,-.33,.05,.08);X[:,2]+=.07*gs(0,-.14,.07,.09)
    s.pieza('craneo',(p+r*X,g[1],g[2]),mat,s.rig(s.H),2300,1.6)
    s.pieza('cuencas',une(*[bola(p+r*np.array([k*.32,-.13,.40]),r*np.array([.165,.135,.10]),12,8) for k in(1,-1)],bola(p+r*np.array([0,-.44,.50]),r*np.array([.06,.12,.12]),8,6)),s.T('laca','#0c090a','#050404',rug=.9),s.rig(s.H),200)
    di=lambda y,n,R,w,al,an=1.15:une(*[bola(p+r*np.array([R*np.sin(h)*.86,y,.16+R*.98*np.cos(h)]),r*np.array([w,al,w*.8]),7,5) for h in np.linspace(-an,an,n)])
    s.pieza('dientes_a',di(-.80,12,.50,.050,.105),mat2,s.rig(s.H),420);s.pieza('dientes_b',di(-.97,10,.47,.048,.085),mat2,s.rig(MAND),340)
    G_=[]
    q=[(.52,-.42,-.06),(.51,-.75,.02),(.46,-1.00,.16),(.36,-1.12,.42),(.20,-1.20,.63),(0,-1.22,.69)];q=q+[(-a,b,c) for a,b,c in q[-2::-1]];t=np.linspace(0,1,len(q));T_=np.linspace(0,1,34);Q=np.stack([np.interp(T_,t,np.array(q)[:,k]) for k in range(3)],1)
    s.pieza('mandibula',tubo(p+r*Q,r*np.interp(T_,[0,.15,.3,.5,.7,.85,1],[.07,.10,.13,.155,.13,.10,.07]),10,arr=(0,0,1),plano=.9),mat,s.rig(MAND),420,1.3);return p,r
def f_osric():
    ficha('osric',{**FLACO,'clavicle':(1.45,1.1),'spine02':(1.35,1.05,1.12),'spine01':(1.42,1.05,1.15),'upperarm':(1.15,1.),'lowerarm':(1.2,1.),'neck':(1.0,1.),'head':(1.16,1.16)},SECO,2.12,'old_caucasian_male','ice',{**VIEJO})
    s=Sastre('osric');T=s.T;h=s.h;hu=T('hueso','#c4b994','#6e6248',mugre=.8,rel=.55);di=T('hueso','#ddd4b4','#9a8c62');or_=T('hierro','#c0943c','#7a5820');gr=T('lana','#4a1020','#2a0812','#b08a3c');neg=T('lana','#1c1418','#0f0a0d','#8a6a30');ma=T('madera','#2c1c18');ace=T('hierro','#8e939c','#585c64');cu=T('cuero','#2c1c16')
    J=lambda b:h.H[h.b(b)];Z=lambda b:h.T[h.b(b)]
    def hueso(a,b,r,ca=1.7,cb=1.5,n=9):t=np.array([0,.05,.14,.3,.5,.7,.86,.95,1]);return tubo([a+(b-a)*x for x in t],r*np.array([ca*.55,ca,ca*.72,.9,.8,.88,cb*.72,cb,cb*.5]),n,arr=(0,0,1))
    p,r=calavera(s,hu,di)
    for k in(1,-1):s.luz(bola(p+r*np.array([k*.32,-.13,.52]),[r*.070]*3,9,7),s.H,'#a860ff',1.)
    # columna, costillas, esternón y clavículas
    L=[J(b) for b in('spine05','spine04','spine03','spine02','spine01','neck01','neck02','head')];t=np.linspace(0,1,22);Q=np.stack([np.interp(t,np.linspace(0,1,len(L)),np.array(L)[:,k]) for k in range(3)],1);Q[:,2]-=.035*np.sin(pi*t)
    s.pieza('columna',une(*[bola(q,[.034,.019,.034],10,6) for q in Q],*[tubo([q-[0,0,.02],q-[0,.02,.07]],[.013,.005],6,arr=(1,0,0)) for q in Q]),hu,s.c.pesa,900)
    zc=np.interp(s.c.hombro-.1,Q[:,1],Q[:,2]);y1=s.c.cuello-.035;y9=s.cin+.10;G_=[];xs=s.hx*.86
    for i in range(9):
        a=i/8;y=y1+(y9-y1)*a;rx=xs*np.interp(a,[0,.25,.7,1],[.55,.86,1,.86]);rz=np.interp(a,[0,.3,.8,1],[.085,.135,.155,.14]);fin_=np.interp(a,[0,.6,.75,1],[.16,.16,.42,.95])
        for k in(1,-1):G_.append(tubo([np.array([k*rx*np.sin(f),y+.03-.085*np.sin((pi-f)*.55)**1.5+.05*max(0,1-f)**1.5,zc+.045+rz*np.cos(f)]) for f in np.linspace(pi-.12,fin_,20)],np.linspace(.0135,.0105,20),7,plano=1.5,arr=(0,1,0)))
    s.pieza('costillas',une(*G_),hu,s.rig('Torso_Main'),2100,1.1)
    s.pieza('esternon',tubo([[0,y1-.0,zc+.13],[0,y1-.05,zc+.165],[0,y1-.16,zc+.192],[0,y1-.28,zc+.20],[0,y1-.33,zc+.195]],[.032,.034,.022,.026,.008],9,plano=.4,arr=(0,0,1)),hu,s.rig('Torso_Main'),110)
    s.pieza('claviculas',une(*[tubo([[k*.02,y1,zc+.14],[k*.09,y1+.03,zc+.12],[k*s.hx*.95,s.c.hombro+.055,.0]],[.017,.013,.02],8) for k in(1,-1)]),hu,s.rig('Torso_Main'),110)
    s.luz(bola([0,s.c.hombro-.17,zc+.05],[.055,.07,.055],10,8),'Torso_Main','#8a3cff',.9)
    # brazos, manos y pies de hueso
    for q,k in(('L',1),('R',-1)):
        a,b,c=s.c.brazo[q];s.pieza('humero'+q,hueso(a,b,.024,1.9,1.7),hu,s.rig('Arm_Or_Foreleg_'+q),150);_,e1,e2=s._marco(b,c);G_=[hueso(b+e1*.014,c+e1*.016,.0165),hueso(b-e1*.016,c-e1*.014,.0145)]
        for d_ in range(1,6):
            f=lambda j:(J('finger%d-%d.%s'%(d_,j,q)),Z('finger%d-%d.%s'%(d_,j,q)))
            if d_>1:G_.append(hueso(c+(f(1)[0]-c)*.15,f(1)[0],.0085,1.3,1.5,7))
            for j in(1,2,3):a_,b_=f(j);G_.append(hueso(a_,b_,[.0098,.0085,.0072][j-1],1.35,1.3 if j<3 else .5,7))
        G_+=[bola(c+(s.puno[q]-c)*.12+e1*x,[.016]*3,7,5) for x in(-.018,0,.018)];s.pieza('mano'+q,une(*G_),hu,s.el(q),1300)
        a,b,c=s.c.pierna[q];s.pieza('femur'+q,hueso(a,b,.030,1.7,1.9),hu,s.rig('Leg_'+q),130);t_=J('toe3-1.'+q) if 'toe3-1.'+q in [x for x in BN] else c+[0,-.05,.14]
        G_=[hueso(b,c,.025),hueso(b+[k*.03,-.03,-.01],c+[k*.025,.01,-.01],.013)]+[tubo([c+[0,-.01,-.05],c+[0,-.03,.02]],[.028,.03],8,arr=(1,0,0))]
        for d_ in range(1,6):
            f=lambda j:(J('toe%d-%d.%s'%(d_,j,q)),Z('toe%d-%d.%s'%(d_,j,q)));G_.append(hueso(c+[0,-.02,.01],f(1)[0],.010,1.2,1.4,7))
            for j in((1,2) if d_==1 else (1,2,3)):G_.append(hueso(*f(j),.0095,1.3,1.1,7))
        s.pieza('pierna'+q,une(*G_),hu,s.rig('Knee_Hock_'+q),800);s.aro(a:=b,c,.0,'Knee_Hock_'+q,'x',hu) if 0 else None
        g_=lambda t0,t1,R0,R1:anillos([[b+(c-b)*t+((R0+(R1-R0)*(t-t0)/(t1-t0))*(1+.10*np.sin(pi*(t-t0)/(t1-t0))))*(np.cos(x)*np.array([1.,0,0])+np.sin(x)*np.array([0,0,1.])) for x in np.linspace(0,2*pi,24,endpoint=False)] for t in np.linspace(t0,t1,8)])
        g=g_(.12,.82,.072,.055);v=g[0];n=np.cross(v[24]-v[0],v[1]-v[0])@(v[0]-(b+(c-b)*.12));o=s.pieza('greba'+q,g if n>0 else gira(g),or_,s.rig('Knee_Hock_'+q),200);modif(o,'SOLIDIFY',thickness=.005,offset=-1);aplica(o)
        a,b,c=s.c.brazo[q];ax,e1,e2=s._marco(b,c);L=[[b+(c-b)*t+(.055-.016*t+.008*np.cos(t*9))*(np.cos(x)*e1+np.sin(x)*e2) for x in np.linspace(0,2*pi,24,endpoint=False)] for t in np.linspace(.22,.86,9)];g=anillos(L);v=g[0];n=np.cross(v[24]-v[0],v[1]-v[0])@(v[0]-np.mean(L[0],0));o=s.pieza('brazal'+q,g if n>0 else gira(g),or_,s.el(q),200);modif(o,'SOLIDIFY',thickness=.005,offset=-1);aplica(o)
        s.pieza('brazal_o'+q,une(*[tubo(L[i],.007,6,True,arr=ax) for i in(0,-1)]),or_,s.el(q),130)
    # ropa real
    fv=s.faldon(gr,s.pie+.05,.16,11,.024,.0,rasga=.16,tris=760,rod=.6,angs=(.34,2*pi-.34),n=110);s.faldon(neg,s.pie+.16,.12,4,.012,.018,rasga=.12,tris=240,rod=.6,angs=(-.42,.42),n=40);s.cinto(cu,or_,.075,.018);s.luz(bola(s.cuelga(0,.065,.048),[.026,.026,.012],10,6),'Pelvis_Chassis','#a860ff',.7)
    s.hombreras(or_,gr if 0 else T('hierro','#8a6424'),4,k=1.22,tris=520);s.capa(gr,s.pie+.03,s.hx*2.9,.22,off=.03,sobre=(fv,),tris=680)
    for q,k in(('L',1),('R',-1)):
        a,b=s.c.brazo[q][:2];ax=(b-a)/np.linalg.norm(b-a);up=np.array([k*.45,.88,0.]);R=(s.RB[q]+.03)*1.2;s.pieza('pico'+q,une(*[tubo([a+ax*(-.03+.055*j)+up*R*.85,a+ax*(-.03+.055*j)+up*(R+.10)+[k*.01,0,0],a+ax*(-.03+.055*j)+up*(R+.20-.03*j)+[-k*.02,0,0]],[.024,.016,.001],7,arr=(0,0,1)) for j in range(3)]),hu,s.rig('Arm_Or_Foreleg_'+q),130)
        s.pieza('broche'+q,bola([k*s.hx*.66,s.c.hombro+.055,.075],[.034,.034,.016],14,7),or_,s.rig('Torso_Main'),70)
    y0=s.c.cuello-.045;z0=s.c.J('neck01')[2]-.02;L=[]
    for t in np.linspace(0,1,9):L.append([np.array([(.13+.12*t)*np.sin(x),y0+.27*t*(.72+.28*abs(np.sin(x))),z0+(.12+.10*t)*np.cos(x)]) for x in np.linspace(.85,2*pi-.85,46)])
    g=anillos(L,False);v=g[0];n=np.cross(v[46]-v[0],v[1]-v[0])@(v[0]-[0,y0,z0]);g=g if n>0 else gira(g);s.pieza('cuello',g,gr,s.rig('Torso_Main'),200);s.pieza('forro',gira((g[0]-(g[0]-[0,0,z0])*[1,0,1]*.035,g[1],g[2])),neg,s.rig('Torso_Main'),200);s.pieza('cuello_o',tubo(L[-1],.007,6),or_,s.rig('Torso_Main'),130)
    # corona sobre el cráneo
    co=lambda x,y,k=1.:p+r*np.array([.79*k*np.sin(x),y,1.0*k*np.cos(x)-.02]);X_=np.linspace(0,2*pi,56,endpoint=False);G_=[anillos([[co(x,.30,1.02) for x in X_],[co(x,.52,1.02) for x in X_]])];g=G_[0];v=g[0];n=np.cross(v[56]-v[0],v[1]-v[0])@np.array([0,0,1.]);o=s.pieza('aro',g if n>0 else gira(g),or_,s.rig(s.H),200);modif(o,'SOLIDIFY',thickness=.008,offset=1);aplica(o)
    G_=[tubo([co(x,y,1.05) for x in X_],.0065,6,True) for y in(.30,.52)]
    for i in range(10):x=i*2*pi/10;a_=.62 if i%2==0 else .38;G_.append(tubo([co(x,.46,1.05),co(x,.52+a_*.5,1.07),co(x,.52+a_*(1.35 if i==0 else 1),1.10)],r*np.array([.13,.075,.004]),7,plano=.45,arr=(np.sin(x),0,np.cos(x))))
    s.pieza('corona',une(*G_),or_,s.rig(s.H),620)
    for i in range(0,10,2):s.luz(bola(co(i*2*pi/10,.42,1.09),[r*.065,r*.085,r*.065],8,6),s.H,'#a860ff',.7)
    # guadaña
    s.asta('R',ma,-1.0,.86,.018);p_,d,f,l=s.eje('R');h_=p_+d*.84;t=np.linspace(0,1,18);cu_=[h_+f*(.62*x)+d*(.10*np.sin(pi*x*.75)-.24*x**2.2) for x in t];s.pieza('guadana',tubo(cu_,np.interp(t,[0,.12,.4,.8,1],[.034,.060,.058,.034,.002]),8,plano=.13,arr=l),ace,s.el('R'),260);s.loft('R',[(.76,.030,.030),(.90,.036,.036),(.93,.01,.01)],or_,60);s.craneo(p_+d*.72+l*.03,.05,hu,s.el('R'),d,l,170);s.cristal([(p_+d*.90,d,.14,.022)],'Elbow_Joint_R','#a860ff',.7)
    s.rostro('eyebrow004');s.ve(False,False);s.vis|=(s.c.dom==2)&(s.y>s.c.cuello+.0)&(np.hypot(s.V[:,0],s.V[:,2]-s.c.J('neck02')[2])<.0) if 0 else s.cabV&(np.abs(s.y-s.oj[1]+.02)<.03)&(np.abs(s.V[:,0])<.02)&(s.V[:,2]<0)
    s.fin(srgb('#3a3226'),.8,.5,tris=200,tapado=True)
# ---------------------------------------------------------------- morsa
def f_ulfgrim():
    def esc(b):
        b.orejas(-.55,(.9,.1,-.1),.35).escala((0,-1.0,-.6),(3.4,2.6,3.),(1.18,1.0,1.08)).mueve((.80,-1.85,1.0),(.72,.75,1.2),(.42,-.22,1.05)).mueve((0,-1.2,1.2),(.9,.45,.8),(0,.12,.75)).escala((0,-1.2,1.8),(1.2,.5,.9),(1.7,.8,1.)).escala((1.1,-2.05,1.6),(.95,.8,1.2),(1.25,1.3,1.1)).mueve((0,3.2,-1),(3.5,1.6,3.5),(0,-1.15,0)).mueve((0,-3.3,.4),(1.6,.8,1.2),(0,-.0,-.18)).escala((1,0,0),(.8,.6,.9),(.82,.82,1.)).mueve((.95,.7,.5),(.8,.4,.7),(.0,-.1,.35))
    ficha('ulfgrim',{**GORDO,'head':(1.28,1.28)},PANZA,2.12,'old_caucasian_male','brown',{**MED,**DURO,'head/head-fat-incr':1.,'eyes/*-eye-bag-incr':1.,'nose/nose-scale-vert-decr':.6},marca=.3,esculpe=esc)
    s=Sastre('ulfgrim');T=s.T;cu=T('cuero','#4a3420','#2a1c10');pi_=T('pelaje','#5a4834','#34281a','#c8bca4');hu=T('hueso','#d8cca8','#8a744c');hi=T('hierro','#82868c','#54575c');br=T('hierro','#a07838');ma=T('madera','#6a4a2c');az=T('lana','#2c4254','#182630','#b8a47c');li=T('burda','#7c7058')
    s.pantalon(li,None,.02,460);s.botas(pi_,cu,.18,.0,doblez=pi_);bt=tronco(s);fa=s.faldon(az,s.rod-.02,.11,8,.018,.024,rasga=.05,sobre=(s.pan,),tris=520);fb=s.faldon(pi_,s.rod+.18,.13,6,.014,.045,rasga=.16,tris=380,angs=(.35,2*pi-.35),n=100);s.cinto(cu,br,.095,.056);s.pon(s.concha('faja',s.tr&(s.y<s.cin+.065)&(s.y>s.cin-.05),.040,az,6),s.c.pesa,200)
    s.tahali(cu,1,.036,bt);s.brazales(cu,br,1.2,1.9,.012);V=s.V
    s.tonos('#6a5e4c','#d8ccb4',50);pelliza(s,T('pelaje','#b0a084','#84745a'));s.pelambre(s.hombros(.17),560,(.12,.20),('#7a6c58','#e0d6c0'))
    for k in(1,-1):s.pieza('broche%d'%k,une(bola([k*s.hx*.55,s.c.hombro-.02,cf(s,0,0)[2]*0+s.sup_z(k*s.hx*.55,s.c.hombro-.02)+.03],[.045,.045,.018],16,8)),br,s.rig('Torso_Main'),90)
    # colmillos largos y bigotes rígidos
    u=ec(s);G_=[]
    for k in(1,-1):p=cf(s,k*.95,-2.45,-.55);G_.append(tubo([p,p+np.array([k*.10,-1.2,.45])*u,p+np.array([k*.12,-3.2,.62])*u,p+np.array([k*.0,-5.2,.35])*u,p+np.array([k*-.12,-6.6,-.1])*u],np.array([.40,.42,.36,.24,.03])*u,11,arr=(0,0,1)))
    s.pieza('colmillos',une(*G_),hu,s.rig(s.H),300);p=np.mean([G_[0][0][:11].mean(0)],0);G_=[]
    for k in(1,-1):q=cf(s,k*.95,-2.45,-.55)+np.array([k*.12,-2.9,.60])*u;G_.append(tubo([q,q-[0,.022,0]],.40*u,12,arr=(0,0,1)))
    s.pieza('anillas',une(*G_),br,s.rig(s.H),90);G_=[];rg=s.rg
    for k in(1,-1):
        for i in range(24):x=rg.uniform(.35,1.55);y=rg.uniform(-2.35,-1.5);p=cf(s,k*x,y,-.05);G_.append(tubo([p,p+np.array([k*(.25+.5*x),-.45,.55])*u*.9,p+np.array([k*(.5+.9*x),-1.5-rg.uniform(0,.6),.55])*u],np.array([.045,.036,.006])*u,4))
    s.pieza('bigotes',une(*G_),T('hueso','#e0d8c4'),s.rig(s.H),560)
    # arpón
    s.asta('R',ma,-.95,1.05,.020);s.loft('R',[(1.02,.026,.026),(1.10,.026,.026),(1.14,.060,.012),(1.30,.040,.011),(1.52,.001,.001)],hi,140);p,d,f,l=s.eje('R');s.pieza('barbas',une(*[tubo([p+d*(1.16+.12*j)+f*k*.045,p+d*(1.09+.12*j)+f*k*(.10-.02*j)],[.016,.001],6,arr=l) for k in(1,-1) for j in(0,1)]),hi,s.el('R'),70);s.pieza('cabo',une(*[tubo([p+d*(.72+.018*i)+.028*(np.cos(a)*f+np.sin(a)*l) for a in np.linspace(0,2*pi,12,endpoint=False)],.010,5,True,arr=d) for i in range(6)]),T('burda','#a08c60'),s.el('R'),240)
    s.rostro(None,ojos='#a08070');s.pinturas=[(manchas(29,41,.55,.55),'#3a221c'),(lambda Q:((np.abs(((Q[:,1]*9+.6*np.sin(Q[:,0]*7))%1)-.5)<.05)&(s.c.dom[:len(Q)]!=3) if len(Q)==13380 else np.zeros(len(Q)))*.4,'#3a221c')]
    s.ve(True,True,(0,2.4),(s.cin-.05,9));s.fin(srgb('#8a5e50'),.80,1.3,tris=5200)
def _sz(s,x,y):r=s.c.b.ray_cast(Vector((x,y,3)),Vector((0,0,-1)));return r[0][2] if r[0] is not None else .1
Sastre.sup_z=_sz
# ---------------------------------------------------------------- trol de río
def f_bragg():
    def esc(b):
        orco(b.orejas(3.6,(.95,.15,-.25),1.25),.6);b.mueve((0,-1.25,1.2),(.62,.65,.75),(0,-.85,2.6)).mueve((0,-2.0,3.0),(.8,.8,1.2),(0,-.55,.1)).escala((0,-2.4,3.9),(.9,.9,1.0),(1.75,1.7,1.0)).mueve((.9,.8,.5),(.9,.4,.8),(0,-.05,.4))
    ficha('bragg',{**GORDO,'upperarm':(1.3,1.8),'lowerarm':(1.4,1.8),'head':(1.2,1.2)},PANZA,2.14,'old_caucasian_male','brownlight',{**VIEJO,**ORCO,'ears/*-ear-shape-pointed':1.},marca=.5,esculpe=esc)
    s=Sastre('bragg');T=s.T;cu=T('cuero','#4c3a24','#2c2012');mu=T('burda','#4c5c2c','#2c381a','#6a7a34');hu=T('hueso','#c8bc94','#86764c');ma=T('madera','#4a3824','#2a1e12');so=T('burda','#7c6c44');ro=T('lana','#5c5030','#383018')
    s.pantalon(cu,hasta=s.c.cadera-.14,tris=150);fa=s.faldon(ro,s.rod+.02,.12,7,.016,.022,rasga=.22,tris=480,sobre=(s.pan,));s.faldon(mu,s.rod+.18,.13,9,.016,.04,rasga=.30,tris=420);s.pieza('soga',cinturon(s.c,s.cin+.02,.045,.022,.045),so,s.rig('Pelvis_Chassis'),240);p=s.cuelga(.0,.02,.095);s.pieza('nudo',une(bola(p,[.05,.035,.03],12,7),*[tubo([p,p+[k*.04,-.10,.02],p+[k*.05,-.22,.03]],[.017,.015,.02],6,arr=(0,0,1)) for k in(1,-1)]),so,s.rig('Pelvis_Chassis'),130)
    s.craneo(s.cuelga(.95,-.10,.10),.055,hu,s.rig('Pelvis_Chassis'),tris=200);s.tahali(cu,1,.034,tronco(s));s.vendas(cu,'Elbow_Joint_',.40,.9,6,130);dedos_garra(s,T('hueso','#4a4030'),.7)
    s.tonos('#1c2410','#5c7430',46,ralo=.45,onda=10);pelliza(s,mu,.18,.018);s.pelambre(s.hombros(.18),460,(.10,.20),('#26340f','#6f8634'));s.melena((.16,.30),130,.055,.95,.5,copa=80,onda=.2,cae=.02,zc=.75,fuera=.15)
    colmillos(s,hu,1.15,-2.75,1.5,.28,.30)
    s.loft('R',[(-.18,.030,.030),(.1,.028,.028),(.35,.045,.040),(.6,.085,.075),(.85,.13,.115),(1.05,.14,.125),(1.14,.11,.10),(1.17,.01,.01)],ma,240);p,d,f,l=s.eje('R')
    s.pieza('puas',une(*[tubo([p+d*t+(np.cos(a)*f+np.sin(a)*l)*r_,p+d*(t+.01)+(np.cos(a)*f+np.sin(a)*l)*(r_+.09)],[.022,.001],7,arr=d) for t,a,r_ in((.66,0,.08),(.78,1.6,.10),(.75,3.1,.09),(.9,4.6,.12),(.96,.7,.12),(1.02,2.4,.12),(1.04,5.5,.12),(.62,4.0,.07),(.86,2.4,.11))]),hu,s.el('R'),200)
    # setas y verrugas
    V=s.V;rg=s.rg;sel=np.where(s.hombros(.10)&(s.c.N[:,1]>.35)&(np.abs(s.V[:,0])>s.hh*.95))[0];G1=[];G2=[]
    for i in rg.choice(sel,7,False):h=rg.uniform(.05,.10);a=V[i];G1.append(tubo([a,a+[0,h,0]],[.012,.009],7,arr=(1,0,0)));G2.append(anillos([[a+[r*np.sin(x),h+y,r*np.cos(x)] for x in np.linspace(0,2*pi,12,endpoint=False)] for r,y in((.002,.030),(.022,.024),(.036,.004),(.034,-.004),(.004,.002))]))
    s.pieza('setas_t',une(*G1),T('hueso','#cfc6a8'),s.c.pesa,90);s.pieza('setas',une(*G2),T('goma','#a03a24','#702414'),s.c.pesa,330)
    s.rostro('eyebrow012',('#1c2410','#3c4c20'),ojos='#ffe890');u=ec(s);na=lambda Q:np.clip(((Q[:,2]-s.oj[2])/u-1.7)/1.2,0,1)*(np.abs(Q[:,0])<u*1.1)*(Q[:,1]>s.oj[1]-4*u)*.75
    s.pinturas=[(manchas(31,37,.5,.55),'#24341a'),(manchas(53,47,.9,.6),'#a8b070'),(na,'#a0583c')];s.ve(True,True,(0,2.4),(s.cin-.05,9),(-1,s.c.cadera));s.fin(srgb('#667c44'),.75,1.1,tris=5400,brillo=.4)
# ---------------------------------------------------------------- sátiro
def f_silvan():
    def esc(b):b.orejas(1.7,(.97,-.12,-.2)).mueve((0,-1.3,1.),(.8,.7,.7),(0,-.10,.18)).escala((0,-1.2,1.),(.7,.6,.7),(1.3,1.,1.)).mueve((.95,.8,.6),(.8,.4,.7),(0,.05,.22))
    ficha('silvan',{**FUERTE,'upperleg':(.9,1.35),'lowerleg':(.95,1.05)},MACHO,2.02,'middleage_caucasian_male','green',{**TORSO,**MED,**ENJUTO,'eyebrows/eyebrows-angle-up':.6,'x:eyebrows-*-extern-up':.7,'x:mouth-corner-puller':.4,'ears/*-ear-shape-pointed':1.},marca=.7,esculpe=esc)
    s=Sastre('silvan');T=s.T;pi_=T('pelaje','#4a3020','#281a10');cu=T('cuero','#4c3018');ver=T('cuero','#4c6a28','#2c4216',esc=.05);ver2=T('cuero','#6c8a34','#40581c',esc=.05);hu=T('hueso','#7c6a4c','#3c3020');pez=T('hueso','#2c241e','#14100c');ma=T('madera','#4a3018');cana=T('madera','#b09048','#7c602c');uva=T('goma','#4a1c50','#2a0e30')
    s.pantalon(pi_,s.pie+.0,.02,560,0);pelliza(s,pi_,q=s.tr&(s.y<s.cin+.04)&(s.y>s.c.cadera-.10),sep=.024);V=s.V;c=s.c;s.tonos('#241810','#5c4028',60)
    s.pelambre(c.pi&(s.y<s.cin+.02)&(s.y>s.pie+.03),520,(.08,.14),('#20140c','#6c4a2c'),.022,1.1,an=.06);s.pelambre(s.tr&(s.y<s.cin+.03)&(s.y>s.c.cadera-.06),160,(.08,.13),off=.03,baja=1.)
    for q,k in(('L',1),('R',-1)):
        a=c.pierna[q][2];y0=0.;C=lambda y,rx,rz,z:[np.array([a[0]+k*0+rx*np.sin(x)*(1-.0*np.cos(x)),y,a[2]+z+rz*np.cos(x)]) for x in np.linspace(0,2*pi,28,endpoint=False)];h=s.pie
        L=[C(h+.045,.052,.058,.0),C(h*.75+.02,.062,.072,.012),C(h*.62,.066,.080,.02),C(h*.25,.078,.098,.034),C(.0,.086,.112,.044),C(.0,.004,.004,.04)];g=anillos(L);v=g[0].copy();fr=(np.abs(v[:,0]-a[0])<.018)&(v[:,2]>a[2]+.03);v[fr,2]-=.035;n=np.cross(g[0][28]-g[0][0],g[0][1]-g[0][0])@(g[0][0]-np.mean(L[0],0));s.pieza('pezuna'+q,(v,g[1],g[2]) if n>0 else gira((v,g[1],g[2])),pez,s.rig('Knee_Hock_'+q),220)
    s.cinto(cu,None,.055,.05);bt=tronco(s);s.tahali(cu,-1,.020,bt);P_=verts(s.pr[-1][0])
    # hiedra: hojas sobre la bandolera, la corona y el cinturón
    rg=s.rg
    def fronda(pts,nor,mat,W,L=(.05,.085),nom='hiedra'):
        G_=[]
        for p,n in zip(pts,nor):n=np.array(n)/np.linalg.norm(n);d=np.cross(n,rg.normal(0,1,3));d=d/np.linalg.norm(d)+[0,-.35,0]+n*.35;l=rg.uniform(*L);G_.append(hoja_(p,d,l,l*.36,n))
        s.pieza(nom+'%d'%len(s.pr),une(*G_),mat,W,20*len(G_))
    ix=rg.choice(len(P_),84,False);NN=np.array([np.array(bt.find_nearest(Vector(P_[i]))[1]) for i in ix]);fronda(P_[ix[:42]]+NN[:42]*.008,NN[:42],ver,c.pesa);fronda(P_[ix[42:]]+NN[42:]*.008,NN[42:],ver2,c.pesa)
    hs=np.linspace(0,2*pi,44,endpoint=False);co=[s.domo(.10+.05*(i%3),h,1.03,s.cy,.022) for i,h in enumerate(hs)]
    for j,m in((0,ver),(1,ver2)):
        G_=[]
        for p,h in list(zip(co,hs))[j::2]:n=np.array([np.sin(h),.25,np.cos(h)]);d=np.array([rg.uniform(-.6,.6)*np.cos(h),1.,-rg.uniform(-.6,.6)*np.sin(h)])+n*.45;l=rg.uniform(.045,.072);G_.append(hoja_(p,d,l,l*.34,n))
        s.pieza('laurel%d'%j,une(*G_),m,s.rig(s.H),440)
    s.pieza('uvas',une(*[bola(s.domo(.12,k*.62,1.05,s.cy,.03)+np.array([k*.012*((i%3)-1),-.013*(i//3),.008*(i%2)]),[.0105]*3,7,5) for k in(1,-1) for i in range(7)]),uva,s.rig(s.H),420)
    cuernos(s,hu,[(1.2,2.2,.2),(1.9,4.2,.3),(3.5,5.4,-.7),(5.3,4.8,-1.7),(5.9,2.8,-1.6),(5.2,1.1,-.6),(4.6,1.2,.7),(5.1,2.3,1.2)],[.95,.90,.80,.68,.54,.40,.22,.03],anillado=.07,tris=640)
    s.brazales(cu,None,1.45,1.9,.010);s.aro(*c.brazo['L'][:2],.55,'Arm_Or_Foreleg_L','ar',T('hierro','#a07c38'),.008,.010)
    s.loft('R',[(-.16,.022,.022),(.1,.022,.022),(.35,.036,.032),(.6,.065,.055),(.82,.09,.08),(.93,.075,.07),(.95,.01,.01)],ma,200);p,d,f,l=s.eje('R');G_=[]
    for t in np.linspace(.0,.86,30):a=t*22;r_=np.interp(t,[0,.35,.82,.95],[.024,.036,.09,.07]);n=np.cos(a)*f+np.sin(a)*l;G_.append(hoja_(p+d*t+n*r_,d*.5+n*.5+np.cross(d,n)*.6,.06,.02,n))
    s.pieza('hiedra_m',une(*G_),ver2,s.el('R'),480)
    p=s.cuelga(.75,-.02,.085);q=np.array([np.sin(.75),0,np.cos(.75)]);la=np.array([np.cos(.75),0,-np.sin(.75)]);s.pieza('siringa',une(*[tubo([p+la*(i-3)*.021+[0,.02,0],p+la*(i-3)*.021-[0,.19-.018*i,0]],.0105,7,arr=q) for i in range(7)]),cana,s.rig('Pelvis_Chassis'),260);s.pieza('atadura',correa([p+la*x*.021+[0,-.03,0]+q*.010 for x in(-3.6,0,3.6)],[q]*3,.010,.006,False),cu,s.rig('Pelvis_Chassis'),30)
    s.rostro('eyebrow010',('#1c120c','#4a3220'),ojos='#e8ff90');s.melena((.14,.24),130,.045,.92,.5,copa=90,onda=.18,cae=.012,zc=.75);s.barba((.03,.05),60,.03)
    for i in s.raices(lambda u,x,z,N:(-.05<u<.12 and abs(x)<.25 and z>.4),40):s.tira(i,s.rg.uniform(.13,.20),[-s.V[i,0]*4,-1,.2],.035,s._m('m'),w=np.eye(13)[4],fuera=.4)
    s.pinturas=[(lambda Q:((np.abs(np.hypot(Q[:,0]-s.hx*.5,Q[:,1]-s.c.hombro+.10)-.055)<.010)|(np.abs(np.hypot(Q[:,0]+s.hx*.5,Q[:,1]-s.c.hombro+.10)-.055)<.010))*(Q[:,2]>0)*.7,'#34502c'),(manchas(33,29,.9,.35),'#4a2c1c')]
    s.ve(True,True,(0,2.4),(s.cin-.05,9));s.fin((.78,.56,.42,1),arr=.85,tris=4600,brillo=.3)
# ---------------------------------------------------------------- guerrero jaguar
def f_ocelotl():
    ficha('ocelotl',ATLETA,MACHO,2.18,'young_caucasian_male','brown',{**TORSO,**JOV,**DURO,'nose/nose-hump-incr':.7,'nose/nose-width2-incr':.5,'mouth/mouth-lowerlip-volume-incr':.4,'mouth/mouth-upperlip-volume-incr':.4},marca=.7,emp={'L':ESCUDO,'R':[-.12,.35,.93]})
    s=Sastre('ocelotl');T=s.T;ja=T('pelaje','#c08a3c','#94601f','#1c120c',esc=.08,rel=.5);cla=T('pelaje','#d8c49a','#a88c5c',esc=.08,rel=.5);or_=T('hierro','#c89a3c','#80601f');tur=T('laca','#1c8a7c','#0f5850');ro=T('lana','#9a2418','#5c120c','#c89a3c');ob=T('laca','#16151c','#08080c',rug=.12);ma=T('madera','#5c3820');cu=T('cuero','#4a2c18');di=T('hueso','#e0d6b8','#a08c5c');bl=T('lino','#d0c4a4','#94886c','#1c7a70');nar=T('cuero','#241614')
    # rosetas del jaguar: aros rotos repartidos por la tela
    rg=s.rg
    def rosetas(o,paso=.075,r=.024):
        v=verts(o);kd=KDTree(len(v));[kd.insert(Vector(x),i) for i,x in enumerate(v)];kd.balance();P_=[];
        for i in rg.permutation(len(v)):
            if all((v[i]-q)@(v[i]-q)>paso**2 for q in P_):P_.append(v[i])
        w=np.zeros(len(v))
        for q in P_:
            f=rg.uniform(0,6);d=rg.normal(0,1,3);e=np.cross(d,q-[0,q[1],0]);e/=np.linalg.norm(e)+1e-9
            for _,i,dist in kd.find_range(Vector(q),r*1.5):
                a=np.arctan2((v[i]-q)@e,v[i][1]-q[1])
                if r*.55<dist<r*1.15 and np.sin(a*3+f)>-.55:w[i]=1
        bordea(o,w)
    s.pantalon(ja,None,.014,560,-.08);subdiv(s.pan);rosetas(s.pan);s.botas(cu,None,.03,.0);o=s.tunica(ja,1.45,.018,tris=900,arruga=-.10,escote=.10);rosetas(o)
    fa=s.faldon(bl,s.rod+.08,.09,8,.014,.03,sobre=(s.pan,),tris=460);s.faldon(ro,s.rod-.18,.10,2,.008,.044,angs=(-.36,.36),tris=170,n=40);s.cinto(or_,None,.075,.046);s.luz(bola(s.cuelga(0,.015,.095),[.034,.034,.014],12,7),'Pelvis_Chassis','#1ca08c',.25)
    G_={0:[],1:[],2:[]};col=[T('lana','#167a5c','#0c4a38'),T('lana','#a83a1c','#6c2210'),T('lana','#1c5c94','#103858')]
    for i,h in enumerate(np.linspace(0,2*pi,34,endpoint=False)):
        if abs(np.sin(h/2))<.22:continue
        p=s.cuelga(h,-.03,.066);u=np.array([np.sin(h),0,np.cos(h)]);G_[i%3].append(hoja_(p,[u[0]*.35,-1,u[2]*.35],.26,.030,u,.12))
    for i in G_:s.pieza('plfalda%d'%i,une(*G_[i]),col[i],lambda V:pesa_falda(s.c,V,s.cin),22*len(G_[i]))
    # collar ancho de turquesa y oro
    c=s.c;z0=c.J('neck01')[2]-.01;bt=s.sup(o)
    for j,m in enumerate((tur,or_,tur,or_)):
        L=[];a0,a1=.105+.036*j,.105+.036*(j+1)
        for a in(a0,(a0+a1)/2,a1):
            R_=[]
            for h in np.linspace(0,2*pi,72,endpoint=False):x,z=a*1.25*np.sin(h),z0+a*np.cos(h);r=bt.ray_cast(Vector((x,s.menton+.05,z)),Vector((0,-1,0)));y=r[0][1] if r[0] is not None else c.cuello-.05;R_.append([x,min(y,c.cuello+.04)+.020+.006*(a==(a0+a1)/2),z])
            R_=np.array(R_)
            for _ in range(3):R_[:,1]=np.maximum(R_[:,1],.5*R_[:,1]+.25*(np.roll(R_[:,1],1)+np.roll(R_[:,1],-1)))
            L.append(list(R_))
        g=anillos(L);v=g[0];n=np.cross(v[72]-v[0],v[1]-v[0]);o_=s.pieza('collar%d'%j,g if n[1]>0 else gira(g),m,s.c.pesa,300);modif(o_,'SOLIDIFY',thickness=.010,offset=-1);aplica(o_)
    s.brazales(or_,tur,1.45,1.9,.016);s.grebas(or_,tur,.022)
    # yelmo de jaguar: la cara asoma entre las fauces
    e=ec(s);o=s.capucha(ja,lambda x,y,z:z>s.cc[2]-.005 and -.125<y<.050 and abs(x)<.085,.026,s.menton-.07,8,tris=900);rosetas(o,.055,.016)
    cy=s.cy;zf=s.zf;y0=s.oj[1]+2.0*e;L=[]
    for t in np.linspace(0,1,14):
        z=s.cc[2]+.03+(zf-s.cc[2]+3.3*e)*t;w_=e*np.interp(t,[0,.35,.6,.85,1],[3.05,2.75,1.95,1.75,1.1]);al=e*np.interp(t,[0,.35,.6,.85,1],[2.7,2.45,1.55,1.35,.8]);L.append([np.array([w_*np.sign(np.cos(a))*abs(np.cos(a))**.85,y0+al*np.sin(a)*(1. if np.sin(a)>0 else .16),z]) for a in np.linspace(0,2*pi,32,endpoint=False)])
    L.append([np.mean(L[-1],0)+(q-np.mean(L[-1],0))*.05+[0,0,.10*e] for q in L[-1]]);g=anillos(L);v=g[0];n=np.cross(v[32*3+8]-v[32*2+8],v[32*2+9]-v[32*2+8])[1];o=s.pieza('morro',g if n>0 else gira(g),ja,s.rig(s.H),620);subdiv(o);rosetas(o,.050,.014)
    zp=zf+3.3*e;s.pieza('belfos',une(*[bola([k*.75*e,y0+.12*e,zp-.75*e],[.95*e,.62*e,1.0*e],16,10) for k in(1,-1)]),cla,s.rig(s.H),260);s.pieza('trufa',bola([0,y0+.80*e,zp+.05*e],[.62*e,.46*e,.36*e],12,8),nar,s.rig(s.H),90)
    s.pieza('fauces',une(*[tubo([[k*1.15*e,y0+.0*e,zp-.75*e],[k*1.18*e,y0-.75*e,zp-.62*e],[k*1.10*e,y0-1.55*e,zp-.80*e]],np.array([.26,.20,.02])*e,8,arr=(0,0,1)) for k in(1,-1)],*[tubo([[k*x*e,y0-.05*e,z_],[k*x*e,y0-.50*e,z_+.05*e]],np.array([.13,.02])*e,6,arr=(0,0,1)) for k in(1,-1) for x,z_ in((.3,zp-.3*e),(.7,zp-.4*e),(1.5,zp-1.6*e),(1.7,zp-2.2*e))]),di,s.rig(s.H),330)
    for k in(1,-1):
        p=np.array([k*1.55*e,y0+1.55*e,zf+.75*e]);s.luz(bola(p,[.40*e,.36*e,.36*e],10,7),s.H,'#e8b020',.5);s.pieza('pupila%d'%k,bola(p+[k*.05*e,0,.27*e],[.12*e,.24*e,.14*e],8,6),ob,s.rig(s.H),40);s.pieza('ceja%d'%k,tubo([p+np.array(q)*e for q in((-k*.65,.02,.28),(0,.45,.22),(k*.62,.30,-.15))],np.array([.14,.20,.12])*e,7),ja,s.rig(s.H),60)
        a=np.array([k*2.25*e,cy+(s.coro-cy)*.72+.02,s.cc[2]+.02]);g=anillos([[a+np.array([k*.35*t*e+(1-t**2)*1.0*e*np.cos(x),1.75*t*e,(1-t**2)*.42*e*np.sin(x)]) for x in np.linspace(0,2*pi,18,endpoint=False)] for t in(-.3,0,.3,.6,.85,.99)]);v=g[0];n=np.cross(v[18]-v[0],v[1]-v[0])[0];s.pieza('oreja%d'%k,g if n>0 else gira(g),ja,s.rig(s.H),130);s.pieza('orejain%d'%k,bola(a+np.array([k*.12*e,.62*e,.32*e]),[.62*e,.72*e,.16*e],12,8),cla,s.rig(s.H),70)
        # quijada inferior a los lados de la barbilla
    ym=s.menton-.35*e;L=[np.array([k_*1.0,0,0]) for k_ in(0,)];q=[np.array([2.9*e*np.sin(h),ym+(.9*e)*abs(np.sin(h))**2.2,s.cc[2]+.02+(zf-s.cc[2]+1.4*e)*np.cos(h)]) for h in np.linspace(-1.45,1.45,25)];s.pieza('quijada',tubo(q,.55*e*np.interp(np.linspace(-1,1,25),[-1,0,1],[.8,1.1,.8]),10,arr=(0,1,0),plano=.75),cla,s.rig(MAND),260)
    s.pieza('dientes_q',une(*[tubo([q[i]+[0,.25*e,0],q[i]+[0,(1.35 if i in(8,16) else .75)*e,.05*e]],np.array([.20 if i in(8,16) else .12,.02])*e,6,arr=(0,0,1)) for i in(6,8,10,12,14,16,18)]),di,s.rig(MAND),150)
    # penacho de quetzal en abanico
    G_={0:[],1:[],2:[],3:[]};mt=col+[or_];ce_=np.array([0,cy+(s.coro-cy)*.65,s.cc[2]-.05])
    for i,a in enumerate(np.linspace(-1.35,1.35,25)):
        d=np.array([np.sin(a),np.cos(a),-.22]);L_=.46-.10*abs(a);G_[i%3].append(hoja_(ce_+d*s.rx*1.05,d,L_,.030,[0,.15,1],.10));G_[3].append(hoja_(ce_+d*s.rx*1.05+[0,0,.014],d,.15,.020,[0,.15,1],.16))
    for i in G_:s.pieza('penacho%d'%i,une(*G_[i]),mt[i],s.rig(s.H),24*len(G_[i]))
    s.pieza('diadema',tubo([ce_+np.array([np.sin(a),np.cos(a),0])*s.rx*1.12+[0,0,.02] for a in np.linspace(-1.5,1.5,24)],.018,8,arr=(0,0,1)),or_,s.rig(s.H),160)
    # macuahuitl y escudo emplumado
    s.loft('R',[(-.16,.020,.020),(.12,.020,.020),(.20,.055,.017),(.95,.075,.017),(1.0,.060,.014),(1.01,.01,.004)],ma,150);p,d,f,l=s.eje('R');s.pieza('obsidiana',une(*[bola(p+d*(.26+i*.088)+f*k*(.066+.0016*i*10),[.045,.045,.045],4,3) if 0 else tubo([p+d*(.26+i*.088)+f*k*(.050+.002*i),p+d*(.26+i*.088)+f*k*(.112+.002*i)],[.042,.010],4,plano=.18,arr=l) for i in range(8) for k in(1,-1)]),ob,s.el('R'),260)
    s.redondo(T('laca','#c08a2c','#7c5618','#15655c'),T('laca','#8a1c14'),.36,lambda x,y:((np.abs(np.hypot(x,y)-.62)<.10)|((np.hypot(x,y)<.62)&(np.abs(np.sin(4*np.arctan2(y,x)))<.28)&(np.hypot(x,y)>.25)))*1.);s.umbo(tur,.075);ce,nr,dd,fo,cp,R=s.esc;q=np.array(s.dir['L']([0,-1,0]));G_={0:[],1:[],2:[]}
    for i,a in enumerate(np.linspace(0,2*pi,40,endpoint=False)):
        r_=np.cos(a)*dd+np.sin(a)*fo
        if r_@q>.25:G_[i%3].append(hoja_(cp(R*.97,a,-.012),r_*.5+q*.7,.20,.024,nr,.12))
    for i in G_:
        if G_[i]:s.pieza('plesc%d'%i,une(*G_[i]),col[i],s.el('L'),22*len(G_[i]))
    s.rostro('eyebrow008',('#0c0a08','#241a12'));oj=s.oj;s.pinturas=[(lambda Q:((np.abs(Q[:,1]-oj[1])<.024)&(Q[:,2]>s.cc[2]+.02))*.88,'#15100e'),(lambda Q:((np.abs(Q[:,1]-oj[1]+.048)<.013)&(Q[:,2]>s.cc[2]+.02)&(np.abs(Q[:,0])>.012))*.85,'#a02414'),(lambda Q:((np.abs(((np.abs(Q[:,0])/.022)%1)-.5)<.18)&(Q[:,1]<oj[1]-.075)&(Q[:,1]>s.menton)&(Q[:,2]>s.cc[2]+.02))*.7,'#15100e')]
    s.ve(True,True,(1.35,2.5),(s.c.cuello-.2,9),cy=s.cy+.0);s.fin((.62,.42,.30,1),arr=.7,tris=3400)
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
