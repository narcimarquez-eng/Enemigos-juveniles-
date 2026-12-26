# Protagonistas, segunda tanda: sin caras humanas. Farol, robot de pantalla, seta luminosa y sombra encapuchada.
from heroe import *
from fauna import _malla,_bvh,_caja
def ojitos(s,x,y,z,r=.036,alto=1.35,col='#15101c',gira_=.12):
    """Ojos de cuenta: óvalo negro brillante con un reflejo."""
    for k in(1,-1):
        c=A_([k*x,y,z]);s.pieza('ojito%d'%k,bola(c,[r,r*alto,r*.55],18,12),s.T('laca',col,rug=.08,hueco=0,rel=0),s.rig('head'),130,1.3)
        s.luz(bola(c+A_([-.28*r,.50*r*alto,.46*r]),[r*.27,r*.30,r*.16],8,6),'head','#ffffff',1.);s.luz(bola(c+A_([.30*r,-.42*r*alto,.44*r]),[r*.13]*3,6,5),'head','#ffffff',.9)
def linea(s,nom,P,r,mat,h='head',n=12):P,R=perfil([A_(p) for p in P],[r*.55,r,r,r*.55] if len(P)==4 else [r*.6]+[r]*(len(P)-2)+[r*.6],n);s.pieza(nom,tubo(P,R,8,arr=(0,0,1)),mat,s.rig(h),130)
def f_candil():
    s=nuevo('candil','espada','#4a4458');T=s.T;s.cuerpo_h(1.,1.02,1.,1.,1.,1.05);s.cy=1.42;os_=TELA(s,'#3c3654','#2c2742');s.cuerpo2(os_);W=s.rig('head')
    la=DOR(s);hi=T('hierro','#54506c','#3c3850','#8c88a8',rug=.34);az=TELA(s,'#2c7c8c','#1c5c6c','#fcc83c');ro=TELA(s,'#d8483c','#b03028','#fcc83c')
    # farol: base, techo, barrotes y asa
    s.pieza('base',torneado([(.001,1.135),(.10,1.135),(.13,1.160),(.225,1.180),(.245,1.200),(.245,1.222),(.225,1.238),(.001,1.238)],36),hi,W,420);s.anillo('arob',.243,1.211,.014,la,tris=260)
    s.pieza('techo',torneado([(.001,1.610),(.262,1.610),(.285,1.622),(.280,1.640),(.215,1.690),(.170,1.745),(.105,1.775),(.095,1.800),(.060,1.822),(.001,1.830)],36),hi,W,560);s.anillo('arot',.283,1.630,.014,la,tris=260);s.anillo('arou',.106,1.782,.011,la,tris=170)
    s.pieza('asa',tubo([(.062*np.sin(a),1.872+.062*np.cos(a),0) for a in np.linspace(0,2*pi,24,endpoint=False)],.013,8,True,arr=(0,0,1)),la,W,200)
    G=[tubo([(R*np.sin(a),y,R*np.cos(a)) for y,R in((1.225,.222),(1.30,.243),(1.42,.250),(1.54,.243),(1.62,.232))],.013,8,arr=(0,0,1)) for a in np.radians([52,128,180,232,308])];s.pieza('barrotes',une(*G),hi,W,520)
    # la llama es la cara
    def lengua_(P,R,n=22):P,R=perfil([A_(p) for p in P],R,16);return tubo(P,R,n,arr=(0,0,1))
    s.luz(une(lengua_([(0,1.246,0),(0,1.32,0),(.012,1.42,0),(-.020,1.51,0),(.030,1.605,0)],[.095,.176,.158,.085,.004]),lengua_([(.085,1.30,-.01),(.150,1.40,-.01),(.140,1.47,-.01),(.178,1.545,-.01)],[.070,.062,.038,.003],14),lengua_([(-.085,1.30,-.01),(-.148,1.38,-.01),(-.160,1.44,-.01),(-.140,1.505,-.01)],[.070,.056,.032,.003],14)),'head','#ff6a08',.62)
    s.luz(bola((0,1.352,.050),[.132,.098,.140],24,16),'head','#ffb01c',.80)
    ojitos(s,.062,1.385,.181,.024,1.7,'#5c1c10');linea(s,'boca',[(-.032,1.330,.189),(-.012,1.314,.194),(.012,1.314,.194),(.032,1.330,.189)],.0065,T('laca','#5c1c10',rug=.3))
    # ropa
    s.camisa(TELA(s,'#e8dcc4','#ccbc9c'),.62,1.085,1.50,.012);s.concha('tabardo',az,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.60,1.080-V[:,1]),.150-np.abs(V[:,0])),.030,.010,560)
    s.faldon('faldon',az,.675,.44,.085,8,.008,.030,560);s.calzon(os_,.16,.69,.012,ar=.002);cu=CUERO(s);s.botas(cu,T('cuero','#2c1c14','#1c100c',rug=.7),.265,T('cuero','#b0743c','#8c5424',rug=.5));s.cinto_h(cu,la);s.guante_(cu,1.42,puño=la);s.hombreras(hi,la)
    s.aro_('cuello',ro,1.085,.034,.030,ondas=.10,h='body',tris=360,plano=1.1);s.capa_h(ro,1.03,.22,.20,1.30,TELA(s,'#fcc83c','#e0a028'))
    s.pieza('brocheb',torneado([(.040,-.006),(.040,.004),(.028,.014),(.001,.016)],20) and pon(torneado([(.040,-.006),(.040,.004),(.028,.014),(.001,.016)],20),(0,.915,s.radio(.915,0)+.048),(0,.02,1)),la,s.rig('body'),130);s.luz(bola((0,.915,s.radio(.915,0)+.062),[.020,.020,.010],12,8),'body','#ffb03c',.9)
    s.espada('R',.44,(.10,.55,.75),.036);s.fin()
