# Protagonistas, quinta tanda: látigo, escudo grande, yoyó, cañón de confeti, tirachinas, sartén, caña de pescar y abanicos.
from heroe import *
from fauna import _malla,_bvh,_caja
from heroes2 import ojitos,linea
from heroes3 import *
from heroes4 import ejes,aro,disco
PR=PU*[-1,1,1]
def pesos2(s,a,b,f):
    """Reparte cada vértice entre dos huesos según f(X) de 0 a 1."""
    i,j=s.N.index(a),s.N.index(b)
    def W(X):t=np.clip(f(X),0,1);w=np.zeros((len(X),s.M));w[:,i]=1-t;w[:,j]=t;return w
    return W
def mechones(n0,n1,filas):
    L=[]
    for el,n,l,w,sa in filas:
        for k,az in enumerate(np.linspace(pi-n0,pi+n1,n)):L.append((az+.1*np.sin(k*5.),el,(np.sin(az)*.5,-.8,np.cos(az)*.5),l*(1+.1*np.sin(k*4.)),w,sa))
    return L
def hocico(s,y,r=(.10,.07,.09),z=.16):return E_((0,y,z),r,.07)
def f_vera():
    d0=A_([.10,.55,.75]);d0/=np.linalg.norm(d0);p0=PR+d0*.17;C=[p0,p0+d0*.05+A_([-.02,.03,.02]),p0+A_([-.05,-.05,.11]),p0+A_([-.07,-.26,.10]),p0+A_([-.05,-.43,.06]),p0+A_([.0,-.555,.10]),p0+A_([.05,-.585,.20]),p0+A_([.02,-.59,.30])]
    Q=corta(A_(C),40);lo=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];lo/=lo[-1];im=int(np.argmin(np.abs(lo-.5)));es.PA['cuerda']='hand_R';es.P['cuerda']=Q[im].copy();es.P['tiro']=Q[-1].copy();es.PA['tiro']='hand_R'
    s=nuevo('vera','espada','#d89868',rubor='#e87c5c',osc='#6c3820');T=s.T;s.cuerpo_h(.96,.94,.94,.98,1.,.96);s.cara_j('#3c7c3c','#a8e87c','#4c2818','pillo',pestaña=1,pecas=True,cejas=(-.002,.014,.008),grueso=.009,barbi=.90)
    pe=T('pelaje','#5c3420','#3c2010','#a86c44',rel=.6,rug=.6);s.casquete(pe,1.60,1.20,lado=1.42);L=[]
    for az,x,l in zip(np.linspace(-.95,.95,8),(-.9,-.7,-.5,.3,.5,.7,.85,.95),(.20,.18,.16,.14,.16,.18,.20,.20)):L.append((az,.72,(x,-.7,.5),l,.052,.10))
    s.peina('flequillo',pe,L);s.peina('laterales',pe,[(k*1.25,.42,(k*.12,-1,.10),.28,.048,.02) for k in(1,-1)],caida=.2);s.peina('melena',pe,mechones(1.4,1.4,((.55,8,.30,.080,.05),(.15,7,.22,.070,.05))))
    # sombrero de exploradora
    W=s.rig('head');cu=CUERO(s,'#a8703c','#7c4c24');n=56;L=[]
    for r,y in((.001,1.900),(.10,1.905),(.185,1.885),(.232,1.800),(.268,1.690),(.285,1.655)):L.append([(r*np.sin(a)*(1-.10*np.exp(-((y-1.89)/.05)**2)*np.cos(a)**2),y-.045*np.exp(-(np.sin(a)*r/.05)**2)*(r<.2)-.05*np.cos(a)*0,r*np.cos(a)-.030) for a in CI(n)])
    for r,y in((.36,1.640),(.44,1.650),(.465,1.662)):L.append([(r*np.sin(a),y+.055*np.sin(a)**2*(r/.465)**3-.030*np.cos(a)**2*(r/.465),r*np.cos(a)*.98-.030) for a in CI(n)])
    g=anillos(L);c=np.cross(A_(g[0][n*2])-g[0][n],A_(g[0][n+1])-g[0][n]);g=g if c[1]>0 else gira(g);V=A_(g[0]);s.pieza('sombrero',une((V,g[1],g[2]),(V-A_([0,.014,0]),[f[::-1] for f in g[1]],[f[::-1] for f in g[2]])),cu,W,1300);s.pieza('cintah',tubo([(.272*np.sin(a),1.700,.272*np.cos(a)-.030) for a in CI(40)],.020,8,True,plano=1.5),TELA(s,'#3c2c24','#281c14'),W,300)
    # camisa remangada, chaleco, pañuelo, pantalón, botas altas y correas
    cr=TELA(s,'#fbeed4','#e4d0a8');ca=TELA(s,'#b8864c','#8c6030','#f0cc84');ro=TELA(s,'#e8483c','#bc2c28');cu2=CUERO(s,'#6c3c20','#44240f');or_=DOR(s);s.camisa(cr,.60,1.08,1.05,.014);s.concha('chaleco',ca,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.60,1.050-V[:,1]),np.where(V[:,2]>0,np.abs(V[:,0])-.030-.25*np.clip(V[:,1]-.80,0,1),1)),.026,.012,760)
    s.aro_('panuelo',ro,1.078,.040,.032,ondas=.14,h='body',tris=360);z=s.radio(1.03,0);s.pieza('nudop',une(*[tubo([(0,1.050,z+.034),(k*.028,1.010,z+.040),(k*.045,.965,z+.026)],[.016,.026,.004],8,arr=(0,0,1),plano=.4) for k in(1,-1)],bola((0,1.052,z+.036),[.020]*3,10,7)),ro,s.rig('body'),220)
    s.calzon(TELA(s,'#5c6c44','#404c30'),.14,.69,.012,ar=.002,hol=.003);s.botas(cu2,T('cuero','#2c1a10','#1c100a',rug=.7),.30,cu,1.,1.02,.064);s.cinto_h(cu2,or_);s.bolsa(cu,or_,-1.3);s.banda_('correa',cu2,[(.45,1.055),(.2,.98),(-.15,.86),(-.55,.76),(-1.2,.71),(-2.0,.76),(-2.8,.90),(-3.5,1.00),(-4.4,1.055),(-5.3,1.065)],.017,alza=.050);s.guante_(cu2,1.70,dedos=True)
    # látigo: mango trenzado y correa que se estira
    x,d,z=ejes((.10,.55,.75));A=s.rig('arm_R');s.pieza('mango',une(tubo([PR-d*.07,PR+d*.17],[.021,.019],10,arr=tuple(z)),bola(PR-d*.075,[.028]*3,10,8)),cu2,A,170);s.pieza('anillos',une(*[pon(aro(.022,.007,h),PR,tuple(d)) for h in(.075,.115,.165)]),or_,A,260);ia,ic,it=(s.N.index(k) for k in('arma_R','cuerda','tiro'));kd=lambda X:lo[np.argmin(np.linalg.norm(X[:,None]-Q[None],axis=2),1)]
    def Wl(X):
        t=kd(np.asarray(X,float));w=np.zeros((len(X),s.M));a=np.clip(1-t*2,0,1);b=np.clip(t*2-1,0,1);w[:,ia]=a;w[:,it]=b;w[:,ic]=1-a-b;return w
    s.luz(tubo([tuple(q) for q in Q],np.linspace(.0165,.007,40),7,arr=(1,0,0)),Wl,'#8c4c24',.12);s.luz(tubo([Q[-1],Q[-1]+(Q[-1]-Q[-2])*1.5,Q[-1]+(Q[-1]-Q[-2])*5],[.007,.022,.001],7,arr=(0,1,0)),'tiro','#ff5c3c',.7);s.fin()
