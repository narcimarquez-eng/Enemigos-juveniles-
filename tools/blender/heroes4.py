# Protagonistas, cuarta tanda, cada uno con un arma nueva: ancla, paraguas, brocha, aguja de reloj, ballesta, guitarra, tijeras, guadaña, bumeranes y arco.
from heroe import *
from fauna import _malla,_bvh,_caja
from heroes2 import ojitos,linea
from heroes3 import *
def ejes(d):
    d=A_(d,float);d/=np.linalg.norm(d);x=np.cross(d,[0,1.,0]);x/=np.linalg.norm(x);return x,d,np.cross(x,d)
def aro(R,r,y=0,n=28,plano=1.):return tubo([(R*np.sin(a),y,R*np.cos(a)) for a in CI(n)],r,8,True,plano=plano)
def disco(P,n=24):return torneado(P,n)
def f_kraki():
    s=nuevo('kraki','martillo','#e8604c');T=s.T;s.cuerpo_h(1.02,1.02,1.,.98,1.,1.06);s.cy=1.42;W=s.rig('head');pi_=T('goma','#f0685c','#d04848','#ffb09c',rug=.32,rel=.08);s.cuerpo2(pi_)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.07,.09,.05),E_((0,1.360,.0),(.255,.165,.225),.10),E_((0,1.560,-.045),(.285,.255,.275),.12)],pi_,1700);mofletes(o,V,.175,1.345,.036,.024);cuentas(s,.100,1.405,.034,1.4);sonrisa(s,.040,1.312,.014,.0065,'#7c2430')
    G=[];H=[]  # barba de tentáculos
    for a in(-1.25,-.75,-.26,.26,.75,1.25):
        d=A_([np.sin(a),0,np.cos(a)]);k=np.sign(a);P,R=perfil([A_([0,1.275,0])+d*.135,A_([0,1.200,0])+d*.215,A_([0,1.130,0])+d*.245,A_([0,1.095,0])+d*.300,A_([0,1.130,0])+d*.340,A_([0,1.165,0])+d*.315],[.050,.044,.036,.027,.019,.008],20);G.append(tubo(P,R,10,arr=(0,0,1) if abs(a)>.6 else (1,0,0)))
        H+=[bola(P[i]+d*R[i]*.80+A_([0,-R[i]*.35,0]),[R[i]*.42]*3,8,6) for i in(4,7,10)]
    s.pieza('tentaculos',une(*G),pi_,W,1300);s.pieza('ventosas',une(*H),T('goma','#ffd0bc','#f0a890',rug=.4),W,420)
    # tricornio
    ne=TELA(s,'#2c2c44','#1e1e32');or_=DOR(s);n=60;L=[]
    for r,y in((.001,1.835),(.12,1.832),(.215,1.790),(.262,1.700),(.275,1.640)):L.append([(r*np.sin(a),y+.0*r,r*np.cos(a)-.035) for a in CI(n)])
    for r,e in((.33,.02),(.40,.07),(.43,.135)):L.append([((r-.075*(1+np.cos(3*a))/2*(e/.135)-.0)*np.sin(a),1.635+e*(1+np.cos(3*a+0))/2*1.15+e*.12,(r-.075*(1+np.cos(3*a))/2*(e/.135))*np.cos(a)-.035) for a in CI(n)])
    g=anillos(L);c=np.cross(A_(g[0][n*2])-g[0][n],A_(g[0][n+1])-g[0][n]);g=g if c[1]>0 else gira(g);V=A_(g[0]);s.pieza('tricornio',une((V,g[1],g[2]),(V-A_([0,.012,0]),[f[::-1] for f in g[1]],[f[::-1] for f in g[2]])),ne,W,1300);s.pieza('galon',tubo([A_(p)-A_([0,.006,0]) for p in L[-1]],.013,8,True),or_,W,420)
    bt=arbol((V,g[1],g[2]));h=bt.ray_cast(Vector((0,1.715,3)),Vector((0,0,-1)));q=A_(h[0]);nn=A_(h[1]);nn=nn if nn[2]>0 else -nn;hu=T('hueso','#fff8e8','#e8dcc4',rug=.5);s.pieza('huesos',une(planta(bola((0,.012,.004),[.036,.034,.014],14,8),q,tuple(nn)),planta(bola((0,-.022,.004),[.020,.016,.011],10,6),q,tuple(nn)),*[planta(tubo([(-.062*k,-.050,.004),(.062*k,-.006,.004)],.009,7,arr=(0,0,1)),q,tuple(nn)) for k in(1,-1)]),hu,W,320);s.pieza('cuencas',une(*[planta(bola((k*.013,.010,.017),[.009,.010,.004],8,5),q,tuple(nn)) for k in(1,-1)]),ne,W,50)
    # casaca, camisa de rayas, fajín y botas
    bl=TELA(s,'#fbf4e4','#e4d8c0');az=TELA(s,'#1c7c84','#125c64','#fcc83c');ro=TELA(s,'#d8403c','#b02c2c');s.camisa(bl,.60,1.08,.5,.012);s.camisa(az,.60,1.085,1.55,.032,.014,2000,lambda y:.050+.10*np.clip(1.02-y,0,.4),'casaca',.002)
    s.faldon('colas',az,.665,.36,.10,6,.008,.040,620,a0=.75,a1=2*pi-.75);s.aro_('cuello',bl,1.082,.034,.030,ondas=.22,h='body',tris=360);z=s.radio(.98,0)+.030;s.pieza('chorrera',une(*[tubo([(0,1.045-.045*j,z+.006),(0,1.005-.045*j,z+.026)],[.022,.046+.006*j],10,arr=(1,0,0),plano=.35) for j in range(3)]),bl,s.rig('body'),240)
    for q,k in(('L',1),('R',-1)):s.aro2_('puñom'+q,az,es.P['fore_L']+(es.P['hand_L']-es.P['fore_L'])*.54,s.dm,.064,.024,'fore_'+q,k,plano=1.2)
    s.cinto_h(ro,or_,r=.034);s.calzon(TELA(s,'#4c4460','#383248'),.20,.69,.014,ar=.003,hol=.006);cu=CUERO(s,'#5c3420','#40200f');s.botas(cu,T('cuero','#2c1810','#1c0e08',rug=.7),.27,cu,1.08,1.10)
    # ancla
    p,d=s.palo('R',ACERO(s),(.16,.44),.022,(.10,.55,.75));x,d,z=ejes(d);A=s.rig('arm_R');ac=ACERO(s);Q=[p+x*.150*np.sin(t)*1.05+d*(-.150*np.cos(t)+.150) for t in np.linspace(-1.75,1.75,17)];Q=[p+x*.165*np.sin(t)+d*(.165*np.cos(t)-.165) for t in np.linspace(-1.95,1.95,19)]
    s.pieza('ancla',une(tubo(Q,.024,9,arr=tuple(z)),bola(p,[.036]*3,12,8)),ac,A,420);G=[]
    for k in(0,-1):q=Q[k];u=q-Q[1 if k==0 else -2];u/=np.linalg.norm(u);v=np.cross(u,z);G.append(tubo([q-u*.030,q+u*.004,q+u*.075],[.060,.046,.002],10,arr=tuple(z),plano=.35))
    s.pieza('unas',une(*G),ac,A,170);c=A_(s.mano_('R')[0]);b=c-d*.185;s.pieza('argolla',une(planta(tubo([(.036*np.sin(a),.036*np.cos(a),0) for a in CI(18)],.010,7,True),b-d*.030,tuple(z),tuple(d)),tubo([c+d*.10-x*.090,c+d*.10+x*.090],[.017,.017],8,arr=tuple(d)),bola(c+d*.10-x*.095,[.024]*3,10,7),bola(c+d*.10+x*.095,[.024]*3,10,7)),or_,A,360);s.fin()