def f_pixel():
    s=nuevo('pixel','punos','#3c4454');T=s.T;s.cuerpo_h(1.,1.,.96,.96,1.,1.25);s.cy=1.42;ne=T('goma','#343c4c','#28303c',rug=.5);s.cuerpo2(ne);W=s.rig('head')
    bl=T('laca','#f4f2ec','#dcd8d0',rug=.28);na=T('laca','#ff7a2c','#e05c14',rug=.28);gr=T('hierro','#8c98ac','#6c788c',rug=.35);os_=T('laca','#141c2c',rug=.10);ci='#18c8f0'
    s.pieza('cabeza',caja_((0,1.420,-.010),.320,.235,.245,.42,48),bl,W,1100,1.3);s.pieza('marco',caja_((0,1.415,.165),.268,.075,.188,.38,44),na,W,620,1.2);s.pieza('pantalla',caja_((0,1.415,.185),.238,.066,.160,.36,40),os_,W,460,1.3)
    z=.2535
    for k in(1,-1):
        s.luz(caja_((k*.098,1.438,z),.034,.006,.056,1.,24),'head',ci,.85);s.luz(bola((k*.158,1.365,z-.002),[.024,.013,.005],12,6),'head','#ff7ab0',.8)
    s.luz(tubo([(x,1.362+14*x*x*.55,z) for x in np.linspace(-.046,.046,11)],.0085,8,arr=(0,0,1)),'head',ci,1.)
    for k in(1,-1):
        s.pieza('auric%d'%k,pon(torneado([(.001,-.03),(.105,-.03),(.112,-.010),(.108,.022),(.080,.040),(.001,.044)],28),(k*.330,1.415,-.02),(k,0,0)),na,W,300);s.luz(pon(tubo([(.062*np.sin(a),.040,.062*np.cos(a)) for a in np.linspace(0,2*pi,24,endpoint=False)],.008,6,True),(k*.330,1.415,-.02),(k,0,0)),'head',ci,.9)
    s.pieza('mastil',tubo([(.12,1.65,-.03),(.13,1.74,-.04),(.16,1.84,-.06)],[.016,.011,.009],8),gr,W,90);s.luz(bola((.165,1.865,-.063),[.034]*3,14,10),'head','#ffcc3c',1.);s.pieza('aleta',caja_((-.10,1.675,-.02),.085,.060,.022,.5),na,W,120)
    s.pieza('cuelloR',une(*[tubo([(R*np.sin(a),y,R*np.cos(a)) for a in np.linspace(0,2*pi,28,endpoint=False)],.022,8,True) for y,R in((1.090,.104),(1.112,.086),(1.130,.078),(1.165,.082))]),gr,s.rig('body'),420)
    # mono espacial
    s.viv[bl.name]='#ff7a2c';s.camisa(bl,.60,1.100,.80,.022,.012,1900,None,'coraza',.0);zp=s.radio(.90,0)+.030;s.pieza('panel',pon(torneado([(.082,-.030),(.082,.012),(.070,.022),(.050,.018),(.001,.018)],32),(0,.900,zp),(0,.03,1)),na,s.rig('body'),260);zc=s.radio(.90,0)+.056
    s.luz(pon(torneado([(.040,-.004),(.040,.004),(.028,.010),(.001,.012)],20),(0,.900,zc),(0,.03,1)),'body',ci,1.);s.pieza('pelvis',bola((0,.615,0),[.150,.090,.128],24,14),ne,s.rig('hips'),320);s.pieza('faldar',caja_((0,.600,.112),.060,.030,.055,.5),na,s.rig('hips'),120)
    for q,k in(('L',1),('R',-1)):
        l,p=es.P['leg_L'],es.P['shin_L'];ej_=(p-l)/np.linalg.norm(p-l);s.pieza('muslo'+q,pon(torneado([(.001,.115),(.060,.110),(.086,.075),(.090,.0),(.080,-.060),(.066,-.080),(.001,-.082)][::-1],26),((l+p)/2+A_([0,.030,.004]))*[k,1,1],tuple(-ej_*[k,1,1])),bl,s.rig('leg_'+q),300);s.aro2_('aromus'+q,na,(l+p)/2+A_([0,-.040,.004]),ej_,.080,.010,'leg_'+q,k);s.cinto_h(ne,gr,r=.026)
    for q,k in(('L',1),('R',-1)):
        p=es.P['fore_L'];s.pieza('codo'+q,bola(p*[k,1,1],[.062]*3,14,10),na,s.rig('fore_'+q),150);p=es.P['shin_L'];s.pieza('rodilla'+q,bola(p*[k,1,1]+[0,0,.024],[.066,.066,.056],14,10),na,s.rig('shin_'+q),150)
    s.guante_(na,1.35,.012,puño=bl);s.botas(na,T('goma','#f4f2ec','#dcd8d0',rug=.5),.24,bl,1.24,1.10,.072,plat=.016)
    z=s.radio(.86,pi)+.02;s.pieza('mochila',caja_((0,.880,-z-.050),.125,.062,.135,.45),na,s.rig('body'),240)
    for k in(1,-1):s.pieza('tobera%d'%k,torneado([(.001,.715),(.046,.715),(.052,.730),(.036,.775),(.001,.780)],18) and une(pon(torneado([(.001,-.03),(.050,-.03),(.052,-.020),(.034,.030),(.001,.034)],18),(k*.064,.725,-z-.055),(0,1,0))),gr,s.rig('body'),110);s.luz(bola((k*.064,.700,-z-.055),[.032,.020,.032],12,8),'body',ci,1.)
    s.fin()