def f_quela():
    n0=A_([.40,.06,.91]);n0/=np.linalg.norm(n0);es.EJE['L']=(n0,A_([0,1.,0]));s=nuevo('quela','punos','#7cc46c');T=s.T;s.cuerpo_h(1.10,1.,1.04,1.04,1.14,1.12);s.cy=1.40;W=s.rig('head');ve=T('goma','#84cc6c','#5ca448','#e8f0b0',rug=.4,rel=.10);s.cuerpo2(ve)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.085,.10,.05),E_((0,1.410,-.01),(.260,.225,.245),.10),E_((0,1.335,.150),(.160,.095,.125),.08)],ve,1700);bordea(o,sua(1.330-V[:,1],-.02,.03)*(V[:,2]>-.02));mofletes(o,V,.185,1.350,.036,.024);cuentas(s,.108,1.452,.034,1.35);sonrisa(s,.066,1.318,.022,.0075,'#2c5424');s.pieza('nares',une(*[bola((k*.026,1.392,s.zf(k*.026,1.392)),[.006,.005,.004],8,5) for k in(1,-1)]),T('laca','#2c5424',rug=.5),W,40)
    or_=DOR(s);ac=ACERO(s);az=T('laca','#3c6cc8','#28489c',rug=.35,rel=.05)
    # casco abierto con penacho
    g=torneado([(.300,1.500),(.312,1.510),(.300,1.580),(.255,1.680),(.160,1.755),(.001,1.785)],48);V=A_(g[0]);V[:,2]=V[:,2]*.95-.02;s.pieza('casco',(V,g[1],g[2]),ac,W,700);s.pieza('bordec',tubo([(.310*np.sin(a),1.505,.310*np.cos(a)*.95-.02) for a in CI(44)],.016,8,True),or_,W,420);s.pieza('cresta',tubo([(0,1.52+.27*np.sin(t),.28*np.cos(t)-.02) for t in np.linspace(.08,2.6,18)],.017,8,arr=(1,0,0)),or_,W,220);ro=T('pelaje','#f0483c','#bc2c28','#ff9c7c',rel=.6);G=[]
    for i in range(7):t=.55+i*.30;p=A_([0,1.52+.285*np.sin(t),.295*np.cos(t)-.02]);u=A_([0,np.sin(t),np.cos(t)]);G.append(tubo([p-u*.01,p+u*.075+A_([0,.0,-.015]),p+u*.13+A_([0,-.01,-.070]),p+u*.14+A_([0,-.05,-.13])],[.022,.036,.028,.003],8,arr=(1,0,0),plano=1.1))
    s.pieza('penacho',une(*G),ro,W,620)
    # caparazón a la espalda, plastrón, hombreras y faldar
    ca=T('cuero','#a8743c','#74481c','#e8b868',rug=.55,rel=.3);c0=A_([0,.86,-.075]);g=torneado([(.001,.150),(.10,.142),(.17,.112),(.215,.060),(.232,.0),(.215,-.012),(.001,-.012)],40);V=A_(g[0]);a=np.arctan2(V[:,0],V[:,2]);V[:,1]+=.010*np.cos(a*6)*np.clip(np.hypot(V[:,0],V[:,2])/.2,0,1)*(V[:,1]>.02);V[:,2]*=1.22;s.pieza('caparazon',planta((V,g[1],g[2]),tuple(c0),(0,-.05,-1),(1,0,0)) if 0 else pon((V[:,[0,1,2]],g[1],g[2]),c0,(0,.04,-1),(0,1,0)),ca,s.rig('body'),760)
    G=[]
    for r,n in((0,1),(.128,6)):
        for i in range(n):b=2*pi*i/n;y=.150-.016*(r>0);G.append(pon(torneado([(.052,-.004),(.050,.010),(.032,.019),(.001,.021)],6),c0+A_([r*np.sin(b),r*np.cos(b)*1.18,-y+.002]),(np.sin(b)*(r>0)*.55,np.cos(b)*(r>0)*.55,-1),(0,1,.01)))
    s.pieza('placas',une(*G),T('cuero','#dca050','#a86c2c',rug=.5),s.rig('body'),340);s.pieza('orlac',tubo([(.228*np.sin(a),.86+.278*np.cos(a),-.078) for a in CI(48)],.020,8,True,arr=(0,0,1)),T('cuero','#f0d090','#c89c54',rug=.5),s.rig('body'),420)
    s.concha('plastron',T('cuero','#f4dc9c','#d0ac64',rug=.5,rel=.2),s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.60,1.03-V[:,1]),np.where(V[:,2]>0,.115-np.abs(V[:,0]),-1)),.026,.014,420);s.hombreras(ac,or_,.084);s.aro_('pan',az and TELA(s,'#3c6cc8','#28489c'),1.080,.044,.036,ondas=.10,h='body',tris=400);s.cinto_h(CUERO(s),or_);s.faldon('faldar',TELA(s,'#3c6cc8','#28489c','#fcd45c'),.675,.47,.075,6,.008,.034,520);s.calzon(TELA(s,'#4c4460','#343046'),.24,.55,.010,ar=.002);s.botas(ac,T('cuero','#2c2430',rug=.6),.20,or_,1.14,1.12,.064)
    for q,k in(('L',1),('R',-1)):s.aro2_('brazal'+q,ac,es.P['fore_L']*.45+es.P['hand_L']*.55,s.dm,.050,.030,'fore_'+q,k,plano=1.7)
    # escudo: casi tan grande como ella
    A=s.rig('arm_L');u=A_([0,1.,0]);u-=n0*(u@n0);u/=np.linalg.norm(u);c=PU+n0*.055;P=[(0,.35),(.13,.325),(.245,.270),(.255,.10),(.225,-.07),(.15,-.22),(0,-.345),(-.15,-.22),(-.225,-.07),(-.255,.10),(-.245,.270),(-.13,.325)];Q=corta(A_([(a,b,0) for a,b in P+[P[0]]]),49)[:-1]
    def cup(r,h):return [tuple(A_([q[0]*r,q[1]*r,h-.055*(r*np.linalg.norm(q)/.35)**2])) for q in Q]
    g=anillos([cup(.001,.055),cup(.35,.055),cup(.7,.055),cup(.97,.055)]);V=A_(g[0]);t=np.cross(V[48*2+5]-V[48+5],V[48+6]-V[48+5]);g=g if t[2]>0 else gira(g);V=A_(g[0]);o=s.pieza('escudo',planta(une((V,g[1],g[2]),(V-A_([0,0,.018]),[f[::-1] for f in g[1]],[f[::-1] for f in g[2]])),c,tuple(n0),tuple(u)),az,A,900)
    s.pieza('marcoe',planta(tubo([(p[0],p[1],p[2]-.004) for p in cup(1.,.055)],.021,9,True,arr=(0,0,1)),c,tuple(n0),tuple(u)),or_,A,620);s.pieza('nervio',planta(une(tubo([(0,.33,.004),(0,.1,.052),(0,-.1,.052),(0,-.32,.004)],.013,7,arr=(1,0,0)),tubo([(-.235,.13,.024),(0,.13,.052),(.235,.13,.024)],.013,7,arr=(0,1,0))),c,tuple(n0),tuple(u)),or_,A,260)
    s.pieza('emblema',planta(une(torneado([(.090,.0),(.086,.018),(.050,.034),(.001,.038)],6) if 0 else (lambda g:(A_(g[0])[:,[0,2,1]]*[1,-1,1]+A_([0,.0,.052]),g[1],g[2]))(torneado([(.001,-.002),(.092,-.002),(.086,.018),(.050,.032),(.001,.036)],6))),c,tuple(n0),tuple(u)),T('cuero','#7cd45c','#4ca434',rug=.3),A,120);s.pieza('asae',tubo([PU+u*.075+n0*.045,PU+u*.06,PU-u*.06,PU-u*.075+n0*.045],.016,8,arr=tuple(n0)),CUERO(s),A,110);s.fin()