def f_croa():
    s=nuevo('croa','espada','#6ccc4c');T=s.T;s.cuerpo_h(.98,.94,.92,.96,1.,1.10);s.cy=1.38;W=s.rig('head');ve=T('goma','#74d04c','#48a834','#fff4b8',rug=.26,rel=.08);s.cuerpo2(ve);b0=[E_((.150,1.530,.055),(.098,.098,.092),.045,1)]
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.07,.09,.05),E_((0,1.360,.0),(.325,.200,.260),.10),*b0],ve,1800);bordea(o,np.clip(sua(1.300+.05*(V[:,0]/.3)**2-V[:,1],-.01,.02)*(V[:,2]>-.05)*sua(V[:,1],1.15,1.19),0,1))
    s.trazo('boca',[(-.215,1.345),(-.13,1.312),(0,1.300),(.13,1.312),(.215,1.345)],.0085,T('laca','#2c5c24',rug=.4),.003)
    for k in(1,-1):
        z=s.zf(k*.150,1.545);s.pieza('ojob%d'%k,bola((k*.152,1.545,z-.040),[.070,.072,.062],20,14),T('laca','#fffdf4','#f0ecdc',rug=.1,rel=0),W,260);c=A_([k*.145,1.545,z+.010]);s.pieza('pupila%d'%k,bola(c,[.040,.046,.020],18,10),T('laca','#1c1c24',rug=.06,rel=0),W,130);s.luz(bola(c+A_([-.012,.018,.017]),[.012,.013,.006],8,6),'head','#ffffff',1.);s.pieza('mof%d'%k,bola((k*.235,1.372,s.zf(k*.235,1.372)-.003),[.026,.017,.010],12,7),T('goma','#ff9c84',rug=.6),W,60)
    s.pieza('nares',une(*[bola((k*.022,1.408,s.zf(k*.022,1.408)),[.006,.005,.004],8,5) for k in(1,-1)]),T('laca','#2c5c24',rug=.5),W,40)
    # hoja de nenúfar por sombrero, con su flor
    ho=T('goma','#2c9c58','#1c7440','#8ce48c',rug=.4,rel=.1);g=torneado([(.001,1.560),(.120,1.562),(.185,1.578),(.196,1.592),(.185,1.594),(.110,1.580),(.001,1.578)],44);V=A_(g[0]);a=np.arctan2(V[:,0],V[:,2]);h=1-.55*np.exp(-((a-2.6)/.16)**2)*np.clip(np.hypot(V[:,0],V[:,2])/.18,0,1);V[:,0]*=h;V[:,2]=V[:,2]*h-.105;V[:,1]+=.05*V[:,2]+.004;s.pieza('hoja',(V,g[1],g[2]),ho,W,420)
    f0=A_([.0,1.574,-.105]);G=[]
    for l,m,f,q in((.100,8,0,.45),(.074,6,.4,1.1)):
        for a in CI(m)+f:u=A_([np.sin(a),0,np.cos(a)]);U=A_([0,1.,0]);G.append(tubo([f0,f0+u*l*.55+U*l*q*.35,f0+u*l*.9+U*l*q*.8,f0+u*l+U*l*q*1.05],[.012,.030,.024,.003],9,arr=(0,1,0),plano=.32))
    s.pieza('flor',une(*G),T('goma','#ffb4d8','#f088bc',rug=.4),W,820);s.luz(bola(f0+A_([0,.034,0]),[.026]*3,12,8),'head','#ffd43c',.7)
    # kimono corto, fajín y sandalias
    az=TELA(s,'#3c5ca8','#28407c','#fff0c0');ro=TELA(s,'#e8483c','#c03028');s.camisa(az,.60,1.075,1.42,.022,.014,1900,None,'kimono',.002);s.faldon('faldon',az,.665,.46,.070,6,.006,.032,560);cr=TELA(s,'#fff4d8','#e8d8b0')
    s.banda_('solapa1',cr,[(.40,1.06),(.20,.98),(-.10,.88),(-.42,.76)],.020,alza=.040);s.banda_('solapa2',cr,[(-.40,1.06),(-.22,.98),(-.05,.92)],.020,alza=.036);s.aro_('obi',ro,.720,.040,.046,ondas=.04,h='body',tris=420,plano=1.7)
    s.pieza('nudo',une(*[tubo([(0,.725,-.20),(k*.06,.765,-.235),(k*.115,.745,-.235),(k*.10,.690,-.235),(0,.715,-.20)],[.016,.032,.034,.030,.014],9,arr=(0,0,1),plano=.4) for k in(1,-1)],bola((0,.72,-.215),[.032]*3,10,8)),ro,s.rig('body'),380);s.calzon(TELA(s,'#2c3454','#1e243c'),.24,.62,.014,ar=.002,hol=.006);s.botas(T('cuero','#b07c48','#845428',rug=.6),T('cuero','#5c3820','#3c2414',rug=.7),.13,cr,1.08,1.16,.056)
    # paraguas cerrado, con punta
    c,k=s.mano_('R');x,d,z=ejes((-.10,.55,.75));A=s.rig('arm_R');ma=T('cuero','#8c5430','#643818',rug=.5);or_=DOR(s);s.pieza('vara',une(tubo([c-d*.12,c+d*.10],[.017,.017],9,arr=tuple(x)),tubo([c-d*.115,c-d*.170,c-d*.200+x*.030,c-d*.185+x*.070,c-d*.145+x*.078],[.019,.020,.020,.019,.016],10,arr=tuple(z))),ma,A,260);s.pieza('contera',tubo([c+d*.60,c+d*.63,c+d*.74],[.016,.012,.003],8,arr=tuple(x)),or_,A,60)
    P=[(.018,.10),(.070,.115),(.078,.14),(.060,.26),(.046,.42),(.028,.56),(.014,.62),(.001,.625)];Q=corta(A_([(a,b,0) for a,b in P]),20);g=torneado([(q[0],q[1]) for q in Q],64);V=A_(g[0]);a=np.arctan2(V[:,0],V[:,2]);h=1+.16*np.abs(np.sin(a*4+V[:,1]*5))-.08;V[:,0]*=h;V[:,2]*=h;f=np.floor((a+V[:,1]*5/4+pi)/(pi/4)).astype(int)%2;o=s.pieza('tela',pon((V,g[1],g[2]),c,tuple(d)),T('lino','#f0483c','#d03430','#fff4e4',rel=.3,esc=.05),A,1500);bordea(o,f.astype(float));s.pieza('cinta',pon(aro(.066,.011,.27),c,tuple(d)),or_,A,150);s.fin()