def f_boleta():
    tiro_(PU*[-1,1,1]+A_([0.06, 0.97, 0.2])*0.56,'R');s=nuevo('boleta','baston','#f8ecd4');T=s.T;s.cuerpo_h(1.,.92,.92,.92,1.05,.95);s.cb=1.06;cr=T('goma','#fbf0dc','#ecd8b8','#f8b8a0',rel=.10,rug=.55);s.cuerpo2(cr);s.cy=1.38;W=s.rig('head')
    L=[C_((0,1.05,0),(0,1.22,0),.105,.165,.09),E_((0,1.325,.0),(.240,.200,.222),.10),C_((0,1.40,0),(0,1.56,0),.200,.150,.06)];s.sk=L;s.bk=_bvh(L);V,F=_malla(L,.0085);o=s.pieza('cara',(V,F.tolist(),_caja(V,F)),cr,W,1100,1.5);bordea(o,np.clip(1-np.hypot((np.abs(V[:,0])-.148)/.042,(V[:,1]-1.312)/.027),0,1)*1.6*(V[:,2]>0))
    ojitos(s,.092,1.365,s.zf(.092,1.365)-.004,.030,1.4,'#1c1828');z=s.zf(0,1.310)+.003;linea(s,'boca',[(-.026,1.320,z-.002),(-.009,1.308,z),(.009,1.308,z),(.026,1.320,z-.002)],.0060,T('laca','#7c3c34',rug=.4))
    # sombrero luminoso
    P=[(.001,1.862),(.080,1.856),(.190,1.822),(.300,1.752),(.385,1.655),(.428,1.555),(.432,1.505),(.412,1.482)];sm=T('goma','#0c8c94','#086470','#30c8b4',rug=.38,rel=.2);Q=corta([(r,y,0) for r,y in P],26);g=torneado([(q[0],q[1]) for q in Q][::-1],56);V=A_(g[0]);a=np.arctan2(V[:,0],V[:,2]);r=np.hypot(V[:,0],V[:,2]);V[:,1]+=.012*np.sin(3*a+.6)*(r/.43)**2;V[:,0]+=.05*np.clip(V[:,1]-1.6,0,1);V[:,2]-=.16*np.clip(V[:,1]-1.6,0,1);o=s.pieza('sombrero',(V,g[1],g[2]),sm,W,1500,1.3);bordea(o,sua(.40,.44,r)*.8)
    b2=BVHTree.FromPolygons([Vector(x) for x in V],[list(map(int,f)) for f in g[1]])
    s.pieza('laminas',torneado([(.415,1.484),(.330,1.500),(.200,1.520),(.150,1.500),(.146,1.470)][::-1],56),T('goma','#fce8c8','#e8c89c',rug=.6),W,420);s.pieza('laminillas',une(*[tubo([(.165*np.sin(t),1.500,.165*np.cos(t)),(.29*np.sin(t),1.496,.29*np.cos(t)),(.402*np.sin(t),1.482,.402*np.cos(t))],[.004,.009,.004],5,arr=(0,1,0)) for t in np.linspace(0,2*pi,30,endpoint=False)]),T('goma','#e8b484','#d09868',rug=.6),W,900)
    for az,el,k in((.15,.62,.052),(-.62,.42,.040),(.80,.36,.044),(-.20,.24,.026),(1.6,.55,.050),(2.5,.36,.046),(-1.5,.60,.046),(-2.4,.42,.052),(3.1,.80,.040),(.42,.20,.022),(-1.05,.16,.024),(1.25,.15,.024),(-.5,.95,.028)):
        d=A_([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]);c=A_([0,1.50,0]);h=b2.ray_cast(Vector(c+d*2),Vector(-d))
        if h[0]:n=A_(h[1]);n=n if n@d>0 else -n;s.luz(pon(bola((0,0,0),[k,k*.30,k],16,8),A_(h[0]),n),'head','#58f0c8',.75)
    # ropa de hojas
    ve=TELA(s,'#5c9c3c','#40782c','#c8f078');hoj=T('goma','#74b848','#4c8c30','#c8f078',rug=.5);cu=CUERO(s,'#94603c','#6c4024');s.camisa(TELA(s,'#e8c080','#cca060'),.60,1.075,1.35,.012);s.calzon(cu,.34,.69,.014,ar=.002)
    for y0,n,l,off,f in((.70,11,.20,.030,0),(1.04,10,.22,.040,.3),(1.075,9,.15,.062,0)):
        G=[]
        for a in np.linspace(0,2*pi,n,endpoint=False)+f:
            R=s.radio(y0-.03,a)+off;d=A_([np.sin(a),0,np.cos(a)]);t=np.linspace(0,1,9);ab=.50 if y0<.9 else .62;G.append(tubo([A_([0,y0,0])+d*(R+ab*l*x*(1-.35*x))+A_([0,-l*x,0]) for x in t],.062*A_([.45,.8,1,1.02,.95,.8,.56,.28,.02])*(1 if y0>.9 else 1.05),8,arr=tuple(d+A_([0,.5,0])),plano=.16))
        g=une(*G);o=s.pieza('hojas%d'%int(y0*100),g,hoj,s.rig('body') if y0>.9 else s.rig('hips'),110*n);bordea(o,np.clip((np.tile(np.repeat(np.linspace(0,1,len(G[0][0])//8),8),n)-.55)*2,0,1)) if len(o.data.vertices)==len(G[0][0])*n else None
    s.botas(cu,T('cuero','#4c3020','#2c1c14',rug=.7),.20,hoj,1.05,1.02);s.cinto_h(cu,DOR(s));s.bolsa(cu,DOR(s),1.25)
    p,d=s.palo('R',T('cuero','#7c5434','#5c3c24',rug=.7),(.50,.40),.018,(.06,.97,.20),'baston');s.pieza('brote',une(tubo([p,p+d*.05+A_([.02,0,0]),p+d*.12+A_([.05,0,.01]),p+d*.15+A_([.10,0,.02])],[.017,.014,.011,.006],8),tubo([p-d*.08,p-d*.03+A_([-.05,0,.01]),p+d*.02+A_([-.07,0,.01])],[.013,.010,.004],8)),T('cuero','#7c5434','#5c3c24',rug=.7),s.rig('arm_R'),200)
    c=p+d*.125+A_([.115,0,.022]);s.pieza('gorrito',pon(torneado([(.001,-.004),(.060,-.010),(.064,.002),(.050,.034),(.024,.052),(.001,.056)],20),c,(.2,1,0)),sm,s.rig('arm_R'),200);s.luz(bola(c-A_([0,.022,0]),[.030,.026,.030],14,10),'hand_R','#a8f040',.8);orbe_(s,'#a8ffd8','#7cf0a0');s.fin()
def f_nox():
    s=nuevo('nox','dagas','#1c1830');T=s.T;s.cuerpo_h(.94,.96,.92,1.,.96,.98);s.cy=1.41;ne=TELA(s,'#241e3c','#1a162c');s.cuerpo2(ne);W=s.rig('head');so=T('goma','#07060e',rug=.95,rel=0)
    L=[C_((0,1.05,0),(0,1.26,-.01),.120,.20,.08),E_((0,1.42,-.01),(.285,.262,.270),.10),C_((0,1.56,-.08),(.03,1.76,-.24),.170,.085,.10),C_((.03,1.76,-.24),(.07,1.74,-.42),.085,.050,.05),C_((.07,1.74,-.42),(.10,1.60,-.50),.050,.016,.04)];s.sk=L;s.bk=_bvh(L)
    V,F=_malla([E_((0,1.40,-.02),(.262,.235,.235),.1)],.012);s.pieza('sombra',(V,F.tolist(),_caja(V,F)),so,W,420)
    mo=TELA(s,'#5c3cc8','#4428a0','#ffd45c');f=lambda V:np.where(V[:,2]>.02,(np.sqrt((V[:,0]/.205)**2+((V[:,1]-1.395)/np.where(V[:,1]>1.395,.150,.135))**2)-1)*.15,1.);f2=lambda V:np.minimum(f(V),V[:,1]-1.10)
    s.concha('capucha',mo,L,f2,.026,.018,1900,'head',.0085,rv=.012)
    # ojos de luna y estrellas de la capucha
    for k in(1,-1):
        c=A_([k*.088,1.400,.205]);g=bola((0,0,0),[.040,.062,.018],22,14);v=A_(g[0]);t=k*.22;v=np.stack([v[:,0]*np.cos(t)-v[:,1]*np.sin(t),v[:,0]*np.sin(t)+v[:,1]*np.cos(t),v[:,2]],1);v[:,1]=np.minimum(v[:,1],.040+.45*k*v[:,0]);s.luz((v+c,g[1],g[2]),'head','#ffc828',.85)
    for az,el,k in((.9,.75,.016),(-.8,.95,.012),(1.5,.35,.014),(-1.6,.55,.017),(2.3,.7,.015),(-2.4,.35,.012),(1.9,1.05,.011),(-1.2,.15,.011),(2.8,.25,.013),(-2.9,.9,.012)):
        p,n=s.sup(az,el);s.luz(pon(torneado([(k,-.002),(k,.003),(.001,.006)],4),p+n*.047,tuple(n)),'head','#ffd860',.8)
    s.camisa(TELA(s,'#2c2648','#201c38'),.60,1.075,1.55,.013);s.concha('jubon',mo,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.62,1.075-V[:,1]),np.where(V[:,2]>0,np.abs(V[:,0]+(V[:,1]-.90)*.35)-.012,1)),.026,.010,760)
    s.faldon('faldon',mo,.67,.47,.075,7,.010,.028,560,a0=.28,a1=2*pi-.28);s.calzon(ne,.16,.69,.014,ar=.003,hol=.010);cu=T('cuero','#34284c','#241c38',rug=.5);or_=DOR(s);s.botas(cu,T('cuero','#141020','#0c0a14',rug=.7),.25,mo and T('goma','#ffd45c',rug=.5),1.,1.05,.062);s.cinto_h(cu,or_,r=.030);s.guante_(cu,1.30,puño=or_)
    # vendas y bufanda que flota
    na=TELA(s,'#ff5c7c','#d83c60');s.aro_('bufanda',na,1.085,.044,.040,ondas=.12,h='body',tris=420,plano=1.0)
    i,j,b_=s.N.index('cape'),s.N.index('cape2'),s.N.index('body')
    def Wb(X):t=sua(X[:,1],.86,.60);u=sua(X[:,1],.98,1.06);w=np.zeros((len(X),s.M));w[:,i]=(1-t)*(1-u);w[:,j]=t*(1-u);w[:,b_]=u;return w
    s.pieza('colas',une(*[tubo([(k*.03,1.08,-.16),(k*.07,.98,-.20),(k*.10,.80,-.24),(k*.09+.02,.60,-.27),(k*.13,.40,-.33)],[.030,.050,.056,.058,.050],10,arr=(0,0,1),plano=.20) for k in(1,-1)]),na,Wb,420)
    z=s.radio(.985,0)+.045;s.luz(pon(tubo([(np.sin(a)*.034,0,np.cos(a)*.034) for a in np.linspace(.6,2*pi-.6,16)],np.interp(np.linspace(0,1,16),[0,.5,1],[.002,.011,.002]),8,arr=(0,1,0)),(0,.965,z),(0,.05,1)),'body','#ffc828',.85)
    for q in'RL':s.espada(q,.25,(.10*(1 if q=='R' else -1),.55,.75),.030)
    s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