def f_gigi():
    tiro_(PR+A_([.0,-.27,.03]),'R',oculto=False);s=nuevo('gigi','espada','#f0c090',rubor='#f08878',osc='#7c3c24');T=s.T;s.cuerpo_h(.94,.92,.92,.96,1.,.96);s.cara_j('#5c3ca8','#c8a0ff','#2c1c3c','risa',pestaña=1,cejas=(.002,.012,.006),grueso=.008,barbi=.90)
    pe=T('pelaje','#2c2440','#1c162c','#6c5ca0',rel=.6,rug=.5);s.casquete(pe,1.60,1.20,lado=1.42);s.peina('flequillo',pe,[(az,.80,(x,-.8,.5),l,.060,.06) for az,x,l in zip(np.linspace(-.9,.9,8),(-.3,-.2,-.1,-.05,.05,.1,.2,.3),(.20,.19,.18,.18,.18,.18,.19,.20))]);s.peina('nuca',pe,mechones(1.3,1.3,((.70,8,.22,.080,.05),(.25,8,.18,.070,.05))))
    W=s.rig('head');G=[];H=[]  # dos coletas altas con bolas de color
    for k in(1,-1):
        p,n=s.sup(k*1.25,.75);b=p+n*.05;G+=[tubo([b,b+A_([k*.075,.035,-.02]),b+A_([k*.13,-.06,-.03]),b+A_([k*.115,-.20,-.02]),b+A_([k*.150,-.30,.01])],[.030,.066,.072,.050,.004],12,arr=(0,0,1))];H+=[bola(b+A_([k*.012,.02,.03]),[.030]*3,12,8),bola(b+A_([k*.012,.02,-.04]),[.030]*3,12,8)]
    s.pieza('coletas',une(*G),pe,s.rig('hair') if 'hair' in s.N else W,700);s.pieza('gomas',une(*H),T('laca','#ff5c8c','#dc3c6c',rug=.2,rel=0),W,320)
    # visera, sudadera corta de dos colores, falda pantalón, medias a rayas y zapatillas
    am=TELA(s,'#ffd03c','#e8a81c');tu=TELA(s,'#2cb4b0','#1c8884','#fff0d0');bl=TELA(s,'#fff8ec','#e8dcc8');ro=TELA(s,'#ff5c8c','#dc3c6c');s.camisa(tu,.62,1.08,1.50,.026,.014,2000,None,'sudadera',.003);s.aro_('capucha',am,1.075,.058,.046,ondas=.05,h='body',tris=460,inc=-.03);s.aro_('bajo',am,.655,.020,.026,ondas=.0,h='body',tris=300,plano=1.4);z=s.radio(.89,0)+.036
    s.pieza('estrella',planta(placa([(.066*(1 if i%2==0 else .46)*np.sin(i*pi/5),.066*(1 if i%2==0 else .46)*np.cos(i*pi/5)) for i in range(10)],.007),(0,.890,z),(0,.05,1),(0,1,0)),am,s.rig('body'),90)
    for q,k in(('L',1),('R',-1)):
        for j,t in enumerate((.30,.52)):p=es.P['fore_L']*(1-t)+es.P['hand_L']*t;s.aro2_('raya%d'%j+q,(am,ro)[j],p,s.dm,.052-.004*j,.013,'fore_'+q,k,plano=1.3)
    s.pieza('cordones',une(*[tubo([(k*.030,1.045,s.radio(1.045,0)+.060),(k*.036,1.00,s.radio(1.0,0)+.052),(k*.038,.955,s.radio(.955,0)+.044)],.0065,6,arr=(0,0,1)) for k in(1,-1)]),bl,s.rig('body'),80);s.faldon('falda',ro,.665,.44,.10,10,.012,.030,620);s.calzon(TELA(s,'#3c3454','#28223c'),.36,.56,.008,ar=.001)
    x0=es.P['leg_L']*0;G={}
    for q,k in(('L',1),('R',-1)):
        for j in range(3):p=es.P['shin_L']*(1-.18-.20*j)+es.P['foot_L']*(.18+.20*j);s.aro2_('media%d'%j+q,(bl,tu,bl)[j],p,(0,-1,0),.054-.003*j,.012,'shin_'+q,k,plano=1.5)
    s.botas(ro,bl,.12,am,1.04,1.04,.056,plat=.016)
    # yoyó
    c=es.P['tiro'];mi=lambda k:torneado([(.001,.004),(.030,.006),(.070,.016),(.086,.030),(.084,.046),(.060,.054),(.001,.056)],32);A=lambda X:np.tile(np.eye(s.M)[s.N.index('tiro')],(len(X),1));s.pieza('yoyo',une(*[pon(mi(k),c,(k,0,0)) for k in(1,-1)]),T('laca','#ff4c5c','#d42c40',rug=.15,rel=0),A,560);s.pieza('yoyoeje',tubo([c-A_([.01,0,0]),c+A_([.01,0,0])],.020,10,arr=(0,1,0)),ACERO(s),A,40)
    for k in(1,-1):s.luz(pon(placa_e(.048,.006),c+A_([k*.055,0,0]),(k,0,0)) if 0 else planta(placa([(.044*(1 if i%2==0 else .46)*np.sin(i*pi/5),.044*(1 if i%2==0 else .46)*np.cos(i*pi/5)) for i in range(10)],.004),c+A_([k*.056,0,0]),(k,0,0),(0,1,0)),'tiro','#ffe05c',.8)
    s.luz(tubo([PR+(c-PR)*t for t in np.linspace(0,1,14)],.0045,5,arr=(1,0,0)),pesos2(s,'arma_R','tiro',lambda X:(np.asarray(X)-PR)@(c-PR)/((c-PR)@(c-PR))),'#fffaf0',.5);s.pieza('anilloy',tubo([PR+A_([.020*np.cos(a),.0,.020*np.sin(a)]) for a in CI(12)],.006,6,True),DOR(s),s.rig('arm_R'),70);s.fin()