def f_brocho():
    tiro_(PU*[-1,1,1]+A_([0.04, 0.98, 0.18])*0.62,'R');s=nuevo('brocho','baston','#f4ecd8');T=s.T;s.cuerpo_h(1.,.98,.96,.94,1.02,1.08);s.cy=1.42;W=s.rig('head');s.cuerpo2(T('goma','#48b8e8','#2c94c8',rug=.4,rel=.05));me=T('hierro','#c8d0dc','#98a4b4','#f4f8ff',rug=.30)
    g=torneado([(.001,1.175),(.232,1.175),(.240,1.190),(.252,1.300),(.264,1.440),(.274,1.560),(.274,1.600),(.001,1.600)],56);frente(s,g);s.pieza('cubo',g,me,W,900,1.4);s.pieza('aros',une(*[aro(r,.012,y,48) for r,y in((.243,1.195),(.278,1.598),(.268,1.530))]),me,W,800);s.pieza('cuello',tubo([(0,1.05,0),(0,1.18,0)],[.062,.075],14),T('goma','#34405c',rug=.5),W,60)
    et=T('laca','#fffaf0','#ece4d4',rug=.5,rel=0)  # etiqueta: la cara
    V=[];F=[];n=26;m=9
    for j in range(m):
        for i in range(n):x=-.200+.400*i/(n-1);y=1.250+.225*j/(m-1);V.append((x,y,s.zf(x,y)+.004))
    F=[f for j in range(m-1) for i in range(n-1) for f in([j*n+i,j*n+i+1,(j+1)*n+i+1],[j*n+i,(j+1)*n+i+1,(j+1)*n+i])];V=A_(V);s.pieza('etiqueta',(V,F,[V[f][:,:2] for f in F]),et,W,420,1.5);zf=s.zf;s.zf=lambda x,y,b=None:zf(x,y)+.005
    cuentas(s,.088,1.380,.032,1.4);risa(s,.052,.044,1.312)
    for k in(1,-1):s.disco_('mof%d'%k,(k*.150,1.322),(.024,.015),T('laca','#ffa49c',rug=.6,rel=0),.003)
    # pintura que rebosa: cuatro colores
    s.pieza('charco',torneado([(.262,1.585),(.268,1.610),(.200,1.628),(.001,1.632)],48),T('laca','#48b8e8','#2c94c8',rug=.10,rel=0),W,320)
    for i,(co,os_,az,ls) in enumerate((('#ff5c7c','#dc3c5c',-.95,(.19,.11,.24)),('#ffc82c','#e8a410',.62,(.10,.17,.08)),('#5cd06c','#34a848',2.2,(.22,.12,.28)),('#8c6cf0','#6848cc',-2.3,(.15,.26,.12)))):
        m_=T('laca',co,os_,rug=.10,rel=0);G=[bola((np.sin(az)*.17,1.628,np.cos(az)*.17),[.115,.030,.115],16,8)]
        for j,l in enumerate(ls):a=az+(j-1)*.30;r=lambda y:.270 if y>1.55 else .262;u=A_([np.sin(a),0,np.cos(a)]);G.append(tubo([A_([0,1.632,0])+u*.20,A_([0,1.628,0])+u*.272,A_([0,1.590,0])+u*.290,A_([0,1.590-l*.6,0])+u*.278,A_([0,1.590-l,0])+u*.268],[.030,.034,.034,.026,.034],10,arr=(np.cos(a),0,-np.sin(a))))
        s.pieza('pintura%d'%i,une(*G),m_,W,620)
    s.pieza('asa',tubo([(.285*np.cos(t),1.575+.30*np.sin(t),-.02-.10*np.sin(t)) for t in np.linspace(0,pi,26)],.010,7,arr=(0,0,1)),me,W,260);s.pieza('orejas',une(*[bola((k*.285,1.575,-.02),[.022,.028,.028],10,8) for k in(1,-1)]),me,W,90);s.pieza('mangoa',tubo([(.285*np.cos(t),1.575+.30*np.sin(t),-.02-.10*np.sin(t)) for t in np.linspace(1.25,pi-1.25,8)],.021,9,arr=(0,0,1)),T('cuero','#c88c50','#9c6430',rug=.5),W,130)
    # camiseta de rayas, peto vaquero con manchas
    bl=TELA(s,'#fff8ec','#e8dcc8');ro=TELA(s,'#ff6c5c','#dc483c');s.camisa(bl,.60,1.080,1.30,.012);va=TELA(s,'#4470b8','#2c5494','#ffd05c')
    s.concha('peto',va,s.L_('body','hips'),lambda V:np.where(V[:,2]>-.02,np.minimum(np.minimum(V[:,1]-.60,.985-V[:,1]),.120+.3*np.clip(.84-V[:,1],0,.14)-np.abs(V[:,0])),np.minimum(V[:,1]-.60,.76-V[:,1])),.030,.012,700);s.calzon(va,.18,.70,.020,ar=.003,hol=.008)
    for i,k in enumerate((1,-1)):s.banda_('tirante%d'%i,va,[(k*.42,.965),(k*.62,1.04),(k*1.4,1.075),(k*2.2,1.04),(k*2.8,.94),(k*3.3,.80),(k*3.5,.70)],.019,alza=.034)
    z=s.radio(.95,.4)+.040;s.pieza('botones',une(*[pon(disco([(.022,-.006),(.022,.006),(.001,.012)],16),(k*.088,.955,s.radio(.955,0)+.036),(0,.05,1)) for k in(1,-1)]),DOR(s),s.rig('body'),120);z=s.radio(.82,0)
    for i,(x,y,r,co) in enumerate(((.050,.86,.022,'#ff5c7c'),(-.045,.81,.026,'#ffc82c'),(.02,.755,.016,'#5cd06c'))):s.pieza('mancha%d'%i,bola((x,y,z+.044),[r,r*1.1,.005],12,6),T('laca',co,rug=.15,rel=0),s.rig('body'),50)
    s.botas(T('goma','#ffc82c','#e8a410',rug=.3),T('goma','#fff4e0','#e0d0b8',rug=.5),.17,bl,1.14,1.08,.062,plat=.010)
    # brocha gigante
    ma=T('cuero','#e0503c','#b83428',rug=.35);p,d=s.palo('R',ma,(.50,.30),.019,(.04,.98,.18),'mangob');x,d,z=ejes(d);A=s.rig('arm_R');s.pieza('virola',tubo([p-d*.03,p+d*.02,p+d*.05,p+d*.11],[.024,.044,.052,.056],14,arr=tuple(z),plano=.55),me,A,200);P=[p+d*.105,p+d*.17,p+d*.24,p+d*.30,p+d*.335+z*.02];s.pieza('cerdas',tubo(P[:4],[.054,.064,.066,.058],18,arr=tuple(z),plano=.55),T('pelaje','#d8b078','#b08848',rel=.7,rug=.8),A,240);s.pieza('tinta',tubo([p+d*.20,p+d*.25,p+d*.305,p+d*.350+z*.012,p+d*.375+z*.022],[.067,.071,.064,.036,.003],18,arr=tuple(z),plano=.58),T('laca','#48b8e8','#2c94c8',rug=.08,rel=0),A,260);s.luz(une(bola(es.P['tiro'],[.075,.062,.085],12,8),bola(es.P['tiro']+A_([.05,.03,-.08]),[.035]*3,8,6),bola(es.P['tiro']+A_([-.04,-.02,-.11]),[.025]*3,8,6)),'tiro','#ff5c9c',.7);s.fin()
def f_tictac():
    s=nuevo('tictac','baston','#f8e4b0');T=s.T;s.cuerpo_h(1.,1.,.92,.96,.98,1.);s.cy=1.42;W=s.rig('head');or_=DOR(s);ne=T('laca','#2c2438',rug=.4,rel=0);s.cuerpo2(T('goma','#3c3450','#2c263c',rug=.5));c0=A_([0,1.420,0]);R=.300
    g=pon(torneado([(.001,-.100),(R*.80,-.095),(R*.97,-.050),(R*1.02,.0),(R*1.02,.050),(R*.97,.085),(R*.88,.092),(R*.86,.070),(.001,.070)],64),c0,(0,0,1),(0,1,0));s.pieza('caja',g,or_,W,1500,1.2);g=pon(torneado([(R*.865,.066),(R*.84,.072),(.001,.078)],56),c0,(0,0,1),(0,1,0));frente(s,g);s.pieza('esfera',g,T('laca','#fffaec','#f4e8cc',rug=.25,rel=0,hueco=0),W,500,1.4)
    s.pieza('horas',une(*[planta(caja_((0,0,0),.009 if h%3 else .013,.004,.016 if h%3 else .028,.5,12),c0+A_([np.sin(h*pi/6)*R*.74,np.cos(h*pi/6)*R*.74,.079]),(0,0,1),(np.sin(h*pi/6),np.cos(h*pi/6),0)) for h in range(12)]),ne,W,700)
    cuentas(s,.090,1.420,.031,1.4);sonrisa(s,.045,1.322,.016,.0065,'#7c3c34')
    for k in(1,-1):s.disco_('mof%d'%k,(k*.142,1.352),(.024,.015),T('laca','#ffb09c',rug=.6,rel=0),.003)
    # las agujas son cejas: marcan las diez y diez
    for k,l in((1,.150),(-1,.118)):P=[(k*.014,1.478),(k*l*.55,1.478+l*.36),(k*l,1.478+l*.62)];s.trazo('aguja%d'%k,P,[.012,.011,.003],ne,.006)
    s.pieza('eje',bola((0,1.476,.086),[.017,.017,.010],12,8),or_,W,60);s.pieza('corona',une(torneado([(.030,1.715),(.030,1.745),(.050,1.750),(.054,1.765),(.054,1.795),(.044,1.808),(.001,1.812)],20),tubo([(.052*np.sin(a),1.850+.052*np.cos(a),0) for a in CI(24)],.011,8,True,arr=(0,0,1))),or_,W,420)
    s.pieza('cuello',tubo([(0,1.05,0),(0,1.17,0)],[.055,.065],14),or_,W,60)
    # engranajes a la espalda de la cabeza
    def rueda(R_,n,e=.012):
        P=[];
        for i in range(n*4):r=R_ if i%4 in(0,1) else R_*.80;a=2*pi*(i+(.15 if i%2 else -.15))/(n*4);P.append((r*np.sin(a),r*np.cos(a)))
        return placa(P,e)
    s.pieza('ruedas',une(planta(rueda(.120,12),(.050,1.455,-.112),(0,0,-1)),planta(rueda(.075,9),(-.115,1.375,-.112),(0,0,-1))),T('hierro','#e08c4c','#b4642c',rug=.3),W,700);s.pieza('ejes',une(bola((.050,1.455,-.125),[.026,.026,.016],10,7),bola((-.115,1.375,-.125),[.020,.020,.014],10,7)),or_,W,100)
    # frac, chaleco, corbatín y polainas
    fr=TELA(s,'#5c3468','#44244e','#fcc83c');ch=TELA(s,'#2c9484','#1c7064');bl=TELA(s,'#fffaf0','#e4dccc');s.camisa(bl,.60,1.08,1.62,.010);s.concha('chaleco',ch,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.62,1.02-.6*np.clip(.08-np.abs(V[:,0]),0,.08)-V[:,1]),1),.024,.010,560);s.camisa(fr,.62,1.085,1.58,.036,.014,1900,lambda y:.055+.22*np.clip(1.00-y,0,.3),'frac',.002)
    s.faldon('colas',fr,.70,.34,.075,2,.006,.040,520,a0=2.05,a1=2*pi-2.05);z=s.radio(.86,0)+.032;s.pieza('botones',une(*[bola((0,y,s.radio(y,0)+.034),[.013,.013,.008],10,6) for y in(.94,.87,.80,.73)]),or_,s.rig('body'),130)
    s.pieza('corbatin',une(*[tubo([(0,1.055,.118),(k*.045,1.060,.128),(k*.080,1.058,.122)],[.016,.032,.040],9,arr=(0,0,1),plano=.4) for k in(1,-1)],bola((0,1.055,.126),[.018]*3,10,7)),TELA(s,'#f0483c','#cc3028'),s.rig('body'),260);s.calzon(TELA(s,'#40384c','#2e2838'),.14,.69,.012,ar=.002);s.botas(T('cuero','#3c2c34','#241820',rug=.3),T('cuero','#1c1418',rug=.6),.17,bl,1.,1.08,.056)
    z=s.radio(.74,.5)+.04;s.pieza('cadena',tubo([(.0,.80,s.radio(.8,0)+.040),(.045,.765,s.radio(.77,0)+.048),(.095,.780,s.radio(.78,0)+.030)],.0065,7,arr=(0,1,0)),or_,s.rig('body'),70);s.guante_(bl,1.75,.006)
    # lanza: una aguja de reloj
    p,d=s.palo('R',ne,(.52,.36),.015,(.04,.98,.18),'astal');x,d,z=ejes(d);A=s.rig('arm_R');P=[(0,.30),(.020,.235),(.062,.150),(.070,.115),(.050,.080),(.018,.060),(.014,0),(-.014,0),(-.018,.060),(-.050,.080),(-.070,.115),(-.062,.150),(-.020,.235)];s.pieza('punta',planta(placa(P,.012),p-d*.02,tuple(z),tuple(d)),or_,A,260);s.pieza('rizos',une(*[tubo([p-d*.01+x*k*(.018+.040*(1-np.cos(t))*.5+.018*np.sin(t))+d*(-.035*np.sin(t)-.012*t) for t in np.linspace(0,4.4,14)],np.linspace(.011,.006,14),7,arr=tuple(z)) for k in(1,-1)],bola(p-d*.02,[.026]*3,12,8)),or_,A,300);s.luz(planta(bola((0,0,0),[.022,.022,.018],12,8),p+d*.095,tuple(z),tuple(d)),'hand_R','#5cf0d8',.9);s.fin()