def f_confi():
    u_=A_([0,1.,0])-DM*DM[1];u_/=np.linalg.norm(u_);es.EJE['L']=(DM,u_);c=PU+u_*.075;tiro_(c+DM*.30,'L',DM,u_);s=nuevo('confi','arco','#ff7cac');T=s.T;s.cuerpo_h(1.06,.98,1.,.96,1.10,1.10);s.cy=1.42;W=s.rig('head');CO=('#ff5c94','#ffc83c','#3cc4d8','#8cd44c','#a87ce8');PA_=[T('lana',a,None,rel=.5,rug=.85,esc=.05) for a in CO];s.cuerpo2(T('lana','#ff8cb8','#e8689c',rel=.4,rug=.85,esc=.05))
    # burrito de papel: cada banda de flecos es de un color
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.07,.10,.05),E_((0,1.450,-.03),(.235,.215,.225),.10),C_((0,1.390,.08),(0,1.330,.215),.150,.125,.09)],PA_[0],1500);cen=A_([0,1.42,0])
    for j,(y,m) in enumerate(((1.30,1),(1.375,2),(1.45,3),(1.525,4),(1.60,1))):
        G=[];n=30
        for a in np.linspace(.72 if y<1.55 else .0,2*pi-(.72 if y<1.55 else .0),n,endpoint=y<1.55):
            u=A_([np.sin(a),0,np.cos(a)]);h=s.Bv.ray_cast(Vector((0,y,-.03))+Vector(u)*2,Vector(-u))
            if h[0] is None:continue
            p=A_(h[0]);t=A_([u[2],0,-u[0]]);G.append(tubo([p+A_([0,.018,0])-u*.006,p+u*.016,p+u*.024-A_([0,.045,0])],[.022,.028,.022],6,arr=tuple(u),plano=.22))
        s.pieza('fleco%d'%j,une(*G),PA_[m],W,560)
    for k in(1,-1):
        s.pieza('oreja%d'%k,tubo([(k*.110,1.620,-.05),(k*.165,1.760,-.06),(k*.190,1.900,-.05),(k*.185,1.960,-.03)],[.045,.066,.045,.006],12,arr=(0,0,1),plano=.5),PA_[2 if k>0 else 1],W,280);s.pieza('orejai%d'%k,tubo([(k*.125,1.660,-.018),(k*.166,1.765,-.026),(k*.186,1.870,-.026)],[.020,.036,.014],8,arr=(0,0,1),plano=.35),PA_[0],W,110)
    cr=T('lana','#fff0d8','#e8d0a8',rel=.4,rug=.8);g=bola((0,1.325,.235),[.135,.098,.105],24,14);s.pieza('morro',g,cr,W,420);bm=arbol(g);z0=s.zf
    def zf(x,y,_=None):r=bm.ray_cast(Vector((x,y,3)),Vector((0,0,-1)));return max(z0(x,y),r[0][2] if r[0] is not None else 0)
    s.zf=zf;cuentas(s,.098,1.478,.034,1.4);risa(s,.052,.036,1.318);s.pieza('nares',une(*[bola((k*.040,1.372,zf(k*.040,1.372)),[.011,.008,.005],9,6) for k in(1,-1)]),T('laca','#8c4c3c',rug=.5,rel=0),W,50)
    G=[[],[]]  # crin de papel
    for i in range(9):t=.25+i*.30;p=A_([0,1.45+.215*np.sin(t),-.03+.225*np.cos(t)]);u=A_([0,np.sin(t),np.cos(t)]);G[i%2].append(tubo([p-u*.01,p+u*.055,p+u*.105+A_([.012*(-1)**i,0,-.02])],[.026,.032,.012],8,arr=(1,0,0),plano=.9))
    s.pieza('crin0',une(*G[0]),PA_[4],W,300);s.pieza('crin1',une(*G[1]),PA_[1],W,300)
    # cuerpo de flecos: cada faldón, un color
    for j,(y0,y1,m,v) in enumerate(((1.075,.955,1,.055),(.985,.865,2,.050),(.895,.775,3,.050),(.805,.685,4,.050),(.715,.560,0,.065))):s.faldon('banda%d'%j,PA_[m],y0,y1,v,15,.007,.018+.004*(4-j),460)
    for q,k in(('L',1),('R',-1)):
        for j,m in enumerate((1,2,3)):t=.25+.30*j;p=es.P['arm_L']*(1-t)+es.P['fore_L']*t;s.aro2_('manga%d'%j+q,PA_[m],p,es.P['fore_L']-es.P['arm_L'],.058-.003*j,.022,brazo(s,q),k,plano=1.2)
    s.calzon(PA_[2],.16,.57,.014,ar=.004,hol=.006);s.botas(PA_[4],T('goma','#fff4e4','#e0d0b8',rug=.5),.14,PA_[1],1.14,1.08,.062);s.aro_('lazoc',DOR(s),1.085,.018,.040,h='body',tris=260)
    # cañón de confeti
    d=DM;u=u_;A=s.rig('hand_L');ro=T('laca','#ff4c6c','#d02c4c',rug=.2,rel=0);bl=T('laca','#fff8ec','#ece0d0',rug=.25,rel=0);s.pieza('canon',pon(torneado([(.001,-.17),(.050,-.165),(.066,-.13),(.068,-.02),(.062,.10),(.075,.24),(.096,.31),(.100,.325),(.088,.325),(.060,.22),(.001,.20)],36),c,tuple(d)),ro,A,620);s.pieza('rayas',une(*[pon(aro(r,.013,h,32),c,tuple(d)) for r,h in((.066,-.10),(.066,.0),(.070,.17),(.096,.318))]),bl,A,700);s.pieza('mangoc',tubo([c-u*.05,PU,PU-u*.055-d*.012],[.026,.024,.026],9,arr=tuple(d)),CUERO(s),A,110);s.pieza('estrellas',une(*[planta(placa([(.026*(1 if i%2==0 else .46)*np.sin(i*pi/5),.026*(1 if i%2==0 else .46)*np.cos(i*pi/5)) for i in range(10)],.005),c+d*.085+n*.064,tuple(n),tuple(d)) for n in(u,np.cross(u,d),-np.cross(u,d))]),DOR(s),A,180)
    q=es.P['tiro'];r_=np.random.RandomState(3)
    for m,co in enumerate(CO):
        G=[]
        for i in range(5):v=r_.normal(size=3)*[.045,.045,.055];n=r_.normal(size=3);G.append(planta(caja_((0,0,0),.017,.003,.011,.3,6),q+v,tuple(n/np.linalg.norm(n))))
        s.luz(une(*G),'tiro',co,.8)
    s.fin()
def f_nuez():
    b_=A_([.10,.55,.75])-DM*(DM@A_([.10,.55,.75]));b_/=np.linalg.norm(b_);es.EJE['L']=(b_,DM);h_=PU+b_*.15;es.P['cuerda']=h_-DM*.085;tiro_(PR,'R');s=nuevo('nuez','arco','#d8783c',cola=True);T=s.T;s.cuerpo_h(.96,.92,.92,.92,1.04,1.02);s.cy=1.40;W=s.rig('head');pe=T('pelaje','#d87838','#a8501c','#fff0d4',rel=.7,rug=.8);cr=T('pelaje','#fff0d4','#e8d0a4',rel=.5,rug=.8);s.cuerpo2(pe)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.07,.095,.05),E_((0,1.405,-.01),(.262,.225,.235),.10),E_((.095,1.330,.105),(.115,.088,.115),.07,1),E_((0,1.345,.155),(.080,.060,.090),.06),C_((.150,1.560,-.03),(.200,1.700,-.04),.070,.020,.05,(1,1,.6),1)],pe,1800);bordea(o,sua(1-np.sqrt((V[:,0]/.150)**2+((V[:,1]-1.320)/.085)**2),0,.35)*(V[:,2]>.05));[s.disco_('mof%d'%k,(k*.178,1.352),(.028,.018),T('laca','#ff9c8c',rug=.6,rel=0),.003) for k in(1,-1)];cuentas(s,.106,1.440,.036,1.35)
    s.pieza('nariz',bola((0,1.378,s.zf(0,1.378)+.004),[.024,.017,.015],14,9),T('laca','#4c2818',rug=.2,rel=0),W,90);sonrisa(s,.036,1.336,.013,.0055,'#6c3420');z=s.zf(0,1.318);s.pieza('dientes',une(*[caja_((k*.0105,1.314,z+.002),.0095,.006,.015,.5,16) for k in(1,-1)]),T('hueso','#fffdf4',rug=.25),W,60)
    s.pieza('mechones',une(*[tubo([(k*.200,1.690,-.04),(k*.220,1.755,-.045),(k*.215,1.815,-.03)],[.020,.018,.002],8,arr=(0,0,1)) for k in(1,-1)]),T('pelaje','#8c3c14','#6c2c0c',rel=.5),W,120)
    s.pieza('gorrilla',(lambda g:(A_(g[0])*[1,1,1]+A_([0,0,-.02]),g[1],g[2]))(torneado([(.150,1.592),(.158,1.600),(.140,1.645),(.090,1.672),(.001,1.680)],36)),TELA(s,'#3c8c5c','#28683f','#fcd45c'),W,360);s.pieza('rabito',tubo([(0,1.675,-.02),(.01,1.715,-.03),(.03,1.735,-.05)],[.016,.012,.010],8,arr=(0,0,1)),T('cuero','#7c5030',rug=.7),W,60)
    # cola enorme en espiral
    i,j=s.N.index('cape'),s.N.index('cape2');C=[(0,.60,-.10),(0,.56,-.24),(0,.66,-.36),(0,.86,-.40),(0,1.06,-.36),(0,1.20,-.40),(0,1.22,-.52),(0,1.12,-.55)];P,R=perfil([A_(p) for p in C],[.045,.085,.125,.140,.130,.110,.075,.010],34);h=np.linspace(0,1,34)
    def Wq(X):t=np.clip((np.min(np.where(np.linalg.norm(np.asarray(X)[:,None]-P[None],axis=2)<=np.linalg.norm(np.asarray(X)[:,None]-P[None],axis=2).min(1)[:,None]+1e-9,h[None],9),1)-.12)/.30,0,1);w=np.zeros((len(X),s.M));w[:,i]=1-t;w[:,j]=t;return w
    o=s.pieza('cola',tubo(P,R,18,arr=(1,0,0)),pe,Wq,900);s.pieza('colac',tubo(P[14:-1]+A_([0,.0,.0])+np.stack([np.zeros(19),np.linspace(.01,.06,19),np.linspace(-.05,.0,19)],1),R[14:-1]*.80,14,arr=(1,0,0)),cr,Wq,420)
    ve=TELA(s,'#3c8c5c','#28683f','#fcd45c');cu=CUERO(s,'#94582c','#6c3c1c');or_=DOR(s);am=TELA(s,'#fcd45c','#e0ac34');s.camisa(am,.60,1.075,.95,.012);s.concha('chaleco',ve,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.62,1.055-V[:,1]),np.where(V[:,2]>0,np.abs(V[:,0])-.020-.25*np.clip(V[:,1]-.85,0,1),1)),.024,.012,720);s.cinto_h(cu,or_);s.bolsa(cu,or_,-1.2);s.bolsa(cu,or_,1.3) if 0 else None
    G=[];H=[]
    for q in((-.150,.665,.110),(-.115,.672,.140),(-.165,.690,.075)):q=A_(q);G.append(bola(q,[.024,.026,.024],10,8));H.append(bola(q+A_([0,.016,0]),[.027,.016,.027],10,6))
    s.pieza('bellotas',une(*G),T('cuero','#d89c50','#a8702c',rug=.35),s.rig('hips'),220);s.pieza('gorros',une(*H),T('cuero','#7c4c28','#543014',rug=.7),s.rig('hips'),180);s.calzon(TELA(s,'#7c5c3c','#5c4028'),.30,.69,.014,ar=.002,hol=.006);s.botas(cu,T('cuero','#3c2414',rug=.7),.15,cr,1.06,1.06,.058)
    # tirachinas: horquilla en Y, gomas que se tensan y bellota
    m=PU;d=b_;e=DM;x=np.cross(d,e);A=s.rig('hand_L');ma=T('cuero','#a8703c','#7c4c24',rug=.5);t1,t2=(m+d*.15+x*k*.075 for k in(1,-1));s.pieza('horquilla',une(tubo([m-d*.085,m+d*.045],[.022,.024],10,arr=tuple(e)),*[tubo([m+d*.035,m+d*.075+x*k*.035,m+d*.115+x*k*.066,m+d*.170+x*k*.076],[.024,.022,.019,.018],10,arr=tuple(e)) for k in(1,-1)]),ma,A,420);s.pieza('ataduras',une(*[pon(aro(.020,.007),t,tuple(d)) for t in(t1,t2)],pon(aro(.025,.009),m+d*.04,tuple(d))),TELA(s,'#f0483c','#cc3028'),A,240)
    q=es.P['cuerda'];f=lambda X:1-np.clip(np.abs((np.asarray(X)-q)@x)/.075,0,1)
    for t in(t1,t2):s.luz(tubo([t+(q-t)*a for a in np.linspace(0,1,9)],.0075,5,arr=tuple(d)),pesos2(s,'arma_L','cuerda',f),'#ff8c5c',.35)
    s.luz(bola(q,[.022,.022,.022],10,6),'cuerda','#8c5434',.15);g=es.P['tiro'];s.luz(bola(g,[.036,.036,.040],12,9),'tiro','#ffb84c',.6);s.luz(bola(g-A_([0,0,.022]),[.040,.040,.024],12,6),'tiro','#8c5430',.25);s.fin()