def f_ulula():
    u_=A_([0,1.,0])-DM*DM[1];u_/=np.linalg.norm(u_);es.EJE['L']=(DM,u_);tiro_(PU+u_*.065-DM*.03,'L',DM,u_,False);s=nuevo('ulula','arco','#b08458');T=s.T;s.cuerpo_h(1.10,.94,.94,.90,1.10,1.);s.cy=1.42;W=s.rig('head');pl=T('pelaje','#a87848','#7c5430','#e8c898',rel=.7,rug=.8);cr=T('pelaje','#fff0d0','#e8d0a0',rel=.5,rug=.8);s.cuerpo2(pl)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.09,.14,.08),E_((0,1.420,-.01),(.305,.270,.265),.10),C_((.170,1.600,-.02),(.285,1.790,-.05),.105,.018,.06,(1,1,.6),1)],pl,1900)
    for k in(1,-1):  # discos de la cara
        z=s.zf(k*.115,1.430);g=bola((0,0,0),[.132,.138,.036],26,12);o=s.pieza('disco%d'%k,planta(g,(k*.118,1.430,z-.012),(k*.20,.02,1)),cr,W,360)
    b=arbol(une(*[planta(bola((0,0,0),[.132,.138,.036],26,12),(k*.118,1.430,s.zf(k*.115,1.430)-.012),(k*.20,.02,1)) for k in(1,-1)]));zf=s.zf
    def z2(x,y,_=None):r=b.ray_cast(Vector((x,y,3)),Vector((0,0,-1)));return max(zf(x,y),r[0][2] if r[0] is not None else 0)
    s.zf=z2
    for k in(1,-1):
        s.disco_('iris%d'%k,(k*.112,1.435),(.066,.070),T('laca','#ffb42c','#f09414',rug=.12,rel=0),.003);c=(k*.110,1.435);s.disco_('pup%d'%k,c,(.044,.050),T('laca','#1c1828',rug=.08,rel=0),.006);s.disco_('',(k*.110-.014,1.457),(.014,.016),luz='#ffffff',e=.010,n=14,m=2);s.disco_('',(k*.110+.014,1.418),(.006,.006),luz='#ffffff',e=.010,n=10,m=1)
    P,R=perfil([(0,1.420,z2(0,1.40)-.020),(0,1.388,z2(0,1.40)+.040),(0,1.340,z2(0,1.40)+.022)],[.030,.027,.003],12);s.pieza('pico',tubo(P,R,12,arr=(1,0,0)),T('goma','#ffa42c','#e07c14',rug=.25),W,170);L=[]
    # capucha de exploradora a la espalda, plumas del pecho y alas en los brazos
    ve=TELA(s,'#3c7c4c','#285c38','#fcc85c');cu=CUERO(s,'#8c5830','#643c1c');or_=DOR(s);G=[]
    for i,(y,n,l) in enumerate(((.80,7,.085),(.88,7,.085),(.96,6,.080),(1.03,5,.070))):
        for a in np.linspace(-.72,.72,n):r=s.radio(y,a)+.012;u=A_([np.sin(a),0,np.cos(a)]);G.append(tubo([A_([0,y+.02,0])+u*r,A_([0,y-l*.4,0])+u*(r+.012),A_([0,y-l,0])+u*(r+.008)],[.020,.032,.004],8,arr=tuple(u),plano=.35))
    s.pieza('pechera',une(*G),cr,s.rig('body'),1100);s.camisa(ve,.60,1.085,.60,.024,.014,1500,lambda y:.085+.05*np.clip(1.0-y,0,.4),'chaleco',.002);s.capa_h(ve,1.04,.42,.16,1.45,TELA(s,'#fcc85c','#e0a43c'),6,.014,.030);s.aro_('cuello',ve,1.080,.048,.036,ondas=.08,h='body',tris=420)
    a_,f_,h_=(es.P[k+'_L'] for k in('arm','fore','hand'));e=s.dm
    for q,k in(('L',1),('R',-1)):
        G=[]
        for j,t in enumerate(np.linspace(.0,.86,6)):p=f_+(h_-f_)*t;b_=A_([.35,-.25,-1.]);b_/=np.linalg.norm(b_);l=.150-.012*j;m=A_([k,1,1]);G.append(tubo([(p)*m,(p+b_*l*.5+e*.02)*m,(p+b_*l+e*.05)*m],[.022,.030,.004],8,arr=tuple(np.cross(b_,e)*m),plano=.3))
        s.pieza('plumas'+q,une(*G),pl,s.rig('fore_'+q),300)
    s.cinto_h(cu,or_);s.bolsa(cu,or_,-1.25);s.calzon(TELA(s,'#7c5c3c','#5c4028'),.30,.69,.014,ar=.002);G=[]
    na=T('goma','#ffa42c','#e07c14',rug=.35);x=s.pie[0]
    for k in(1,-1):
        for a in(-.55,0,.55):G.append(tubo([(k*x+np.sin(a)*.02,.045,.02),(k*x+np.sin(a)*.10,.040,.02+np.cos(a)*.10),(k*x+np.sin(a)*.150,.022,.02+np.cos(a)*.165)],[.036,.030,.010],9,arr=(0,1,0)))
        G.append(tubo([(k*x,.045,.0),(k*x,.028,-.095)],[.032,.010],9,arr=(0,1,0)));G.append(tubo([(k*x,.05,0),(k*x*1.0,.215,-.016)],[.070,.078],12))
    s.pieza('patas',une(*G),na,lambda X:np.where((X[:,0]>0)[:,None],s.rig('foot_L')(X),s.rig('foot_R')(X)),900)
    # carcaj y ballesta
    s.pieza('carcaj',tubo([(-.10,.72,-.20),(.08,1.02,-.215)],[.048,.056],14,arr=(0,0,1)),cu,s.rig('body'),150);d=A_([.18,.30,-.015]);d/=np.linalg.norm(d);G=[];H=[]
    for i,(u,v) in enumerate(((-.02,.012),(.018,.014),(0,-.018))):q=A_([.08,1.02,-.215])+A_([u,0,v]);G.append(tubo([q,q+d*.10],.007,6));H.append(tubo([q+d*.06,q+d*.09,q+d*.125],[.006,.020,.016],6,arr=(0,0,1),plano=.4))
    s.pieza('virotes',une(*G),T('cuero','#e8c890',rug=.6),s.rig('body'),90);s.pieza('plumillas',une(*H),TELA(s,'#f0483c','#cc3028'),s.rig('body'),120)
    m=s.puño;d=s.dm;u=A_([0,1.,0]);u-=d*(u@d);u/=np.linalg.norm(u);x=np.cross(u,d);A=s.rig('hand_L');c=m+u*.045;s.pieza('cureña',une(tubo([c-d*.16,c-d*.05,c+d*.10,c+d*.27],[.030,.026,.024,.022],10,arr=tuple(u)),tubo([m+u*.03,m-u*.055-d*.015],[.020,.022],9,arr=tuple(d))),cu,A,260);Q=[c+d*(.235-.105*abs(t)**1.7)+x*.215*t for t in np.linspace(-1,1,17)];s.pieza('verga',tubo(Q,np.interp(np.abs(np.linspace(-1,1,17)),[0,1],[.020,.010]),9,arr=tuple(u)),ACERO(s),A,260);n=c-d*.03+u*.020;s.pieza('cuerda',une(tubo([Q[0],n],.0045,6,arr=tuple(u)),tubo([Q[-1],n],.0045,6,arr=tuple(u))),T('hueso','#fff4dc',rug=.6),A,60)
    s.luz(tubo([n,n+d*.27],.009,6,arr=tuple(u)),'tiro','#e8c890',.35);s.luz(tubo([n+d*.265,n+d*.285,n+d*.345],[.010,.022,.001],8,arr=tuple(u)),'tiro','#7cf0a0',.9);s.pieza('estribo',tubo([c+d*.27+x*.034*np.cos(t)+d*.045*np.sin(t) for t in np.linspace(0,pi,12)],.008,7,arr=tuple(u)),or_,A,90);s.fin()