def f_mapi():
    d0=A_([.10,.55,.75]);d0/=np.linalg.norm(d0);x0,_,z0_=ejes(d0);c=PR+d0*.40;tiro_(c-z0_*-.018,'R');s=nuevo('mapi','martillo','#8c94a4',cola=True);T=s.T;s.cuerpo_h(1.10,.98,1.,.94,1.14,1.10);s.cy=1.40;W=s.rig('head');gr=T('pelaje','#8c94a8','#646c80','#e8ecf4',rel=.7,rug=.8);os_=T('pelaje','#3c3c4c','#282834',rel=.6,rug=.8);cr=T('pelaje','#f4f4f8','#d0d4dc',rel=.5,rug=.8);s.cuerpo2(gr)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.07,.10,.05),E_((0,1.400,-.01),(.285,.225,.240),.10),E_((.115,1.330,.085),(.125,.090,.115),.07,1),E_((0,1.330,.165),(.088,.064,.095),.06),C_((.180,1.540,-.03),(.235,1.640,-.04),.078,.040,.05,(1,1,.6),1)],gr,1800);bordea(o,sua(1-np.sqrt((V[:,0]/.140)**2+((V[:,1]-1.325)/.080)**2),0,.35)*(V[:,2]>.05))
    for k in(1,-1):s.disco_('antifaz%d'%k,(k*.125,1.422),(.090,.062),os_,.004,m=6,n=30)
    for k in(1,-1):s.disco_('ceja%d'%k,(k*.120,1.500),(.060,.018),cr,.004)
    zf=s.zf;s.zf=lambda x,y,b=None:zf(x,y)+.004;cuentas(s,.112,1.425,.033,1.35);s.pieza('nariz',bola((0,1.364,s.zf(0,1.364)+.004),[.028,.020,.017],14,9),T('laca','#241c24',rug=.15,rel=0),W,90);sonrisa(s,.050,1.305,.019,.0065,'#3c2c34')
    s.pieza('orejai',une(*[tubo([(k*.188,1.555,.012),(k*.226,1.625,-.004)],[.036,.020],9,arr=(0,0,1),plano=.35) for k in(1,-1)]),os_,W,110)
    # gorro de cocinero
    bl=TELA(s,'#fffaf2','#e4dcd0');n=48;s.pieza('banda',torneado([(.205,1.575),(.212,1.585),(.212,1.680),(.200,1.690)],44),bl,W,240);L=[]
    for r,y in((.195,1.670),(.255,1.720),(.285,1.790),(.265,1.860),(.17,1.905),(.001,1.915)):L.append([(r*(1+.07*np.cos(a*7))*np.sin(a),y,r*(1+.07*np.cos(a*7))*np.cos(a)-.02) for a in CI(n)])
    g=anillos(L);t=np.cross(A_(g[0][n*2])-g[0][n],A_(g[0][n+1])-g[0][n]);g=g if t[2]>0 else gira(g);s.pieza('gorro',g,bl,W,820)
    # chaquetilla cruzada, delantal, pañuelo y zuecos
    ro=TELA(s,'#f0483c','#c42c28');s.camisa(bl,.60,1.08,1.42,.020,.013,1900,None,'chaquetilla',.002);G=[]
    for y in(.98,.90,.82):
        for k in(1,-1):G.append(bola((k*.052,y,s.radio(y,.35*k)+.026),[.013,.013,.009],10,6))
    s.pieza('botones',une(*G),T('laca','#2c2c3c',rug=.2,rel=0),s.rig('body'),220);s.aro_('panuelo',ro,1.080,.042,.034,ondas=.12,h='body',tris=380);z=s.radio(1.04,0);s.pieza('nudop',une(*[tubo([(0,1.052,z+.036),(k*.034,1.015,z+.042),(k*.052,.975,z+.030)],[.016,.027,.004],8,arr=(0,0,1),plano=.4) for k in(1,-1)],bola((0,1.054,z+.040),[.021]*3,10,7)),ro,s.rig('body'),220);s.faldon('delantal',ro,.720,.40,.05,4,.004,.036,520,a0=-1.35,a1=1.35);s.aro_('cinta',ro,.715,.018,.036,h='body',tris=260,plano=1.5);s.calzon(TELA(s,'#3c4460','#282e44'),.16,.69,.010,ar=.003,hol=.006);s.botas(T('cuero','#e8a03c','#bc741c',rug=.4),T('cuero','#6c4420',rug=.7),.10,cr,1.12,1.10,.056)
    # cola a rayas
    i,j=s.N.index('cape'),s.N.index('cape2');P,R=perfil([(0,.61,-.10),(0,.55,-.24),(0,.56,-.38),(0,.66,-.50),(0,.78,-.54)],[.050,.080,.092,.085,.010],25)
    def Wq(X):t=sua(np.asarray(X)[:,2],-.16,-.34);w=np.zeros((len(X),s.M));w[:,i]=1-t;w[:,j]=t;return w
    s.pieza('cola',tubo(P,R,16,arr=(1,0,0)),gr,Wq,520)
    for b in range(3):k=6+b*6;s.pieza('anilloq%d'%b,tubo(P[k:k+3],R[k:k+3]*1.05,16,arr=(1,0,0)),os_,Wq,150)
    # sartén con un huevo que sale volando
    A=s.rig('arm_R');ne=T('hierro','#4c505c','#2c3038','#8c94a4',rug=.35);ej=-z0_;s.pieza('mangos',une(tubo([PR-d0*.10,PR+d0*.06,PR+d0*.24],[.022,.019,.013],10,arr=tuple(z0_)),bola(PR-d0*.105,[.026]*3,10,8)),T('cuero','#c8783c','#94501c',rug=.4),A,170);g=torneado([(.001,-.022),(.135,-.022),(.150,-.012),(.168,.030),(.160,.032),(.142,-.004),(.134,-.010),(.001,-.010)],44);s.pieza('sarten',pon(g,c,tuple(z0_)),ne,A,620);q=es.P['tiro'];n=40
    q=c+z0_*.0;es_=s;L=[[tuple((r*(1+.14*np.sin(3*a+1)+.07*np.sin(5*a)))*A_([np.sin(a),0,np.cos(a)])+A_([0,h,0])) for a in CI(n)] for r,h in((.112,-.006),(.116,.004),(.085,.012),(.001,.014))];g=anillos(L);t=np.cross(A_(g[0][n*2])-g[0][n],A_(g[0][n+1])-g[0][n]);g=g if t[1]>0 else gira(g);s.luz(pon(g,q,tuple(z0_)),'tiro','#fffdf4',.35);s.luz(pon(bola((0,.018,.0),[.042,.026,.042],14,8),q,tuple(z0_)),'tiro','#ffb41c',.6);s.fin()
def f_nevo():
    d0=A_([.10,.55,.75]);d0/=np.linalg.norm(d0);x,d,z_=ejes(d0);tp=PR+d*.88+A_([0,-.02,.015]);tiro_(tp+A_([0,-.36,.02]),'R',oculto=False);s=nuevo('nevo','espada','#34405c');T=s.T;s.cuerpo_h(1.18,.96,1.04,.84,1.20,1.);s.cy=1.40;W=s.rig('head');os_=T('pelaje','#34446c','#24304c','#ffffff',rel=.35,rug=.6);bl=T('pelaje','#fffdf6','#dce0e8',rel=.3,rug=.7);na=T('goma','#ffa82c','#e08414',rug=.3);s.cuerpo2(os_)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.10,.13,.07),E_((0,1.400,-.01),(.268,.250,.250),.10)],os_,1500);r=lambda k:np.sqrt(((V[:,0]-k*.085)/.125)**2+((V[:,1]-1.415)/.135)**2);m=np.minimum(np.minimum(r(1),r(-1)),np.sqrt((V[:,0]/.160)**2+((V[:,1]-1.315)/.110)**2));bordea(o,sua(1-m,-.04,.06)*(V[:,2]>0));[s.disco_('mof%d'%k,(k*.145,1.350),(.028,.018),T('laca','#ff9c8c',rug=.6,rel=0),.003) for k in(1,-1)];cuentas(s,.092,1.432,.033,1.4)
    z=s.zf(0,1.372);P,R=perfil([(0,1.376,z-.03),(0,1.368,z+.045),(0,1.352,z+.085)],[.052,.040,.006],12);s.pieza('pico',tubo(P,R,14,arr=(1,0,0),plano=.62),na,W,220);sonrisa(s,.030,1.315,.010,.0055,'#c8641c')
    # gorro de lana con pompón y orejeras
    ro=TELA(s,'#e8483c','#c02c28');cr=T('lana','#fff4e0','#e0d0b0',rel=.8,rug=.9);la=T('lana','#e8483c','#c02c28','#fff4e0',rel=.9,rug=.9,esc=.04);g=torneado([(.274,1.520),(.280,1.560),(.262,1.640),(.200,1.720),(.100,1.765),(.001,1.775)],48);s.pieza('gorro',(A_(g[0])+A_([0,0,-.012]),g[1],g[2]),la,W,560);s.pieza('vueltag',tubo([(.276*np.sin(a),1.530,.268*np.cos(a)-.012) for a in CI(44)],.036,10,True,plano=1.2),cr,W,560);s.pieza('pompon',une(*[bola(A_([0,1.810,-.012])+v*.030,[.040]*3,8,6) for v in A_([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(.6,.6,.6),(-.6,.6,-.6)])]),cr,W,300)
    # chubasquero abierto, jersey, pantalón de peto y botas de agua
    am=TELA(s,'#ffcc34','#e8a414','#fff4dc');je=T('lana','#fffaf0','#dcd0bc',rel=.9,rug=.9,esc=.04);s.camisa(je,.60,1.08,.4,.012);s.camisa(am,.60,1.088,1.56,.034,.014,2100,lambda y:.060+.10*np.clip(1.0-y,0,.4),'chubasquero',.002);s.faldon('bajos',am,.665,.46,.07,4,.005,.040,560,a0=.55,a1=2*pi-.55);s.aro_('cuellop',je,1.085,.050,.044,ondas=.03,h='body',tris=440);cu=CUERO(s,'#8c5830','#643c1c');or_=DOR(s);s.cinto_h(cu,or_,r=.026);s.calzon(TELA(s,'#3c5c9c','#28407c'),.20,.69,.014,ar=.003,hol=.004);s.botas(T('goma','#3c9c7c','#287058',rug=.2),T('goma','#fff4e0','#d8ccb4',rug=.5),.24,cr,1.16,1.18,.064)
    s.pieza('pez',une(*[g for k in(0,1) for g in(bola((.175+.03*k,.585-.02*k,.075-.05*k),[.020,.055,.030],12,9),tubo([(.175+.03*k,.535-.02*k,.075-.05*k),(.175+.03*k,.490-.02*k,.075-.05*k)],[.008,.034],8,arr=(1,0,0),plano=.3))]),T('hierro','#9cc4e0','#6c94b8',rug=.25),s.rig('hips'),300)
    # caña, carrete, sedal y anzuelo con corcho
    A=s.rig('arm_R');ma=T('cuero','#b8743c','#84481c',rug=.35);s.pieza('cana',tubo([PR-d*.16,PR+d*.12,PR+d*.45,PR+d*.70+A_([0,-.004,0]),tp],[.021,.018,.013,.009,.006],9,arr=tuple(z_)),ma,A,220);s.pieza('corchoc',tubo([PR-d*.15,PR-d*.05,PR+d*.07],[.028,.030,.025],10,arr=tuple(z_)),T('cuero','#e8c490','#c49c64',rug=.8),A,110);q=PR+d*.115-z_*.050;s.pieza('carrete',une(pon(torneado([(.001,-.022),(.038,-.022),(.038,-.016),(.024,-.012),(.024,.012),(.038,.016),(.038,.022),(.001,.022)],22),q,tuple(x)),tubo([q+x*.022,q+x*.045,q+x*.045+d*.040],.007,6),bola(q+x*.052+d*.042,[.012]*3,8,6)),ACERO(s),A,340);s.pieza('anillas',une(*[pon(aro(.012,.004,0,12),PR+d*h-z_*.020,tuple(d)) for h in(.32,.52,.70)]),or_,A,180)
    f=es.P['tiro'];s.luz(tubo([tp+(f-tp)*t for t in np.linspace(0,1,14)],.0040,5,arr=(1,0,0)),pesos2(s,'arma_R','tiro',lambda X:(np.asarray(X)-tp)@(f-tp)/((f-tp)@(f-tp))),'#ffffff',.6);s.luz(bola(f+A_([0,.012,0]),[.036,.032,.036],12,7),'tiro','#ff4c3c',.6);s.luz(bola(f-A_([0,.010,0]),[.037,.030,.037],12,7),'tiro','#fff8f0',.6);s.luz(tubo([f-A_([0,.03,0]),f-A_([0,.085,0]),f-A_([0,.115,-.018]),f-A_([0,.105,-.044]),f-A_([0,.075,-.050])],[.006,.006,.006,.006,.002],6,arr=(1,0,0)),'tiro','#ffe49c',.6);s.fin()