def f_riff():
    s=nuevo('riff','martillo','#f8c4d8');T=s.T;s.cuerpo_h(1.,1.02,.94,.96,.98,1.10);s.cy=1.42;W=s.rig('head');s.cuerpo2(T('goma','#342c4c','#261f3a',rug=.5));ro=T('laca','#ff4c8c','#e02c70',rug=.24,rel=.04);ne=T('laca','#241c34','#181226',rug=.35,rel=.04);cr=T('hierro','#d0d4e4','#a0a8c0',rug=.22)
    g=caja_((0,1.420,-.01),.365,.165,.225,.30,52);frente(s,g);s.pieza('radio',g,ro,W,1200,1.3);s.pieza('frontal',caja_((0,1.420,.130),.330,.035,.190,.30,44),ne,W,500,1.1);s.zf=lambda x,y,b=None:.1655
    ci='#5cf0ff'
    for k in(1,-1):  # los altavoces son los ojos
        c=(k*.185,1.450,.160);s.pieza('altavoz%d'%k,pon(torneado([(.112,-.01),(.116,.014),(.104,.026),(.094,.016),(.092,.004)],36),c,(0,0,1),(0,1,0)),cr,W,420);s.pieza('cono%d'%k,pon(torneado([(.094,.008),(.070,.004),(.001,.006)],32),c,(0,0,1),(0,1,0)),T('goma','#fff6e8','#ece0cc',rug=.5,rel=0),W,130);s.pieza('niña%d'%k,bola((k*.180,1.450,.168),[.050,.056,.022],20,12),T('laca','#1c1828',rug=.06,rel=0),W,170);s.luz(bola((k*.180-.016,1.474,.186),[.016,.017,.007],10,7),'head','#ffffff',1.);s.luz(bola((k*.180+.016,1.430,.187),[.007,.007,.004],8,5),'head','#ffffff',1.)
    for i,h in enumerate((.018,.034,.046,.030,.046,.034,.018)):x=(i-3)*.026;y0=1.300+.0045*(i-3)**2;s.luz(caja_((x,y0+h*.5,.168),.0095,.005,h*.5,.5,14),'head',('#ffe05c','#8cff7c',ci,ci,ci,'#8cff7c','#ffe05c')[i],.95)
    s.pieza('casetera',caja_((0,1.520,.166),.052,.008,.030,.4,24),cr,W,150);s.pieza('teclas',une(*[caja_(((i-2)*.075,1.655,.02),.028,.036,.016,.4,16) for i in range(5)]),cr,W,400);s.pieza('asa',tubo([(-.27,1.63,-.05),(-.27,1.72,-.05),(-.22,1.765,-.05),(.22,1.765,-.05),(.27,1.72,-.05),(.27,1.63,-.05)],[.020]*6,10,arr=(0,0,1)),cr,W,260);s.pieza('antena',tubo([(.30,1.63,-.10),(.40,1.93,-.13)],[.010,.006],7),cr,W,50);s.luz(bola((.403,1.940,-.131),[.020]*3,10,8),'head','#ff5c5c',1.);s.pieza('cuello',tubo([(0,1.05,0),(0,1.21,0)],[.058,.070],14),cr,W,60)
    # cazadora con tachuelas, camiseta, vaqueros rotos y botas
    am=TELA(s,'#ffd83c','#e8b41c');cu=T('cuero','#3c3054','#2a203e','#5c4c7c',rug=.32);s.camisa(am,.60,1.08,.4,.012);s.camisa(cu,.62,1.088,1.66,.032,.016,2100,lambda y:.050+.20*np.clip(1.04-y,0,.4),'cazadora',.004);s.aro_('cuelloc',cu,1.080,.042,.034,ondas=.05,h='body',tris=400,inc=-.02);z=s.radio(.86,0)+.028;s.luz(planta(placa(A_(RAYO)*.16,.007),(0,.875,z),(0,.03,1),(-.12,1,0)),'body','#ff4c8c',.6);G=[]
    for k in(1,-1):
        for j in range(4):a_=es.P['arm_L'];p=a_+A_([-.030+.030*j,.066-.006*j*j*.5,.03]);G.append(pon(torneado([(.001,-.006),(.013,-.006),(.008,.008),(.001,.020)],8),p*[k,1,1],(k*.3,1,.15)))
    n=len(G)//2;s.pieza('tachuelasL',une(*G[:n]),cr,brazo(s,'L'),60);s.pieza('tachuelasR',une(*G[n:]),cr,brazo(s,'R'),60);s.cinto_h(T('cuero','#1c1628',rug=.4),cr,r=.026);s.calzon(TELA(s,'#5c74b0','#40548c'),.16,.69,.014,ar=.003,hol=.004);s.botas(T('cuero','#e02c70','#b01c54',rug=.3),T('goma','#fff4e8','#e0d0c0',rug=.5),.24,T('cuero','#1c1628',rug=.4),1.10,1.06,.066,plat=.022);s.guante_(T('cuero','#1c1628',rug=.4),1.70,dedos=True)
    # guitarra eléctrica, cogida por el mástil
    c,k=s.mano_('R');x,d,z=ejes((-.16,.55,.75));x,z=-x,-z;z=z if z[2]>-9 else z;A=s.rig('arm_R');ma=T('cuero','#e8b870','#c08c48',rug=.4);s.pieza('mastil',tubo([c-d*.17,c+d*.30],[.018,.021],10,arr=tuple(z),plano=.7),ma,A,110);s.pieza('clavijero',une(planta(placa([(-.022,.02),(.022,.02),(.040,-.045),(.030,-.105),(-.016,-.120),(-.034,-.060)],.010),c-d*.165,tuple(z),tuple(d)),*[bola(c-d*(.200+.030*j)+x*q*.044,[.011]*3,8,6) for j in range(3) for q in(1,-1)]),ne,A,320)
    P=A_([(-.020,.27),(-.045,.31),(-.110,.235),(-.150,.250),(-.135,.330),(-.105,.385),(-.125,.440),(-.150,.520),(-.095,.590),(0,.605),(.095,.590),(.150,.520),(.125,.440),(.105,.385),(.150,.330),(.175,.225),(.125,.205),(.050,.300),(.020,.27)])*[.78,.86]+[0,.045];s.pieza('caja',planta(placa(P,.026),c+d*.02,tuple(z),tuple(d)),ro,A,520);s.pieza('golpeador',planta(placa((P-A_([0,.45]))*.60+A_([.012,.45]),.004),c+d*.02+z*.029,tuple(z),tuple(d)),T('laca','#fff8ec',rug=.2,rel=0),A,160)
    s.pieza('pastillas',une(*[planta(caja_((0,0,0),.036,.007,.011,.4,14),c+d*(.02+y)+z*.034,tuple(z),tuple(d)) for y in(.36,.41,.48)]),cr,A,200);s.luz(une(*[tubo([c-d*.16+x*e*.7+z*.016,c+d*.54+x*e+z*.043],.0022,5,arr=tuple(z)) for e in(-.012,-.004,.004,.012)]),'hand_R','#8cf8ff',.8);s.pieza('trastes',une(*[tubo([c+d*y-x*.019+z*.013,c+d*y+x*.019+z*.013],.003,5,arr=tuple(z)) for y in(.08,.13,.18,.23)]),cr,A,70);s.fin()