def f_hana():
    s=nuevo('hana','dagas','#fff4ec',cola=True);T=s.T;s.cuerpo_h(.94,.92,.92,.96,1.,.98);s.cy=1.40;W=s.rig('head');bl=T('pelaje','#fff8f0','#e8d4cc','#ff8c5c',rel=.6,rug=.8);na=T('pelaje','#ff8450','#d85c2c',rel=.6,rug=.8);s.cuerpo2(bl);ro=T('laca','#e8344c',rug=.4,rel=0)
    o,V=cabeza(s,[C_((0,1.05,0),(0,1.2,0),.065,.09,.05),E_((0,1.405,-.01),(.262,.215,.230),.10),E_((.120,1.340,.070),(.110,.080,.105),.07,1),C_((0,1.355,.13),(0,1.335,.250),.090,.036,.07),C_((.140,1.540,-.03),(.235,1.785,-.05),.098,.012,.05,(1,1,.55),1)],bl,1900);bordea(o,np.clip(sua(V[:,1],1.66,1.72),0,1))
    for k in(1,-1):
        z=s.zf(k*.112,1.420);s.trazo('ojo%d'%k,[(k*.062,1.410),(k*.085,1.436),(k*.115,1.444),(k*.145,1.432),(k*.170,1.404)],.0085,T('laca','#3c1c28',rug=.3),.004);s.trazo('sombra%d'%k,[(k*.150,1.440),(k*.180,1.452),(k*.200,1.470)],[.010,.007,.002],ro,.003);s.disco_('mof%d'%k,(k*.160,1.362),(.024,.015),T('laca','#ffb4a8',rug=.6,rel=0),.003)
        for j in(0,1):s.trazo('bigote%d%d'%(k,j),[(k*.110,1.340-.026*j),(k*.150,1.340-.030*j),(k*.185,1.350-.034*j)],[.005,.005,.001],ro,.003)
        s.pieza('orejai%d'%k,tubo([(k*.158,1.580,.022),(k*.196,1.670,.006),(k*.222,1.735,-.014)],[.044,.034,.006],10,arr=(0,0,1),plano=.35),na,W,130)
    s.pieza('marca',une(*[planta(bola((0,0,0),[.011,.020,.004],10,6),(x,y,s.zf(x,y)+.001),(0,.3,1),(np.sin(r),np.cos(r),0)) for x,y,r in((0,1.520,0),(-.024,1.508,-.7),(.024,1.508,.7))]),ro,W,90);z=s.zf(0,1.350);s.pieza('nariz',bola((0,1.352,z+.003),[.018,.014,.013],12,8),T('laca','#3c1c28',rug=.2,rel=0),W,70);sonrisa(s,.034,1.312,.012,.0055,'#8c3440')
    f0=A_([.175,1.600,.085]);G=[];U=A_([.35,.55,.75]);U/=np.linalg.norm(U);e1=np.cross(U,[0,1.,0]);e1/=np.linalg.norm(e1);e2=np.cross(U,e1)
    for a in CI(6):v=e1*np.cos(a)+e2*np.sin(a);G.append(tubo([f0,f0+v*.034+U*.012,f0+v*.062+U*.010],[.010,.026,.006],8,arr=tuple(U),plano=.35))
    s.pieza('flor',une(*G),T('goma','#ff6c94','#dc4470',rug=.4),W,340);s.luz(bola(f0+U*.016,[.018]*3,10,7),'head','#ffe05c',.6);s.pieza('colgante',une(*[bola(f0+A_([.028+.004*i,-.055-.034*i,.012]),[.015]*3,8,6) for i in range(3)]),DOR(s),W,140)
    # yukata, obi con lazo y sandalias
    mo=TELA(s,'#d8344c','#a82038','#fff0dc');cr=TELA(s,'#fff4e0','#e8d4b4');az=TELA(s,'#2c3c7c','#1c2858','#fcd45c');or_=DOR(s);s.camisa(mo,.60,1.075,1.30,.022,.014,1900,None,'yukata',.006)
    for q,k in(('L',1),('R',-1)):
        a,h=es.P['fore_L'],es.P['hand_L'];p=[(a*(1-t)+h*t)*[k,1,1]+A_([0,-.03-.10*t,-.01]) for t in(-.25,.2,.6,.80)];s.pieza('manga'+q,tubo(p,[.060,.085,.110,.118],16,arr=(0,0,1),plano=.55),mo,s.rig('fore_'+q),420);s.pieza('orlam'+q,tubo([p[-1]+(p[-1]-p[-2])*0+A_([.118*np.cos(t)*k*.8,.118*np.sin(t),.065*np.sin(t*1)*0+.064*np.cos(t)*0]) for t in CI(20)],.010,7,True,arr=(0,0,1)),cr,s.rig('fore_'+q),200)
    s.banda_('solapa1',cr,[(.40,1.06),(.20,.98),(-.10,.88),(-.42,.76)],.020,alza=.040);s.banda_('solapa2',cr,[(-.40,1.06),(-.22,.98),(-.05,.92)],.020,alza=.036);s.faldon('falda',mo,.690,.30,.085,7,.008,.036,760);s.aro_('obi',az,.750,.042,.040,ondas=.02,h='body',tris=460,plano=1.9);s.aro_('obijime',or_,.750,.066,.013,h='body',tris=260);s.pieza('lazoo',une(*[tubo([(0,.760,-.185),(k*.065,.815,-.215),(k*.145,.800,-.210),(k*.130,.720,-.210),(0,.745,-.185)],[.020,.042,.046,.040,.018],10,arr=(0,0,1),plano=.42) for k in(1,-1)],bola((0,.755,-.205),[.036]*3,10,8)),az,s.rig('body'),420);s.calzon(TELA(s,'#2c3c7c','#1c2858'),.34,.56,.008,ar=.001);s.botas(cr,T('cuero','#b8743c','#84481c',rug=.6),.12,ro,1.,1.04,.052,plat=.026)
    # tres colas
    i,j=s.N.index('cape'),s.N.index('cape2')
    def Wq(X):t=sua(np.asarray(X)[:,2],-.18,-.36);w=np.zeros((len(X),s.M));w[:,i]=1-t;w[:,j]=t;return w
    for k,(dx,al) in enumerate(((0,.16),(.26,.0),(-.26,.0))):
        P,R=perfil([(dx*.10,.59,-.11),(dx*.45,.56+al*.2,-.27),(dx*.95,.66+al*.6,-.40),(dx*1.25,.84+al,-.47),(dx*1.20,1.02+al,-.45)],[.034,.066,.086,.070,.004],26);s.pieza('cola%d'%k,tubo(P,R,14,arr=(1,0,0)),bl,Wq,420);s.pieza('puntaq%d'%k,tubo(P[17:],R[17:]*1.05+.002,14,arr=(1,0,0)),na,Wq,200)
    # abanicos abiertos
    pa=T('laca','#fff4e4','#f0dcc0',rug=.6,rel=0);mr=T('cuero','#3c1c28','#28101a',rug=.4)
    for q,k in(('R',-1),('L',1)):
        c,_=s.mano_(q);x,d,z=ejes((.10*k,.55,.75));A=s.rig('arm_'+q);N=9;an=np.linspace(-1.05,1.05,N*2-1);pt=lambda r,a,h:tuple(c+d*(r*np.cos(a)+.01)+x*(r*np.sin(a))+z*h);g=anillos([[pt(r,a,.012*(-1)**i) for i,a in enumerate(an)] for r in(.115,.20,.285)],False);h=g if np.cross(A_(g[0][N*2-1+8])-g[0][8],A_(g[0][9])-g[0][8])@z>0 else gira(g);V=A_(h[0]);s.pieza('tela'+q,une((V+z*.003,h[1],h[2]),(V-z*.003,[f[::-1] for f in h[1]],[f[::-1] for f in h[2]])),ro if 0 else T('laca','#e8344c','#b82038',rug=.5,rel=0),A,320)
        s.pieza('varillas'+q,une(*[tubo([pt(-.03,a,0),pt(.292,a,0)],[.0075,.0055],6,arr=tuple(z)) for a in an[::2]]),mr,A,320);s.pieza('orlaa'+q,tubo([pt(.288,a,.0) for a in np.linspace(-1.05,1.05,22)],.008,6,arr=tuple(z)),or_,A,150);s.pieza('luna'+q,une(*[planta(bola((0,0,0),[.046,.046,.005],18,6),c+d*.215+z*.013*e,tuple(z*e),tuple(d)) for e in(1,-1)]),T('laca','#ffd45c',rug=.3,rel=0),A,150)
    s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