def f_retal():
    s=nuevo('retal','dagas','#f0e0c4');T=s.T;s.cuerpo_h(.98,.94,.94,.94,1.04,1.10);s.cy=1.40;W=s.rig('head');te=T('lana','#f4e4c8','#d8c09c','#ff9cac',rel=.7,rug=.9,esc=.05);s.cuerpo2(te);ro=T('lana','#f0787c','#d05460','#ffd0c8',rel=.6,rug=.9);az=T('lana','#6cacdc','#4888bc',rel=.6,rug=.9);am=T('lana','#ffcc5c','#e0a434',rel=.6,rug=.9);hi=T('laca','#6c3c30',rug=.6,rel=0)
    ej=[(.120,1.600,-.02),(.165,1.780,-.03),(.195,1.910,-.03),(.275,1.990,.00),(.350,1.925,.05)]
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.07,.09,.05),E_((0,1.400,0),(.285,.245,.245),.10),E_((.10,1.315,.12),(.115,.085,.120),.07,1)],te,1700);mofletes(o,V,.190,1.335,.040,.028);cuentas(s,.105,1.430,.034,1.35)
    s.pieza('nariz',bola((0,1.362,s.zf(0,1.362)+.004),[.026,.018,.016],14,9),ro,W,90);s.trazo('boca1',[(0,1.346),(0,1.322)],.0045,hi,.003);s.trazo('boca2',[(-.050,1.312),(-.025,1.300),(0,1.316),(.025,1.300),(.050,1.312)],.0050,hi,.003)
    for k,m_ in((1,te),(-1,az)):  # orejas de trapo, cada una de una tela
        P,R=perfil([A_(p)*[k,1,1]+(A_([0,0,0]) if k>0 or i<3 else A_([.17,.12,-.03])*(i-2)*.7) for i,p in enumerate(ej)],[.055,.080,.086,.080,.030],22);s.pieza('oreja%d'%k,tubo(P,R,14,arr=(0,0,1),plano=.42),m_,W,460);s.pieza('forro%d'%k,tubo(P[2:-2]+A_([0,0,.024]),R[2:-2]*.62,10,arr=(0,0,1),plano=.30),ro,W,260)
    # remiendos y puntadas
    def parche(nom,az_,el,r,m_):
        p,n=sale(s.Bv,az_,el,(0,1.40,0));s.pieza(nom,planta(placa([(-r,-r*.9),(r,-r),(r*.95,r),(-r*1.05,r*.92)],.007),p-n*.001,tuple(n)),m_,W,130);x=np.cross([0,1.,0],n);x/=np.linalg.norm(x);y=np.cross(n,x);s.pieza(nom+'h',une(*[tubo([p+n*.006+(x*np.cos(t)+y*np.sin(t))*r*(1.02 if i%2 else 1.18)*.92,p+n*.006+(x*np.cos(t)+y*np.sin(t))*r*1.36],.0042,5,arr=tuple(n)) for i,t in enumerate(CI(10))]),hi,W,120)
    parche('parche1',.60,.62,.048,az);parche('parche2',-2.5,.35,.070,am);parche('parche3',2.3,-.05,.055,ro);C=[sale(s.Bv,0,e,(0,1.40,0)) for e in np.linspace(.42,1.5,9)];s.pieza('costura',une(*[tubo([p+n*.003-A_([.020,0,0]),p+n*.007,p+n*.003+A_([.020,0,0])],.0048,6,arr=tuple(n)) for p,n in C]),hi,W,130)
    # chaleco de sastre, pajarita, acerico
    ch=TELA(s,'#5c4c9c','#443878','#ffcc5c');s.concha('chaleco',ch,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.62,1.060-V[:,1]),np.where(V[:,2]>0,np.abs(V[:,0])-.012-.35*np.clip(V[:,1]-.90,0,1),1)),.024,.012,760);s.pieza('botones',une(*[pon(disco([(.022,-.005),(.022,.006),(.014,.004),(.001,.004)],16),(.052,y,s.radio(y,.2)+.036),(.15,0,1)) for y in(.86,.78,.70)]),ro,s.rig('body'),200)
    s.pieza('lazo',une(*[tubo([(0,1.050,.120),(k*.060,1.062,.135),(k*.105,1.055,.122)],[.018,.040,.052],10,arr=(0,0,1),plano=.45) for k in(1,-1)],bola((0,1.050,.130),[.024]*3,10,8)),am,s.rig('body'),320);s.calzon(TELA(s,'#c86c4c','#a45034'),.32,.69,.016,ar=.003,hol=.008);s.botas(az,T('lana','#fff0d8','#e0c8a4',rel=.5,rug=.9),.16,am,1.16,1.06,.060)
    p=es.P['fore_L']*.35+es.P['hand_L']*.65;s.aro2_('muñequera',ro,p,s.dm,.050,.016,'fore_L',1);q=p+A_([.050,.030,.02]);s.pieza('acerico',bola(q,[.040,.036,.040],14,10),ro,s.rig('fore_L'),140);s.pieza('alfileres',une(*[tubo([q,q+A_(v)*.062],.003,5) for v in((.5,.8,.2),(.9,.4,-.1),(.4,.7,-.6))],*[bola(q+A_(v)*.066,[.009]*3,8,6) for v in((.5,.8,.2),(.9,.4,-.1),(.4,.7,-.6))]),ACERO(s),s.rig('fore_L'),160)
    # las dos hojas de unas tijeras
    ac=ACERO(s)
    for q,k in(('R',-1),('L',1)):
        c,_=s.mano_(q);x,d,z=ejes((.10*k,.55,.75));A=s.rig('arm_'+q);P=[(-.022,0),(.030,0),(.034,.10),(.026,.25),(-.020,.40),(-.026,.20)];P=[(a*-k,b) for a,b in P];s.pieza('hojat'+q,planta(placa(P,.009),c+d*.075,tuple(z),tuple(d)),ac,A,170);s.pieza('ojot'+q,une(planta(tubo([(.056*np.sin(a),.070*np.cos(a),0) for a in CI(26)],.017,9,True),c-d*.005,tuple(z),tuple(d)),bola(c+d*.082,[.026,.026,.026],12,8)),ro if k<0 else az,A,300);s.pieza('clavo'+q,planta(bola((0,0,0),[.014,.014,.018],10,7),c+d*.125,tuple(z),tuple(d)),DOR(s),A,60)
    s.fin()
def f_murci():
    s=nuevo('murci','martillo','#54407c');T=s.T;s.cuerpo_h(.94,.94,.94,.92,.98,1.06);s.cy=1.42;W=s.rig('head');pe=T('pelaje','#5c4890','#403068','#c8a8f0',rel=.7,rug=.85);s.cuerpo2(pe);pi_=T('goma','#ff9cb4','#e0788c',rug=.5,rel=.05)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.07,.10,.06),E_((0,1.410,-.01),(.285,.240,.245),.10),E_((0,1.340,.130),(.120,.080,.110),.07)],pe,1700);bordea(o,sua(1-np.sqrt((V[:,0]/.165)**2+((V[:,1]-1.335)/.095)**2),0,.35)*(V[:,2]>.05));cuentas(s,.112,1.435,.036,1.35,'#1c1428');s.pieza('nariz',bola((0,1.378,s.zf(0,1.378)+.002),[.024,.017,.014],14,9),pi_,W,90);sonrisa(s,.050,1.308,.018,.006,'#40204c')
    z=s.zf(.030,1.302);s.pieza('colmillos',une(*[tubo([(k*.028,1.312,z+.002),(k*.028,1.284,z+.004)],[.0095,.001],7,arr=(0,0,1)) for k in(1,-1)]),T('hueso','#ffffff',rug=.3),W,50)
    for k in(1,-1):
        P,R=perfil([(k*.150,1.560,-.02),(k*.250,1.710,-.02),(k*.330,1.860,-.05)],[.125,.110,.004],16);s.pieza('oreja%d'%k,tubo(P,R,18,arr=(0,0,1),plano=.38),pe,W,420);s.pieza('orejai%d'%k,tubo(P[1:-2]+A_([k*-.004,-.004,.030]),R[1:-2]*.66,12,arr=(0,0,1),plano=.25),pi_,W,220)
    L=[(.1,1.25,(.3,.7,.5),.12,.046,.5),(-.35,1.2,(-.4,.7,.5),.11,.042,.5),(.55,1.2,(.7,.6,.3),.10,.040,.5)];s.sk=[None]+s.sk[1:];s.Vh=V
    # capa que son sus alas
    na=TELA(s,'#ff8c3c','#dc6820');G=[];n=33
    A=np.linspace(-1.75,1.75,n);L=[]
    for t in np.linspace(0,1,12):
        K=[]
        for a in A:f=abs(np.sin((a/1.75)*pi*2.5));y=1.045-(.68-.13*(1-f))*t+.02*np.abs(a);r=.125+.02*np.abs(a)+.150*t+.012*np.cos(a*pi*5/1.75)*t;K.append((r*np.sin(pi+a)*1.12,y,r*np.cos(pi+a)-.018))
        L.append(K)
    g=anillos(L,False);c=np.cross(A_(g[0][n*5+16])-g[0][n*4+16],A_(g[0][n*4+17])-g[0][n*4+16]);g=g if c[2]<0 else gira(g);i,j,b_=s.N.index('cape'),s.N.index('cape2'),s.N.index('body')
    def Wc(X):t=sua(X[:,1],.80,.56);u=sua(X[:,1],.93,1.01);w=np.zeros((len(X),s.M));w[:,i]=(1-t)*(1-u);w[:,j]=t*(1-u);w[:,b_]=u;return w
    mo=TELA(s,'#3c2c5c','#2a1e44','#ff8c3c');o=s.pieza('alas',g,mo,Wc,900);s.remata(o,mo,.010,900,rv=.009);s.pieza('varillas',une(*[tubo([A_(L[r][m])*[1.02,1,1.02]+A_([0,0,-.004]) for r in range(0,12)],np.linspace(.010,.004,12),6) for m in(3,10,16,22,29)]),pe,Wc,420)
    s.aro_('cuello',na,1.080,.044,.036,ondas=.10,h='body',tris=420);z=s.radio(1.0,0)+.040;s.luz(planta(tubo([(.030*np.sin(a),.030*np.cos(a),0) for a in np.linspace(.5,2*pi-1.4,14)],np.interp(np.linspace(0,1,14),[0,.5,1],[.002,.012,.002]),8,arr=(0,0,1)),(0,1.030,z+.016),(0,.05,1)),'body','#ffd45c',.9)
    s.camisa(TELA(s,'#4c4468','#363050'),.60,1.075,1.50,.012);s.concha('jubon',na,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.62,.99-V[:,1]),1),.024,.010,620);or_=DOR(s);cu=T('cuero','#2c2040','#1c142c',rug=.4);s.pieza('cordones',une(*[tubo([(k*.034,y,s.radio(y,0)+.034),(-k*.034,y-.05,s.radio(y-.05,0)+.034)],.006,6,arr=(0,0,1)) for y in(.95,.89,.83,.77) for k in(1,-1)]),cu,s.rig('body'),200);s.cinto_h(cu,or_);s.calzon(TELA(s,'#342c4c','#241e38'),.18,.69,.014,ar=.003,hol=.008);s.botas(cu,T('cuero','#140e20',rug=.7),.23,na,1.04,1.12)
    # guadaña
    p,d=s.palo('R',T('cuero','#6c4c3c','#4c3024',rug=.7),(.34,.46),.019,(.10,.55,.75));x,d,z=ejes(d);A=s.rig('arm_R');n=15;U=[];D=[]
    for t in np.linspace(0,1,n):q=x*(-.02+.40*t)+d*(.020-.185*t**1.8);w=.070*(1-t)**.7+.001;U.append(((q@x),(q@d)+w*.45));D.append(((q@x),(q@d)-w*.75))
    s.pieza('hoja',planta(placa(U+D[::-1],.011),p-d*.02,tuple(z),tuple(d)),ACERO(s),A,320);s.pieza('casquillo',une(tubo([p-d*.065,p+d*.035],[.030,.030],12,arr=tuple(z)),bola(p+d*.050,[.028]*3,12,8)),or_,A,170);s.luz(tubo([p-d*.02+x*u+d*(v+.012)+z*.012 for u,v in D[1:-2]],.0050,6,arr=tuple(z)),'hand_R','#ffb45c',.9);s.fin()
def f_kai():
    s=nuevo('kai','dagas','#c88458',rubor='#e87458',osc='#6c3420');T=s.T;s.cuerpo_h(1.02,1.04,1.02,1.,.98,1.04);s.cara_j('#148c8c','#7cf4dc','#1c7c8c','risa',cejas=(.0,.014,.006),cara=1.02,linea='#241820')
    pe=T('pelaje','#1ca4b0','#107c8c','#8cf0e4',rel=.6,rug=.6);s.casquete(pe,1.60,1.22,lado=1.46);L=[]
    for az,x,l in zip(np.linspace(-.95,.95,8),(.9,.85,.8,.7,.6,.55,.6,.8),(.19,.21,.22,.21,.20,.18,.17,.17)):L.append((az,.88,(x,-.45,.6),l,.060,.16))
    s.peina('flequillo',pe,L);L=[]
    for el,n,l,w,sa in((1.05,7,.24,.080,.35),(.55,9,.22,.074,.24),(.14,9,.17,.066,.16)):
        for k,az in enumerate(np.linspace(pi-1.75,pi+1.75,n)):L.append((az+.1*np.sin(k*5.),el,(np.sin(az)*.6+.35,-.7,np.cos(az)*.6),l*(1+.12*np.sin(k*4.)),w,sa))
    L+=[(.15,1.32,(.9,.35,.2),.24,.070,.9),(-.8,1.25,(.6,.5,.1),.22,.066,.8),(1.5,1.3,(.8,.3,-.6),.22,.066,.8)];s.peina('melena',pe,L)
    s.pieza('cinta',une(*[tubo([p+n*.028 for p,n in [s.sup(a,.62-.10*np.cos(a)) for a in CI(40)]],.015,8,True,plano=1.3)]),TELA(s,'#ff6c4c','#dc4c30'),s.rig('head'),420) if 0 else None
    # camisa abierta de flores, collar de conchas y bañador
    na=TELA(s,'#ff7c4c','#e05c30','#fff0d0');s.camisa(na,.61,1.075,.86,.026,.013,1900,lambda y:.050+.16*np.clip(1.0-y,0,.4),'camisa',.003);bl=T('hueso','#fff8e8','#f0dcbc',rug=.35);am=T('laca','#ffdc5c',rug=.4,rel=0);G=[];H=[];V=A_([v.co[:] for v in s.pr[-1][0].data.vertices]) if hasattr(s.pr[-1][0],'data') else None
    st=TELA(s,'#fff6e4','#e8d8bc');s.concha('tirantes',st,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.60,.985+.6*np.clip(np.abs(V[:,0])-.05,0,.07)-V[:,1]),1),.012,.009,520)
    b=_bvh(s.L_('body','hips'))
    for a,y in((1.05,.92),(1.35,.76),(-1.0,.80),(-1.2,.98),(2.3,.95),(2.8,.78),(-2.4,.86),(-2.9,.99),(1.9,.70),(-1.75,.68)):
        u=A_([np.sin(a),0,np.cos(a)]);r=s.radio(y,a)+.056;c=A_([0,y,0])+u*r;G.append(planta(une(*[bola((.022*np.sin(t),.022*np.cos(t),0),[.015,.015,.005],8,5) for t in CI(5)]),c,tuple(u)));H.append(planta(bola((0,0,.003),[.010,.010,.005],8,5),c,tuple(u)))
    s.pieza('flores',une(*G),bl,s.rig('body'),1000);s.pieza('centros',une(*H),am,s.rig('body'),160);G=[]
    for a in np.linspace(-1.05,1.05,9):y=1.035-.040*np.cos(a*1.3);r=s.radio(y,a)+.026;G.append(bola((r*np.sin(a),y,r*np.cos(a)),[.017,.020,.014],10,7))
    s.pieza('conchas',une(*G),bl,s.rig('body'),360);s.calzon(TELA(s,'#1c8ca0','#106c80','#fff0d0'),.31,.69,.022,ar=.003,hol=.010);s.pieza('cordon',une(*[tubo([(0,.665,s.radio(.665,0)+.040),(k*.022,.630,s.radio(.64,0)+.050),(k*.028,.590,s.radio(.64,0)+.046)],.0065,6,arr=(0,0,1)) for k in(1,-1)]),bl,s.rig('hips'),70)
    s.botas(T('goma','#ffd83c','#e8b41c',rug=.4),T('goma','#fff6e4','#e4d4b8',rug=.5),.12,T('goma','#ff7c4c',rug=.4),1.10,1.06,.058,plat=.010)
    for q,k,m_ in(('L',1,na),('R',-1,T('goma','#1ca4b0',rug=.5))):s.aro2_('pulsera'+q,m_,es.P['fore_L']*.22+es.P['hand_L']*.78,s.dm,.045,.012,'fore_'+q,k)
    # bumeranes
    for q,k in(('R',-1),('L',1)):
        c,_=s.mano_(q);x,d,z=ejes((.10*k,.55,.75));A=s.rig('arm_'+q);C=[];w=.036
        Q=corta(A_([(0,-.13,0),(-.010,.05,0),(.0,.17,0),(.045,.255,0),(.13,.300,0),(.30,.315,0)]),24);Tn=np.gradient(Q,axis=0);Tn/=np.linalg.norm(Tn,axis=1)[:,None];N_=np.stack([-Tn[:,1],Tn[:,0]],1);ww=w*np.interp(np.linspace(0,1,24),[0,.06,.5,.94,1],[.45,.9,1.15,.9,.45]);P=np.vstack([Q[:,:2]+N_*ww[:,None],(Q[:,:2]-N_*ww[:,None])[::-1]])*[-k,1];g=tubo([tuple(p) for p in Q*[-k,1,1]],ww,12,arr=(0,0,1),plano=.34)
        s.pieza('bumeran'+q,planta(g,c,tuple(z),tuple(d)),T('laca','#f0a448','#c87c28',rug=.3),A,420)
        for j,(a0,a1,co) in enumerate(((13,14.6,'#ff5c4c'),(16.5,18,'#fff4e0'),(20,21.6,'#1ca4b0'))):i=[np.array([np.interp(t,range(24),Q[:,m]) for m in range(3)])*[-k,1,1] for t in np.linspace(a0,a1,4)];s.pieza('raya%d'%j+q,planta(tubo(i,np.interp(np.linspace(a0,a1,4),range(24),ww)*1.05,12,arr=(0,0,1),plano=.37),c,tuple(z),tuple(d)),T('laca',co,rug=.3,rel=0),A,120)
    s.fin()
def f_nara():
    es.PELO_D=-15;b_=A_([.10,.55,.75])-DM*(DM@A_([.10,.55,.75]));es.EJE['L']=(b_/np.linalg.norm(b_),DM);es.P['cuerda']=PU-DM*.085;tiro_(PU*[-1,1,1],'R');s=nuevo('nara','arco','#f4c8a4',rubor='#f08878');T=s.T;s.cuerpo_h(.96,.94,.92,.96,1.,.94);s.cara_j('#c8781c','#ffd86c','#a83c1c','pillo',pestaña=1,pecas=True,ojo=(.045,.062),cejas=(-.002,.013,.008),grueso=.009,barbi=.88)
    pe=T('pelaje','#d8542c','#b03c1c','#ffa45c',rel=.6,rug=.6);s.casquete(pe,1.60,1.20,lado=1.42);L=[]
    for az,x,l in zip(np.linspace(-.95,.95,9),(-.9,-.75,-.6,-.45,-.2,.35,.6,.8,.95),(.21,.20,.18,.16,.14,.16,.18,.20,.21)):L.append((az,.84,(x,-.7,.55),l,.054,.11))
    s.peina('flequillo',pe,L);s.peina('laterales',pe,[(k*1.25,.50,(k*.10,-1,.12),.34,.050,.02) for k in(1,-1)],caida=.2);L=[]
    for el,n,l in((.95,7,.34),(.45,8,.26)):
        for k,az in enumerate(np.linspace(pi-1.5,pi+1.5,n)):L.append((az,el,(-np.sin(az)*.5,-.8,-.4),l,.080,.03))
    s.peina('melena',pe,L);W=s.rig('head');P,R=perfil([(0,1.245,-.215),(.03,1.150,-.265),(.05,1.020,-.270),(.045,.880,-.265),(.04,.760,-.270)],[.060,.062,.058,.050,.040],22);G=[]
    for i in range(11):  # trenza
        t=i/10*21;c=A_([np.interp(t,range(22),P[:,j]) for j in range(3)]);r=np.interp(t,range(22),R);k=1 if i%2 else -1;G.append(bola(c+A_([k*r*.42,0,0]),[r*.78,r*1.02,r*.80],12,8))
    i_,j_=s.N.index('hair') if 'hair' in s.N else s.N.index('head'),s.N.index('head')
    def Wt(X):u=sua(1.27-X[:,1],0,.28);w=np.zeros((len(X),s.M));w[:,j_]+=1-u;w[:,i_]+=u;return w
    s.pieza('trenza',une(*G),pe,Wt,1500);s.pieza('lazot',une(aro(.034,.014),aro(.030,.010,.02)) and pon(aro(.040,.015),(.04,.745,-.270),(0,1,0)),TELA(s,'#3cb48c','#289070'),Wt,130);s.pieza('punta',tubo([(.04,.745,-.270),(.04,.690,-.275),(.045,.630,-.265)],[.030,.040,.004],10,arr=(0,0,1)),pe,Wt,130)
    ve=TELA(s,'#2c9c74','#1c7454','#fcd45c');cr=TELA(s,'#fff4dc','#e8d8b4');cu=CUERO(s,'#94582c','#6c3c1c');or_=DOR(s)
    # diadema de hojas
    G=[]
    for k in(1,-1):
        for j in range(4):
            p,n=s.sup(k*(.95+.24*j),.62+.02*j);d=A_([-k*.15*0+np.sin(k*(.95+.24*j))*.2,.9,-.55]);G.append(tubo([p+n*.026,p+n*.055+d*.035,p+n*.050+d*.080],[.010,.026,.002],8,arr=tuple(n),plano=.35))
    s.pieza('hojas',une(*G),T('goma','#74d05c','#48a43c','#c8f88c',rug=.45),W,420)
    s.camisa(cr,.60,1.08,1.40,.012);s.concha('corpiño',ve,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.62,.985+.35*np.clip(np.abs(V[:,0])-.03,0,.1)-V[:,1]),1),.026,.010,640);s.faldon('faldon',ve,.675,.42,.105,8,.012,.028,640);s.calzon(TELA(s,'#6c5040','#503828'),.14,.69,.010,ar=.001);s.botas(cu,T('cuero','#3c2414','#24140c',rug=.7),.28,cr,.98,1.,.062);s.cinto_h(cu,or_)
    s.banda_('bandolera',cu,[(.45,1.055),(.2,.98),(-.15,.86),(-.55,.76),(-1.2,.71),(-2.0,.76),(-2.8,.90),(-3.5,1.00),(-4.4,1.055),(-5.3,1.065)],.020,alza=.056);s.capa_h(TELA(s,'#247c5c','#185c44','#fcd45c'),1.04,.50,.13,1.25,TELA(s,'#fcd45c','#e0ac34'),6,.012,.030);s.aro_('cuello',ve,1.082,.034,.030,ondas=.10,h='body',tris=340)
    q=es.P['fore_L']*.45+es.P['hand_L']*.55
    for k,qq in((1,'L'),(-1,'R')):s.aro2_('brazal'+qq,cu,q,s.dm,.045,.026,'fore_'+qq,k,plano=1.6)
    s.pieza('carcaj',tubo([(.13,.76,-.215),(-.09,1.06,-.235)],[.046,.054],14,arr=(0,0,1)),cu,s.rig('body'),150);s.pieza('bocac',pon(aro(.055,.012),(-.09,1.06,-.235),(-.22,.30,-.02)),or_,s.rig('body'),110);d=A_([-.22,.30,-.02]);d/=np.linalg.norm(d);G=[];H=[]
    for u,v in((-.022,.012),(.018,.014),(0,-.020)):c=A_([-.09,1.06,-.235])+A_([u,0,v]);G.append(tubo([c,c+d*.12],.0065,6));H.append(tubo([c+d*.07,c+d*.10,c+d*.145],[.005,.022,.017],6,arr=(0,0,1),plano=.4))
    s.pieza('flechas',une(*G),T('cuero','#e8c890',rug=.6),s.rig('body'),90);s.pieza('plumillas',une(*H),T('goma','#ff7c5c',rug=.5),s.rig('body'),120)
    # arco recurvado
    m=s.puño;e=s.dm;d=A_([.10,.55,.75]);d-=e*(d@e);d/=np.linalg.norm(d);z=np.cross(d,e);A=s.rig('hand_L');Q=[(.0,-.42),(.055,-.385),(.010,-.30),(-.0,-.20),(.045,-.09),(.030,0),(.045,.09),(-.0,.20),(.010,.30),(.055,.385),(.0,.42)];Q=[(-.085,-.44),(-.135,-.385),(-.080,-.28),(-.020,-.17),(.015,-.075),(.0,0),(.015,.075),(-.020,.17),(-.080,.28),(-.135,.385),(-.085,.44)]
    C,R=perfil([m+e*a+d*b for a,b in Q],[.006,.012,.017,.021,.021,.019,.021,.021,.017,.012,.006],44);s.pieza('arco',tubo(C,R,10,arr=tuple(z),plano=1.),T('cuero','#b8743c','#8c5024',rug=.35),A,620);s.pieza('empuñadura',tubo([m-d*.045,m,m+d*.045],[.024,.026,.024],10,arr=tuple(z)),ve,A,90);s.pieza('adornosa',une(*[pon(aro(.024,.007),m+e*(-.020*1)+d*b,tuple(d)) for b in(-.17,.17)],bola(C[0],[.012]*3,8,6),bola(C[-1],[.012]*3,8,6)),or_,A,260);ia,ic=s.N.index('arma_L'),s.N.index('cuerda');cu_=[m-e*.085+d*t*.44 for t in np.linspace(-1,1,17)]
    def Wn(X):t=1-np.clip(np.abs((X-m)@d)/.44,0,1);w=np.zeros((len(X),s.M));w[:,ic]=t;w[:,ia]=1-t;return w
    s.luz(tubo(cu_,.0045,5,arr=tuple(z)),Wn,'#fff4d8',.6);f=es.P['tiro'];Z_=A_([0,0,1.]);s.luz(tubo([f,f+Z_*.52],.008,6,arr=(1,0,0)),'tiro','#e8c890',.35);s.luz(tubo([f+Z_*.51,f+Z_*.535,f+Z_*.61],[.010,.026,.001],7,arr=(1,0,0)),'tiro','#a8ffd0',.9);s.luz(une(*[tubo([f+Z_*.015+v*.006,f+Z_*.02+v*.034,f+Z_*.085+v*.030,f+Z_*.12+v*.005],[.004,.005,.005,.004],5,arr=tuple(v)) for v in(A_([1.,0,0]),A_([-.5,.86,0]),A_([-.5,-.86,0]))]),'tiro','#ff7c5c',.5);s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
