from prendas import *
import sys
# Rostros: rasgos de partida que cada ficha afina.
DURO={'head/head-square':.5,'chin/chin-width-incr':.6,'chin/chin-bones-incr':.5,'chin/chin-prominent-incr':.35,'eyebrows/eyebrows-trans-down':.5,'eyebrows/eyebrows-trans-forward':.8,'eyebrows/eyebrows-angle-down':.4,'cheek/*-cheek-bones-incr':.5,'neck/neck-scale-horiz-incr':.4,'eyes/*-eye-scale-decr':.2,'x:eyebrows-*-down':.75,'x:nose-compression':.3,'x:mouth-depression':.2}
ENJUTO={'head/head-invertedtriangular':.4,'cheek/*-cheek-bones-incr':.8,'cheek/*-cheek-inner-decr':.9,'cheek/*-cheek-volume-decr':.8,'nose/nose-hump-incr':.6,'nose/nose-scale-vert-incr':.4,'eyebrows/eyebrows-trans-forward':.5,'eyebrows/eyebrows-angle-down':.5,'eyes/*-eye-bag-incr':.7,'mouth/mouth-upperlip-volume-decr':.5,'x:eyebrows-*-down':.6}
JOV={'macrodetails/caucasian-male-young':1.};MED={'macrodetails/caucasian-male-young':.6,'macrodetails/caucasian-male-old':.4};VIEJO={'macrodetails/caucasian-male-old':1.}
def usa_ficha(id):
    globals()['f_'+id]()
def f_varro():
    ficha('varro',ATLETA,MACHO,2.2,'middleage_caucasian_male','brown',{**TORSO,**MED,**DURO,'nose/nose-width2-incr':.8,'nose/nose-hump-incr':.8},marca=.6,emp={'L':ESCUDO,'R':[-.12,.35,.93]})
    s=Sastre('varro');T=s.T;br=T('hierro','#a87830','#6e4a1c');hi=T('hierro','#94989c');cu=T('cuero','#5a3018','#321a0c');ro=T('lana','#8a1c14','#5a100c','#c09040');ma=T('madera','#5c3c22')
    s.pantalon(T('lino','#7a6a50'),hasta=s.c.cadera-.14,tris=160);s.faldon(ro,s.rod+.13,.1,11,rasga=.03,tris=420);s.tiras(cu,br,17,.24);s.cinto(br,br,.12,.034)
    s.botas(cu,None,.07);s.grebas(br,hi);s.brazales(cu,br,lados='R',t0=1.3);s.hombreras(br,hi,4,'L',1.05)
    s.pon(s.concha('manica',s.br&(s.V[:,0]>0)&(s.tb>.35)&(s.tb<1.92),.016,T('burda','#9a8a68'),6),s.c.pesa,260)
    for i in range(7):s.aro(*s.c.brazo['L'][(1 if i>2 else 0):(3 if i>2 else 2)],[.5,.7,.9,.25,.45,.65,.85][i],('Elbow_Joint_' if i>2 else 'Arm_Or_Foreleg_')+'L','ml',cu,.022,.008,70)
    bt=BVHTree.FromPolygons([Vector(x) for x in s.V],[list(map(int,f)) for f in s.c.F if s.tr[f].all()]);s.tahali(cu,-1,sup=bt,ancho=.034)
    ab=lambda x,y,z:not(z>s.cc[2] and y<-.0 and abs(x)<.055 and y>-.13) and not(z>s.cc[2] and abs(y)<.030 and .012<abs(x)<.068)
    s.yelmo(br,s.menton-.01,ab,tris=900);s.ala(br,s.cy+.015,1.05,1.55,.0,sube=-.02,tris=340);s.banda(hi,s.cy+.02,.03)
    z=s.nariz+.016;s.pieza('reja',une(*[tubo([[x,s.oj[1]+.034,z-.012-3*x*x],[x,s.oj[1],z-3*x*x],[x,s.oj[1]-.13,z-.004-3*x*x]],.0036,5,arr=(1,0,0)) for x in np.linspace(-.054,.054,5)],*[tubo([[x,s.oj[1]+y,z-3*x*x] for x in np.linspace(-.07,.07,9)],.0036,5) for y in(0,-.05,-.1)]),br,s.rig(s.H),360)
    s.cresta(('#4a0808','#c02418'),.17,base=br);s.asta('R',ma,-.65,.85,.017)
    p,d,f,l=s.eje('R');s.loft('R',[(.8,.03,.03),(.86,.03,.03),(.88,.13,.014),(.905,.13,.014),(.92,.02,.012)],hi,120)
    for x in(-.115,0,.115):s.loft('R',[(.89,.011,.011,x),(1.16+.06*(x==0),.010,.010,x*1.08),(1.165+.06*(x==0),.026,.008,x*1.08),(1.30+.06*(x==0),.001,.001,x*1.08)],hi,70)
    s.escudo(RECTO,T('laca','#8a1810','#5a0e0a','#c08a34',desgaste=.35),br,.50,.33,.11,lambda x,y:((abs(x)<.05)|(abs(y)<.035)|(np.abs(np.hypot(x,y*1.5)-.5)<.04)|((np.abs(x)>.86)|(np.abs(y)>.90)))*1.);s.umbo(br,.085)
    s.rostro('eyebrow008',('#20140c','#4a3020'));s.ve(True,True,(0,2.3),(s.cin-.05,9),(-1,s.c.cadera),cy=s.cy+.05)
    s.pinturas=[(lambda Q:np.clip(np.sin(Q[:,0]*31+Q[:,1]*17)*np.sin(Q[:,1]*23+Q[:,2]*41)*1.6-.9,0,1)*.45*(Q[:,1]>.2),'#5a4430')];s.fin((.86,.70,.58,1),arr=.8,tris=4600)
def f_leonid():
    ficha('leonid',ATLETA,MACHO,2.25,'middleage_caucasian_male','brownlight',{**TORSO,**MED,**DURO,'nose/nose-greek-incr':.9},marca=.6,emp={'L':ESCUDO,'R':[-.12,.35,.93]})
    s=Sastre('leonid');T=s.T;br=T('hierro','#b8843a','#7c5420');bo=T('hierro','#8a5a24','#5a3a16');cu=T('cuero','#4a2614');ro=T('lana','#7e1410','#520c0a','#b88a3c');ma=T('madera','#5c3c22')
    s.pantalon(T('lino','#6a5a44'),hasta=s.c.cadera-.14,tris=140);s.tunica(ro,.34,tris=380);s.coraza(br,.026,suave=3,fin=1,ancho=.93,tris=950,escote=.05);fa=s.faldon(ro,s.rod+.10,.10,15,sobre=(s.cor,),tris=440);s.tiras(cu,br,18,.26);s.cinto(cu,br,.055,.045)
    s.botas(cu,None,.06);s.grebas(br,bo);s.brazales(br,bo);s.capa(ro,s.pie+.12,s.hx*2.6,.04,pliegues=6,sobre=(s.cor,fa))
    for k in(1,-1):s.pieza('broche%d'%k,bola([k*s.hx*.62,s.c.hombro+.055,.07],[.036,.036,.018],16,8),br,s.rig('Torso_Main'),90)
    ab=lambda x,y,z:not(z>s.cc[2] and ((abs(x)<.016+max(0,-y-.05)*.25 and y<-.045) or (((abs(x)-.036)/.028)**2+((y-.0)/.019)**2<1)))
    s.yelmo(br,s.menton-.035,ab,cierra=-.03,atras=.03,tris=1150);s.cresta(('#4a0808','#c8281a'),.19,base=cu,hasta=3.0,n=56)
    s.asta('R',ma,-.75,1.0,.016);s.loft('R',[(.98,.018,.018),(1.06,.018,.018),(1.08,.045,.010),(1.16,.052,.012),(1.36,.001,.001)],hi:=T('hierro','#9a9ea2'),130);s.loft('R',[(-.76,.016,.016),(-.95,.002,.002)],br,40)
    s.redondo(T('laca','#8a1810','#5a0e0a','#c89a44',desgaste=.3),br,.43,lambda x,y:((np.abs(np.abs(x)-(.55-y)*.40)<.075)&(np.abs(y)<.55))*1.+(np.hypot(x,y)>.88))
    s.rostro('eyebrow008',('#20140c','#4a3020'));s.tonos('#1c120c','#5a3a22');s.barba((.10,.18),110)
    s.ve(True,True,(.15,2.3),None,(-1,s.c.cadera),cy=s.cy+.05);s.fin((.88,.72,.60,1),arr=.8,tris=4000)
def f_aldric():
    ficha('aldric',BESTIA,MACHO,2.3,'middleage_caucasian_male','grey',{**MED,**DURO},emp={'L':ESCUDO,'R':[-.12,.35,.93]})
    s=Sastre('aldric');T=s.T;hi=T('hierro','#8a8e94','#5c6066');osc=T('hierro','#5a5e64','#3a3d42');or_=T('hierro','#a07a34');ma=T('malla','#868a90','#5c5f64');bl=T('lana','#c8bfa8','#948a72','#7a1410',mugre=.7);cu=T('cuero','#3a2214');neg=T('cuero','#1c1612')
    s.pantalon(ma,s.pie+.02,.018,560);s.tunica(ma,1.86,.02,tris=760,arruga=0);cx=lambda V:(((np.abs(V[:,0])<.040)&(np.abs(V[:,1]-(s.cin+.30))<.235))|((np.abs(V[:,1]-(s.cin+.36))<.040)&(np.abs(V[:,0])<.17)))&(V[:,2]>0)
    o=s.coraza(bl,.036,ancho=.9,tris=760,esc=1.3,suave=16);bordea(o,cx(verts(o))*1.);fa=s.faldon(bl,s.rod-.22,.13,9,off=.036,rasga=.22,franja=0,sobre=(s.pan,),tris=620);s.cinto(cu,or_,.055,.05);s.tahali(cu)
    s.botas(neg,None,.02);s.grebas(hi,or_,.024);s.hombreras(hi,or_,3,k=1.1)
    for q in'LR':s.pon(s.concha('guante'+q,(s.c.dom==n_('Elbow_Joint_'+q))&(s.tb>1.25)&(s.tb<1.95),.024,hi,6),s.el(q),220);s.pon(s.concha('mano'+q,(s.c.dom==n_('Elbow_Joint_'+q))&(s.tb>1.88),.005,osc,1),s.el(q),420)
    s.capa(T('lana','#6a1210','#420a0a'),s.pie+.1,s.hx*2.5,.12,sobre=(o,fa))
    s.capucha(ma,lambda x,y,z:y>.02,.02,s.menton-.10,tris=360)
    e=s.oj[1];ab=lambda x,y,z:not(z>s.cc[2]-.03 and abs(y)<.0085 and .010<abs(x)<.095)
    s.yelmo(hi,s.menton-.045,ab,hol=.026,plano=.55,tris=950);ce,rx,rz,fr=s.yel
    hs=np.linspace(0,2*pi,48,endpoint=False);aro=lambda y,k:tubo([[ (rx+k)*np.sin(h),y,ce[2]+(rz+k+fr*max(0,np.cos(h))**4)*np.cos(h)] for h in hs],.007,6,True)
    zf=ce[2]+rz+fr;s.pieza('yelmo_o',une(tubo([[0,s.coro-.03,zf+.002],[0,e,zf+.005],[0,s.menton-.04,zf+.004]],[.016]*3,8,plano=.4,arr=(0,0,1)),tubo([[x,e+.016,ce[2]+(rz+.003+fr*max(0,1-(x/rx)**2)**2)*np.sqrt(max(0,1-(x/(rx+.001))**2))] for x in np.linspace(-rx*.96,rx*.96,21)],.007,6),tubo([[x,e-.016,ce[2]+(rz+.003+fr*max(0,1-(x/rx)**2)**2)*np.sqrt(max(0,1-(x/(rx+.001))**2))] for x in np.linspace(-rx*.96,rx*.96,21)],.007,6),aro(s.menton-.042,.002)),or_,s.rig(s.H),620)
    for k in(1,-1):s.luz(bola([k*s.oj[0],e,s.oj[2]+.03],[.022,.007,.008],10,6),s.H,'#ff5a20',.8)
    s.espada('R',1.45,.062,hi,or_,cu,.010,.17,.03,tris=240)
    s.escudo(HERALDO,T('laca','#c8c0aa','#948a74','#7a1410',desgaste=.3),osc,.42,.33,.09,lambda x,y:((np.abs(x)<.13)|(np.abs(y-.3)<.10))*1.,sube=.02)
    s.rostro('eyebrow004');s.ve(False,False);s.vis|=s.cabV&(s.V[:,2]>s.cc[2])&(np.abs(s.y-e)<.05);s.fin((.5,.45,.42,1),tris=500,tapado=True)
def f_kenshiro():
    ficha('kenshiro',FUERTE,MACHO,2.1,'middleage_asian_male','darkbrown',{'macrodetails/asian-male-young':.5,'macrodetails/asian-male-old':.5,**DURO,'eyebrows/eyebrows-trans-down':.0,'eyebrows/eyebrows-trans-forward':.3,'x:eyebrows-*-down':.4,'eyes/*-eye-scale-incr':.5,'eyes/*-eye-scale-decr':0.},raza='asian')
    s=Sastre('kenshiro');T=s.T;ne=T('laca','#17161a','#0c0b0e','#7e1a16');or_=T('hierro','#b48c3a','#7e5c20');ki=T('lana','#3a3436','#241f22','#7a1a16');ha=T('lino','#2c2a30','#1c1a20','#6a1814');ro=T('laca','#7e1612','#4e0c0a');cu=T('cuero','#1e1614');ace=T('hierro','#b4b8be','#8c9096');paja=T('burda','#8c7a50')
    s.bombacho(ha,s.pie+.13,.10);s.botas(T('burda','#b8b09c'),paja,.05,.0);s.vendas(ki,t0=.55,vueltas=5,tris=130)
    s.tunica(ki,1.55,.022,tris=680,arruga=-.16,escote=.12);o=s.coraza(ne,.040,ancho=.88,laminas=.052,tris=1150,escote=.06)
    for i in range(7):s.panel(ne,-3.0+i*.9,.78,s.cin+.01,s.cin-.30,.055,abre=.09)
    s.cinto(T('lana','#a08a4c'),None,.055,.052);p0=s.cuelga(0,0,.07);s.pieza('nudo',une(bola(p0+[0,.012,0],[.035,.022,.02],10,6),*[tubo([p0,p0+[k*.05,-.07,.02],p0+[k*.055,-.17,.045]],[.014,.012,.018],6,plano=.3,arr=(0,0,1)) for k in(1,-1)]),T('lana','#a08a4c'),s.rig('Pelvis_Chassis'),130)
    s.hombreras(ne,ro,5,k=1.08,tris=560);s.brazales(ne,or_,t0=1.25,off=.018)
    s.casquete(ne,s.cy+.0,.024,0,460);s.banda(or_,s.cy,.03,.011);s.ala(ne,s.cy+.0,1.02,1.32,.02,hol=.024,angs=(-.95,.95),tris=120)
    for i in range(4):s.ala(ne,s.cy+.0-i*.030,1.05+.10*i,1.24+.10*i,.045,hol=.024,angs=(1.15,2*pi-1.15),tris=110,nom='shikoro%d'%i);s.ala(ro,s.cy-.048-i*.030,1.235+.10*i,1.265+.10*i,.006,hol=.024,angs=(1.15,2*pi-1.15),tris=60,nom='cordon%d'%i)
    pz=s.domo(.25,0,1.03,s.cy,.03);s.pieza('maedate',une(*[tubo([pz+np.array([k*x,y,.012+z]) for x,y,z in((.0,.0,.0),(.05,.05,.01),(.095,.13,.0),(.105,.22,-.02),(.085,.31,-.03))],[.022,.024,.020,.014,.002],8,plano=.28,arr=(0,0,1)) for k in(1,-1)],bola(pz+[0,.012,.012],[.034,.034,.010],16,6)),or_,s.rig(s.H),260)
    V=s.V;yo=s.y-s.oj[1];q=s.cabV&(yo<-.022-.018*(np.abs(V[:,0])>.03))&(V[:,2]>s.cc[2]-.015)&(s.y>s.menton-.005);s.pon(s.concha('menpo',q,.009,ro,2),s.c.pesa,460)
    w=np.zeros(13);w[3]=1;s.tonos('#8a8478','#e0dace',40)
    for k in(1,-1):
        for i in range(9):p=np.array([k*(.008+.004*i),s.oj[1]-.075,s.nariz-.012-.002*i]);s.ca.carta([p,p+[k*.03,-.012,.012],p+[k*.055,-.05,.0]],[0,1,.3],.022,s._m('m'),w,p-[0,0,.1])
    s.espada('R',1.18,.020,ace,or_,cu,.005,.035,.014,curva=-.09,tris=220,ancha=.8);s.loft('R',[(.087*s.E,.05,.05),(.095*s.E,.05,.05)],or_,60)
    p1=s.cuelga(1.25,.02,.075);s.pieza('saya',tubo([p1+np.array([.03,.10,.30])*1.,p1,p1+np.array([.04,-.13,-.40]),p1+np.array([.03,-.20,-.72])],[.022,.022,.020,.017],8,plano=.6),ne,s.rig('Pelvis_Chassis'),120)
    s.rostro('eyebrow008',('#0c0a0a','#2a2422'),ojos='#ff6a50');s.ve(True,True,(1.7,2.4),cy=s.cy+.02);s.pinturas=[(lambda Q:((np.abs(Q[:,1]-s.oj[1])<.035)&(Q[:,2]>s.cc[2]+.02))*.6*(np.abs(Q[:,0])>.012),'#15100f')];s.fin(srgb('#8a9088'),.55,.7,tris=3000,brillo=.5)
def f_kagero():
    ficha('kagero',{**FLACO,'upperarm':(1.12,1.2),'lowerarm':(1.18,1.2),'spine02':(1.2,1.02,1.1),'spine01':(1.25,1.02,1.12),'clavicle':(1.2,1.1)},HOMBRE,1.9,'young_asian_male','darkbrown',{'macrodetails/asian-male-young':1.,'x:eyebrows-*-down':.9,'eyebrows/eyebrows-angle-down':.4},raza='asian')
    s=Sastre('kagero');T=s.T;ne=T('lino','#25262e','#16171c');ne2=T('lana','#1c1d24','#101116');ro=T('lana','#9a1a18','#64100e');cu=T('cuero','#241a16');ace=T('hierro','#b4b8be');osc=T('hierro','#4a4d54')
    s.bombacho(ne,s.pie+.24,.028);s.vendas(T('lino','#3a3a42'),t0=.25,t1=.95);s.botas(ne2,cu,.05,.0);s.tunica(ne,1.62,.018,tris=760,arruga=-.13,escote=.10);s.vendas(T('lino','#3a3a42'),'Elbow_Joint_',.42,.9,7,120)
    V=s.V;s.pon(s.concha('peto',s.tr&(s.y>s.cin+.02)&(s.y<s.c.cuello-.09)&(np.abs(V[:,0])<s.hx*.8),.030,cu,12),s.c.pesa,420);s.cor=s.pr[-1][0]
    s.faldon(ne,s.c.cadera-.13,.045,7,rasga=.05,tris=360);s.cinto(ro,None,.095,.034)
    for h,L_ in((.18,.42),(-.10,.36)):s.faldon(ro,s.cin-L_,.07,2,.006,.05,angs=(h-.13,h+.13),sim=False,tris=70,n=10,m=12)
    s.tahali(cu,1);s.tahali(cu,-1);q=s.sup(s.cor)
    for i,h in enumerate((-.38,-.2,.02)):
        u=np.array([np.sin(h),0,np.cos(h)]);yy=s.cin+(s.c.hombro-s.cin)*(.58+.10*np.sin(h));r=q.ray_cast(Vector(3*u+[0,yy,0]),Vector(-u));p=u*(3-(r[3] or 2.85)+.022)+[0,yy,0];s.pieza('kunai%d'%i,une(tubo([p+[0,.055,0],p+[0,.01,0]],.007,6,arr=(0,0,1)),tubo([p+[0,.01,0],p+[0,-.01,0],p+[0,-.075,0]],[.006,.017,.001],6,plano=.4,arr=(0,0,1))),ace,s.rig('Torso_Main'),70)
    s.capucha(ne2,lambda x,y,z:z>s.cc[2]-.01 and -.026<y<.032 and abs(x)<.082,.011,s.menton-.09,7,tris=560);s.banda(ro,s.cy+.018,.021,.013,plano=.35);s.pieza('placa',correa([s.domo(.0,h,1.,s.cy+.018,.024) for h in np.linspace(-.55,.55,9)],[[np.sin(h),0,np.cos(h)] for h in np.linspace(-.55,.55,9)],.019,.005,False),ace,s.rig(s.H),60)
    nz=s.c.J('neck02');W=lambda V:s.c.pesa(V,14)
    s.pieza('bufanda',une(*[tubo([nz+np.array([(.088+.012*j)*np.sin(h),-.028*j+.02+.012*np.sin(2*h+j),.012+(.092+.012*j)*np.cos(h)]) for h in np.linspace(0,2*pi,34,endpoint=False)],.030-.002*j,8,True) for j in range(3)]),ro,W,420)
    def cola(k):
        L=[];a=nz+np.array([k*.05,-.03,-.09])
        for t in np.linspace(0,1,16):p=a+np.array([k*.10*t+.03*np.sin(5*t+k),-.62*t,-.10-.26*t**.7+.04*np.sin(7*t)]);L.append([p+np.array([x,0,.012*np.sin(9*x*8+4*t)]) for x in np.linspace(-.055,.055,8)])
        g=anillos(L,False);n=np.cross(g[0][8]-g[0][0],g[0][1]-g[0][0]);s.pieza('cola%d'%k,g if n[2]<0 else gira(g),ro,s.rig('Torso_Main'),110)
    cola(1);cola(-1)
    for q in'LR':s.espada(q,.72,.019,ace,osc,ro,.005,.03,.012,curva=-.03,tris=150,ancha=.85);s.loft(q,[(.087*s.E,.034,.034),(.095*s.E,.034,.034)],osc,50)
    s.rostro('eyebrow008',('#0c0a0a','#2a2422'));s.ve(True,False,(1.8,2.5));s.fin((.92,.80,.70,1),tris=2600)
def f_morrow():
    ficha('morrow',GORDO,PANZA,2.25,'middleage_caucasian_male','grey',{**MED,**DURO,'head/head-fat-incr':.6},marca=.3,emp={'L':[.12,.35,.93],'R':[-.12,.35,.93]})
    s=Sastre('morrow');T=s.T;ne=T('cuero','#2c211c','#17100d',rug=.5);cu=T('cuero','#5a341e','#331b0e','#2a160c');hi=T('hierro','#7c8086','#54575c');li=T('lino','#4a3e34','#332a22');so=T('burda','#8c7448');ma=T('madera','#4a2e1a')
    s.pantalon(li,None,.016,460);s.botas(ne,None,.17,doblez=cu)
    V=s.V;q=s.tr&(s.y>s.cin-.02)&(s.y<s.c.cuello-.17)&(V[:,2]>-.02);o=s.concha('delantal',q,.018,cu,9);s.pon(o,s.c.pesa,460);s.cor=o;fa=s.faldon(cu,s.rod-.18,.07,5,.012,.026,rasga=.10,angs=(-1.55,1.55),sobre=(s.pan,),tris=420,n=80);s.cinto(ne,hi,.075,.040)
    bt=BVHTree.FromPolygons([Vector(x) for x in s.V],[list(map(int,f)) for f in s.c.F if s.tr[f].all()])
    va=verts(o);nv=len(s.V);bt=BVHTree.FromPolygons([Vector(x) for x in np.r_[s.V,va]],[list(map(int,f)) for f in s.c.F if s.tr[f].all()]+[[nv+i for i in p.vertices] for p in o.data.polygons])
    for k in(1,-1):s.tahali(ne,k,.03,bt)
    s.brazales(ne,hi,1.2,1.9,.012);s.capucha(ne,lambda x,y,z:z>s.cc[2] and (((abs(x)-.034)/.023)**2+(y/.0135)**2<1),.012,s.menton-.12,7,tris=900)
    nz=s.c.J('neck01');W=lambda V:s.c.pesa(V,14);L=[]
    for h in np.linspace(0,2*pi,40,endpoint=False):
        u=np.array([np.sin(h),0,np.cos(h)]);y=s.c.cuello-.015-.10*max(0,np.cos(h))**2;r=s.c.b.ray_cast(Vector(nz*[0,0,1]+u+[0,y,0]),Vector(-u));L.append(nz*[0,0,1]+u*(min(1-(r[3] or .85),.21)+.02)+[0,y,0])
    p=L[0];s.pieza('soga',une(tubo(L,.015,7,True),tubo([p,p+[0,-.10,.02]],[.028,.026],8,arr=(1,0,0)),tubo([p+[0,-.1,.02],p+[.01,-.22,.035],p+[.0,-.34,.045]],.014,7,arr=(1,0,0))),so,W,300)
    p,d,f,l=s.eje('R');m,h=hacha(p,d,f,1.25,.42);s.pieza('mango',m,ma,s.el('R'),130);s.pieza('hoja',h,hi,s.el('R'),300,liso=False);s.pieza('cuerda',une(*[tubo([p+d*(.2+j*.03+.004*k) for k in range(4)],.028,8,arr=f) for j in range(4)]),so,s.el('R'),90)
    s.rostro('eyebrow008');s.ve(False,True,(0,2.4),(s.cin-.05,9));s.vis|=s.cabV&(s.V[:,2]>s.cc[2]+.02)&(np.abs(s.y-s.oj[1])<.045);s.pinturas=[(lambda Q:np.clip(np.sin(Q[:,0]*27+Q[:,2]*31)*np.sin(Q[:,1]*33+Q[:,2]*13)*1.7-.9,0,1)*.5*(np.abs(Q[:,0])>s.hx*1.4),'#5a0e0a')];s.fin((.88,.76,.70,1),arr=.8,tris=4400)
def f_corvinus():
    ficha('corvinus',FLACO,HOMBRE,1.98,'middleage_caucasian_male','brown',{**MED})
    s=Sastre('corvinus');T=s.T;ne=T('cuero','#25201e','#141110','#0c0a09',rug=.55);la=T('lana','#2a2524','#181514');cu=T('cuero','#6a4a30','#40281a');bl=T('cuero','#4a3c30','#2c221b');br=T('hierro','#a47c38');ma=T('madera','#3a2616');bnc=T('lino','#8a8272')
    s.pantalon(la,None,.012,320);s.botas(ne,None,.22);s.tunica(la,1.88,.018,tris=760,arruga=-.13);s.coraza(ne,.028,ancho=.9,tris=520,y0=s.cin-.04);fa=s.faldon(ne,s.pie+.10,.20,9,.024,.03,rasga=.06,sobre=(s.pan,),tris=760,rod=.6);s.cinto(cu,br,.045,.034);s.tahali(cu)
    for i in range(5):y=s.cin+.10+i*.075;s.pieza('boton%d'%i,bola([.02,y,s.c.radio(y,0)+.032],[.011,.011,.006],8,5),br,s.rig('Torso_Main'),24)
    s.poncho('esclavina',.50,ne,560,s.c.cuello+.05,r0=.10,sobre=(s.cor,),rasga=.06)
    s.capucha(bl,lambda x,y,z:False,.014,s.menton-.10,8,tris=620)
    p=np.array([0,s.oj[1]-.035,s.nariz-.035]);s.pieza('pico',tubo([p+[0,0,-.02],p+[0,.002,.05],p+[0,-.015,.12],p+[0,-.05,.19],p+[0,-.10,.235]],[.052,.045,.032,.018,.003],14,arr=(1,0,0),plano=1.15),T('cuero','#5a4632','#362618',rug=.45),s.rig(s.H),260)
    zz=s.oj[2]+.040
    for k in(1,-1):
        o=np.array([k*(s.oj[0]+.006),s.oj[1]+.006,zz]);s.pieza('lente%d'%k,tubo([o+[.027*np.cos(a),.027*np.sin(a),-.3*abs(k*.027*np.cos(a))] for a in np.linspace(0,2*pi,20,endpoint=False)],.0085,7,True,arr=(0,0,1)),br,s.rig(s.H),130);s.luz(bola(o-[0,0,.006],[.025,.025,.010],12,6),s.H,'#d8a030',.35)
    s.pieza('costura',une(*[tubo([p+[k*.012*np.cos(t),.05-.02*0+.0,.0]+np.array([0,-.0,.0]),p+[k*.02,.03,.03]],.002,4) for k in(1,-1) for t in(0,)]),cu,s.rig(s.H),16)
    cy=s.cy+.03;s.casquete(ne,cy,.024,0,200);s.ala(ne,cy,1.0,1.85,.01,hol=.024,sube=.035,tris=300);B=lambda y,k:[(s.domo(0,h,1,cy,.024)-[0,0,s.cc[2]])*[k,1,k]+[0,y,s.cc[2]] for h in np.linspace(0,2*pi,40,endpoint=False)];cop=anillos([B(.245,.02),B(.25,.9),B(.24,.98),B(.12,.94),B(0,1.0)]);s.pieza('copa',cop,ne,s.rig(s.H),260);s.pieza('cinta',anillos([B(.055,.985),B(.052,1.005),B(.008,1.03),B(.004,1.0)]),T('lana','#6a1614'),s.rig(s.H),110)
    for i,col in enumerate(('#7ab03a','#a03028','#c0902c','#3a7a9a')):h=-.55+i*.17;p=s.cuelga(h,-.045,.058);s.luz(tubo([p+[0,-.032,0],p+[0,.018,0],p+[0,.024,0]],[.0125,.0125,.006],7,arr=(1,0,0)),'Pelvis_Chassis',col,.25);s.pieza('corcho%d'%i,tubo([p+[0,.022,0],p+[0,.036,0]],.008,6,arr=(1,0,0)),cu,s.rig('Pelvis_Chassis'),16)
    p=s.cuelga(1.05,-.10,.09);s.bloque(s.rig('Pelvis_Chassis'),p,np.array([0,1.,0]),.05,.075,.13,cu,60,'maletin') if 0 else s.pieza('bolsa',bola(p,[.055,.07,.075],12,8),cu,s.rig('Pelvis_Chassis'),80)
    s.asta('R',ma,-1.05,.70,.015);p,d,f,l=s.eje('R')
    s.pieza('garras',une(*[tubo([p+d*(.68+t*.26)+(np.cos(a)*f+np.sin(a)*l)*(.012+.055*np.sin(pi*min(1,t*1.05))) for t in np.linspace(0,1,10)],.0065,6,arr=np.cos(a)*l-np.sin(a)*f) for a in np.linspace(0,2*pi,4,endpoint=False)]),br,s.el('R'),200);s.cristal([(p+d*.72,d,.17,.024)],'Elbow_Joint_R','#d8d060');s.farol('L',br,'#b8e040')
    for q in'LR':s.pon(s.concha('guante'+q,(s.c.dom==n_('Elbow_Joint_'+q))&(s.tb>1.8),.004,cu,1),s.el(q),380);s.aro(*s.c.brazo[q][1:],.84,'Elbow_Joint_'+q,'puno',ne,.026,.014)
    s.rostro('eyebrow004');s.ve(False,False);s.vis|=s.cabV&(s.V[:,2]>s.cc[2])&(np.abs(s.y-s.oj[1])<.03);s.fin(tris=400,tapado=True)
def f_urg():
    ficha('urg',{**ATLETA,'upperarm':(1.25,1.8),'lowerarm':(1.35,1.75),'neck':(.6,1.6),'head':(1.14,1.14)},MACHO,2.05,'middleage_caucasian_male','brown',{**TORSO,**MED,**DURO,'forehead/forehead-trans-backward':1.,'eyebrows/eyebrows-trans-forward':1.,'eyebrows/eyebrows-trans-down':1.,'nose/nose-width2-incr':1.,'nose/nose-width3-incr':1.,'nose/nose-flaring-incr':.8,'chin/chin-prominent-decr':.6,'chin/chin-jaw-drop-incr':.4,'mouth/mouth-scale-horiz-incr':.6,'mouth/mouth-trans-forward':.7},marca=.6)
    s=Sastre('urg');T=s.T;pi_=T('pelaje','#4a3424','#2c1e14');cu=T('cuero','#5a3c26','#382214');hu=T('hueso','#cfc4a4','#9a8c66');ma=T('madera','#4a3220','#2c1c10');vb=T('burda','#7a664a')
    s.pantalon(cu,s.c.cadera-.13,tris=150);fa=s.faldon(pi_,s.rod+.04,.11,6,.015,rasga=.16,tris=460);s.cinto(cu,None,.05,.036);s.botas(pi_,cu,.13);s.vendas(vb,t0=.30,t1=.85,vueltas=5,tris=130);s.vendas(cu,'Elbow_Joint_',.38,.9,6,130)
    V=s.V;bt=BVHTree.FromPolygons([Vector(x) for x in s.V],[list(map(int,f)) for f in s.c.F if s.tr[f].all()]);q=s.tr&(s.y>s.cin-.02)&(s.y<s.c.cuello-.03)&(np.abs(V[:,0])<s.hx*.98)&((V[:,1]-s.cin)<.36+V[:,0]*1.5);s.pon(s.concha('piel_oso',q,.022,pi_,8),s.c.pesa,520)
    s.tonos('#1c120c','#6a4c30',60);s.pelambre((s.hombros(.16)&(V[:,0]>-.05))|(s.tr&(V[:,0]>.02)&(s.y>s.cin+.22)&((V[:,1]-s.cin)<.36+V[:,0]*1.5)&((V[:,1]-s.cin)>.26+V[:,0]*1.5)),380,(.10,.17),('#1e140e','#7a5c3e'))
    # collar de colmillos
    L=[];nz=s.c.J('neck01')
    for h in np.linspace(-1.9,1.9,34):
        y=s.c.cuello+.0-.16*max(0,np.cos(h*.8))**1.5;u=np.array([np.sin(h),0,np.cos(h)]);r=s.c.b.ray_cast(Vector([0,y,nz[2]]+u),Vector(-u));L.append(np.array([0,y,nz[2]])+u*(min(1-(r[3] or .85),.24)+.030))
    s.pieza('cordon',tubo(L,.006,5),cu,s.c.pesa,80);s.pieza('colmillos',une(*[tubo([L[i],L[i]+[0,-.03,.012],L[i]+[0,-.065,.006]],[.012,.009,.001],6,arr=(0,0,1)) for i in range(5,30,3)]),hu,s.c.pesa,190)
    # garrote
    s.loft('R',[(-.16,.028,.028),(.1,.026,.026),(.35,.04,.036),(.55,.075,.066),(.75,.105,.09),(.9,.11,.10),(.98,.08,.075),(1.0,.01,.01)],ma,220);p,d,f,l=s.eje('R')
    s.pieza('puas',une(*[tubo([p+d*t+(np.cos(a)*f+np.sin(a)*l)*r_,p+d*(t+.01)+(np.cos(a)*f+np.sin(a)*l)*(r_+.085)],[.018,.001],7,arr=d) for t,a,r_ in((.62,0,.07),(.7,1.6,.07),(.68,3.1,.08),(.78,4.6,.08),(.84,.7,.09),(.88,2.4,.09),(.9,5.5,.09),(.58,4.0,.06))]),hu,s.el('R'),180)
    s.rostro('eyebrow012',('#140c08','#3a281a'));s.barba((.11,.19),110);s.melena((.24,.38),150,.055,.95,.55,copa=60,onda=.12,cae=.02)
    s.pinturas=[(lambda Q:((np.abs(Q[:,1]-s.oj[1]+.045)<.010)&(np.abs(Q[:,0])>.035)&(Q[:,2]>s.cc[2]+.03))*.7,'#c8bfa0'),(lambda Q:((np.abs(((Q[:,1]*13)%1)-.5)<.17)&(Q[:,2]>0)&(np.abs(Q[:,0])<s.hx*.75)&(np.abs(Q[:,0])>.045)&(Q[:,1]>s.cin+.06)&(Q[:,1]<s.c.cuello-.12))*.5,'#c8bfa0')]
    s.ve(True,True,(0,2.4),(s.cin-.05,9),(s.pie,s.c.cadera));s.fin((.72,.55,.43,1),arr=.9,tris=4600)
def f_durgrim():
    ficha('durgrim',ENANO,MACHO,1.72,'old_caucasian_male','brownlight',{'macrodetails/caucasian-male-old':.7,'macrodetails/caucasian-male-young':.3,**DURO,'nose/nose-scale-horiz-incr':1.,'nose/nose-volume-incr':1.,'nose/nose-width2-incr':.8,'cheek/*-cheek-volume-incr':.8},marca=.5)
    s=Sastre('durgrim');T=s.T;hi=T('hierro','#7a7e84','#4c4f55');br=T('hierro','#b0803a','#74501e');cu=T('cuero','#6a3e22','#3e2212','#a07a3c');ne=T('cuero','#2c201a');la=T('lana','#6a2c20','#46190f','#a07a3c');li=T('burda','#4a4a50');ma=T('madera','#5c3c22')
    s.pantalon(li,None,.014,380);s.botas(ne,None,.12,doblez=cu);s.tunica(la,.45,.018,tris=620);V=s.V;o=s.concha('delantal',s.tr&(s.y>s.cin-.03)&(s.y<s.c.cuello-.06)&(V[:,2]>-.03)&(np.abs(V[:,0])<s.hx*.80),.030,cu,9);s.pon(o,s.c.pesa,460);s.cor=o;s.faldon(cu,s.pie+.14,.07,4,.008,.034,angs=(-1.4,1.4),tris=340,n=70,rasga=.03);s.cinto(ne,br,.085,.042);s.brazales(cu,br,1.1,1.9,.012);s.hombreras(hi,br,3,k=1.05)
    # barba larga con trenzas, gafas de forja
    s.rostro('eyebrow012',('#7a7268','#d8d0c0'));s.tonos('#8a7c6c','#e4dccc',56);s.barba((.22,.36),170,.075);s.melena((.12,.2),90,.055,.75,.1);gr=T('pelo','#b8ac98','#847866')
    y0=s.menton+.0
    for k in(1,-1):P_=[[k*.05,y0,s.zf-.02],[k*.075,y0-.10,s.zf+.05],[k*.08,y0-.22,s.zf+.07],[k*.075,y0-.32,s.zf+.07]];_,Q=s.trenza(P_,.018,gr,200,5,'tr%d'%k);s.pieza('anilla%d'%k,tubo([Q[52],Q[57]],.021,9,arr=(1,0,0)),br,s.rig('Torso_Main'),50)
    s.banda(ne,s.cy+.045,.012,.014,plano=.3);
    for k in(1,-1):
        o=np.array([k*.040,s.cy+.055,s.domo(.12,k*.4,1,s.cy,.0)[2]+.032]);s.pieza('gafa%d'%k,une(tubo([o+[.034*np.cos(a),.034*np.sin(a),0] for a in np.linspace(0,2*pi,18,endpoint=False)],.010,7,True,arr=(0,0,1))),br,s.rig(s.H),120);s.luz(bola(o,[.030,.030,.010],12,6),s.H,'#c07828',.3)
    p,d,f,l=s.eje('R');s.asta('R',ma,-.28,.62,.021);h=p+d*.66;s.bloque('R',h,f,.10,.10,.12,hi);
    for k in(1,-1):s.bloque('R',h+f*k*.155,f,.115,.115,.15,hi)
    s.bloque('R',h+f*.0,f,.106,.106,.05,br,60);p2=h+f*.235;s.luz(bola(p2,[.0,.0,.0],4,3),'Elbow_Joint_R','#ff8a20',.9) if 0 else None
    for k in(1,-1):
        a=h+f*k*.232;q=[a+l*x*.085+d*y*.085 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];s.luz(gira(anillos([[z+f*k*.004 for z in q],[z-f*k*.01 for z in q]])) if 0 else (np.array([z+f*k*.004 for z in q]),[[0,1,2,3] if np.cross(q[1]-q[0],q[2]-q[0])@(f*k)>0 else [3,2,1,0]],[np.zeros((4,2))]),'Elbow_Joint_R','#ff7a18',.9)
    for i,h_ in enumerate((-.8,-.6,.65,.85)):p=s.cuelga(h_,0,.075);s.pieza('util%d'%i,une(tubo([p,p+[0,-.13,.01]],.008,6,arr=(1,0,0)),tubo([p+[-.02,-.13,.01],p+[.02,-.13,.01]],.013,6)),hi if i%2 else br,s.rig('Pelvis_Chassis'),50)
    s.ve(True,True,(.3,2.4));s.pinturas=[(lambda Q:np.clip(np.sin(Q[:,0]*37+Q[:,1]*21)*np.sin(Q[:,1]*31+Q[:,2]*27)*1.6-.8,0,1)*.35,'#1c1512')];s.fin((.95,.76,.66,1),arr=.8,tris=3800)
def f_malthor():
    ficha('malthor',{**FLACO,'neck':(1.05,1.0)},SECO,2.05,'old_caucasian_male','ice',{**VIEJO,**ENJUTO,'chin/chin-height-incr':.5},emp={'L':[.12,.35,.93],'R':[-.12,.35,.93]})
    s=Sastre('malthor');T=s.T;ne=T('lana','#201d26','#111014','#3a5a3c');ve=T('lana','#1c3a2c','#10231a','#8a7a3c');hu=T('hueso','#cfc6aa','#8e8264');br=T('hierro','#8a7440');cu=T('cuero','#3a241a');pap=T('fieltro','#c8bc98','#a0926a')
    s.pantalon(ne,None,.012,140);s.botas(ne,None,.05);s.tunica(ne,1.7,.02,tris=620,arruga=-.13);fv=s.faldon(ve,s.pie+.03,.17,12,.024,.022,rasga=.08,tris=620,rod=.6)
    for a,b in((.32,1.5),(-1.5,-.32)):s.faldon(ne,s.pie+.05,.22,7,.024,.034,rasga=.22,tris=280,angs=(a,b),n=60,rod=.6)
    s.cinto(cu,br,.05,.040);p=s.cuelga(0,.02,.075);s.craneo(p,.05,hu,s.rig('Pelvis_Chassis'),tris=200)
    # mangas anchas
    for q in'LR':
        a,b=s.c.brazo[q][1],s.c.brazo[q][2];ax,e1,e2=s._marco(a,b);dn=s.dir[q]([0,-1,0]);L=[]
        for t in np.linspace(.05,1.0,14):L.append([a+(b-a)*t+(.052+.055*t**1.5)*(np.cos(h)*e1+np.sin(h)*e2)+dn*(.10*t**2*max(0,(np.cos(h)*e1+np.sin(h)*e2)@dn)) for h in np.linspace(0,2*pi,36,endpoint=False)])
        g=anillos(L);n_=np.cross(g[0][36]-g[0][0],g[0][1]-g[0][0])@(g[0][0]-np.mean(L[0],0));o=s.pieza('manga'+q,g if n_>0 else gira(g),ne,s.el(q),230);bordea(o,(np.arange(len(g[0]))//36>=12)*1.);modif(o,'SOLIDIFY',thickness=.005,offset=-1);aplica(o)
    # costillas sobre el pecho
    bt=s.sup();G_=[]
    def surf(h,y,e=.012):u=np.array([np.sin(h),0,np.cos(h)]);r=bt.ray_cast(Vector(3*u+[0,y,0]),Vector(-u));return u*(3-(r[3] or 2.85)+e)+[0,y,0]
    for i in range(6):
        y=s.c.cuello-.14-i*.055
        for k in(1,-1):G_.append(tubo([surf(k*h,y-.02*np.sin(h*1.6)+.02*h) for h in np.linspace(.06,1.25-.06*i,12)],np.linspace(.011,.006,12),6))
    G_.append(tubo([surf(0,y,.016) for y in np.linspace(s.c.cuello-.11,s.cin+.10,10)],.014,7,arr=(1,0,0)));s.pieza('costillas',une(*G_),hu,s.c.pesa,620)
    s.capa(ne,s.pie+.05,s.hx*2.9,.20,sobre=(s.tun,));s.capucha(ne,lambda x,y,z:z>s.cc[2]+.0 and y>-.115 and y<.10 and abs(x)<.088,.030,s.menton-.13,12,tris=520)
    G_=[]
    for i in range(9):h=-1.2+i*.3;p=s.domo(0,h,1.0,s.cy+.035,.034);u=np.array([np.sin(h),0,np.cos(h)]);L=.055+.05*(1-abs(h)/1.3);G_.append(tubo([p-[0,.02,0],p+u*.012+[0,L*.5,0],p+u*.0+[0,L,0]],[.012,.009,.001],6,arr=(0,0,1)))
    s.pieza('corona',une(*G_,tubo([s.domo(0,h,1.0,s.cy+.035,.034) for h in np.linspace(-1.45,1.45,24)],.011,7)),hu,s.rig(s.H),380);s.luz(bola(s.domo(0,0,1.,s.cy+.035,.046),[.012,.016,.008],8,5),s.H,'#40e090',.7)
    for q,k in(('L',1),('R',-1)):
        p=np.array([k*s.hx*1.05,s.c.hombro+.095,-.0]);s.craneo(p,.058,hu,s.rig('Torso_Main'),(0,1,0),(k*.5,0,1),190);s.pieza('puas'+q,une(*[tubo([p+[k*.02,-.02,-.02],p+[k*(.09+.02*j),.03+.05*j,-.03-.02*j]],[.012,.001],6,arr=(0,0,1)) for j in range(3)]),hu,s.rig('Torso_Main'),60)
        for e in(1,-1):s.luz(bola(p+np.array([e*.017+k*.028,.0,.046]),[.009]*3,6,4),'Torso_Main','#40e090',.7)
    s.asta('R',hu,-1.0,.72,.016);p,d,f,l=s.eje('R');s.craneo(p+d*.80,.085,hu,s.el('R'),d,s.dir['R']([0,0,1])-0*d if abs(s.dir['R']([0,0,1])@d)<.9 else f,240)
    s.pieza('cuernos',une(*[tubo([p+d*.84+l*k*.06,p+d*.90+l*k*.13,p+d*1.02+l*k*.12],[.018,.014,.001],7,arr=f) for k in(1,-1)]),hu,s.el('R'),80);s.cristal([(p+d*.87,d,.17,.028)],'Elbow_Joint_R','#40e090',.6)
    # libro abierto sobre la mano izquierda
    p,d,f,l=s.eje('L');up=-f;u=d;v=np.cross(up,u);b0=p+up*.06
    pag=lambda z,a,k,g_:[b0+u*x+v*(k*y*a)+up*(z+.02*np.sin(pi*min(1,y*1.2))*g_) for x in(-.13,.13) for y in np.linspace(0,1,8)]
    for nm,mt,z,a,gg in(('tapa',cu,0,.115,1),('hojas',pap,.016,.105,1.4)):
        L=[[b0+u*x+v*y*a+up*(z+.022*np.sin(pi*min(1,abs(y)*1.1))*gg) for y in np.linspace(-1,1,17)] for x in np.linspace(-.13 if nm=='tapa' else -.12,.13 if nm=='tapa' else .12,6)];g=anillos(L,False);n=np.cross(g[0][17]-g[0][0],g[0][1]-g[0][0]);o=s.pieza(nm,g if n@up>0 else gira(g),mt,s.el('L'),90);modif(o,'SOLIDIFY',thickness=.008 if nm=='tapa' else .012,offset=-1);aplica(o)
    s.luz(une(*[(np.array([b0+u*x+v*y+up*.052,b0+u*(x+.03)+v*y+up*.052,b0+u*(x+.03)+v*(y+.008)+up*.052,b0+u*x+v*(y+.008)+up*.052]),[[0,1,2,3] if np.cross(u,v)@up>0 else [3,2,1,0]],[np.zeros((4,2))]) for x in(-.09,-.03,.03) for y in(-.07,-.045,.035,.06)]),'Elbow_Joint_L','#40e090',.6)
    s.rostro('eyebrow004',('#5a5650','#a8a296'),ojos='#70ffc0');s.ve(True,True,(1.7,2.5));s.fin(srgb('#7c8a80'),.7,.8,tris=3200,brillo=.8)
def f_gaspar():
    ficha('gaspar',{**GORDO,'upperleg':(.85,1.2),'lowerleg':(.9,1.1),'upperarm':(1.15,1.45),'lowerarm':(1.2,1.35),'spine02':(1.42,1.05,1.36),'spine01':(1.45,1.03,1.3),'head':(1.22,1.22),'foot':(1.75,1.9)},PANZA,2.12,'middleage_caucasian_male','ice',{**MED,'x:mouth-corner-puller':1.,'x:eyebrows-*-inner-up':.0,'x:eyebrows-*-down':.6,'x:mouth-retraction':.5,'chin/chin-prominent-incr':1.,'chin/chin-height-incr':.4,'cheek/*-cheek-bones-incr':.8,'eyes/*-eye-bag-incr':1.,'mouth/mouth-scale-horiz-incr':.8,'mouth/mouth-laugh-lines-in':1.,'eyes/*-eye-scale-incr':.4})
    s=Sastre('gaspar');T=s.T;am=T('lana','#c89a2c','#8e6a1a','#8a1c18');mo=T('lino','#5a2048','#3a1430','#c89a2c');ro=T('goma','#9a1814','#640e0c');bl=T('lino','#d0c8b4','#989078','#8a1c18');bcu=T('goma','#c8c0ac','#948a74');ne=T('fieltro','#1a1a20');ma=T('madera','#a0803c');ora=T('fieltro','#c86a1c')
    s.bombacho(mo,s.pie+.10,.075,560,.6);s.botas(ro,bcu,.03,.09,tris=340);o=s.tunica(am,1.72,.024,tris=900,arruga=-.18,cuadros=26);v=verts(o);bordea(o,((v[:,0]>0)&(np.abs(v[:,0])<s.hx*1.02))*1.)
    s.faldon(mo,s.cin-.16,.09,14,.02,.032,tris=300,sim=False,m=10);s.cinto(ro,T('hierro','#b08a3a'),.08,.045)
    for i in range(3):y=s.cin+.12+i*.13;r=s.sup().ray_cast(Vector((0,y,3)),Vector((0,0,-1)));s.pieza('pompon%d'%i,bola([0,y,r[0][2]+.018],[.034]*3,12,8),ora,s.rig('Torso_Main'),70)
    # gorguera
    y0=min(s.c.cuello+.015,s.menton-.03);z0=s.c.J('neck01')[2];hs=np.linspace(0,2*pi,160,endpoint=False)
    for j in range(2):
        L=[[ (.085+(.15-.03*j)*t)*np.sin(h),0,0] for h in hs for t in(0,)];L=[[np.array([(.09+(.17-.03*j)*t)*np.sin(h),0,z0+(.09+(.17-.03*j)*t)*np.cos(h)]) for h in hs] for t in np.linspace(0,1,8)];L=np.array(L);bg=s.sup(o)
        for i_ in range(8):
            for k_ in range(160):q=bg.ray_cast(Vector((L[i_,k_,0],s.menton+.1,L[i_,k_,2])),Vector((0,-1,0)));L[i_,k_,1]=max(y0-.02,(q[0][1] if q[0] is not None else -9)+.012)+.045*j+.03*(i_/7)*(1+np.sin(17*hs[k_]+j*2))
        for _ in range(3):L[:,:,1]=.5*L[:,:,1]+.25*(np.roll(L[:,:,1],1,1)+np.roll(L[:,:,1],-1,1))
        o_=o;o=s.pieza('gorguera%d'%j,anillos(L),bl,s.rig('Torso_Main'),620);bordea(o,(np.arange(len(verts(o)))//160>=7)*1.);o=o_
    for q in'LR':s.pon(s.concha('guante'+q,(s.c.dom==n_('Elbow_Joint_'+q))&(s.tb>1.82),.006,bl,1),s.el(q),420);s.aro(*s.c.brazo[q][1:],.78,'Elbow_Joint_'+q,'puno',bl,.045,.03,150)
    # mazo
    p,d,f,l=s.eje('R');s.asta('R',ma,-.28,.78,.022);h=p+d*.84;C=lambda t,r:[h+f*t+r*(np.cos(a)*d+np.sin(a)*l) for a in np.linspace(0,2*pi,24,endpoint=False)];g=anillos([C(t,r) for t,r in((-.21,.004),(-.21,.145),(-.20,.155),(-.14,.155),(-.13,.142),(.13,.142),(.14,.155),(.20,.155),(.21,.145),(.21,.004))]);v=g[0];n=np.cross(v[24*3]-v[24*2],v[24*2+1]-v[24*2])@(v[24*2]-(h-f*.2));o=s.pieza('mazo',g if n>0 else gira(g),T('goma','#a01c16','#6a100c','#d8b03c'),s.el('R'),320);bordea(o,(np.abs(np.abs((v-h)@f)-.17)<.035)*1.)
    # globos
    p=s.puno['L'];u=-s.dir['L']([0,-1,0]);e1=s.dir['L']([1,0,0]);e2=s.dir['L']([0,0,1])
    for (a,b,c_),col in zip(((.10,-.12,1.15),(-.03,.02,1.42),(.2,.08,1.32)),('#a81c18','#2c5a9a','#d0a02c')):
        q=p+e1*a+e2*b+u*c_;M=rot(np.array([0,1.,0]),u);b_=bola([0,0,0],[.125,.155,.125],16,11);s.pieza('globo%d'%len(s.pr),(b_[0]@M.T+q,b_[1],b_[2]),T('goma',col,rug=.2),s.el('L'),190);s.pieza('hilo%d'%len(s.pr),tubo([p,p*.5+q*.5+e1*.02,q-u*.15],.0025,4,arr=e1),bl,s.el('L'),20)
    s.rostro('eyebrow006',('#141010','#2a2020'),ojos='#ffe080');s.tonos('#8a2c08','#e87a20',60,ralo=.5,onda=9)
    for i in s.raices(lambda u,x,z,N:(.42<u<.80 and abs(x)>.72 and -.8<z<.35),130):x=np.sign(s.V[i,0]);s.tira(i,s.rg.uniform(.13,.24),[x*1.3,.45,s.rg.uniform(-.6,.4)],.07,s._m('m'),5,.15,.6,onda=.35)
    V=s.V;q=np.array([0,s.oj[1]-.045,s.nariz]);s.pieza('nariz',bola(q+[0,0,.004],[.030]*3,16,10),T('goma','#b41c16','#8a1410',rug=.18),s.rig(s.H),130)
    hc=s.domo(1.2,1.4,1.0,s.cy,-.012);M=rot(np.array([0,1.,0]),np.array([.28,.96,.0]));H_=lambda y,r:[hc+M@np.array([r*np.sin(a),y,r*np.cos(a)]) for a in np.linspace(0,2*pi,24,endpoint=False)];s.pieza('chistera',anillos([H_(.13,.003),H_(.132,.060),H_(.06,.055),H_(.006,.056),H_(.004,.095),H_(-.006,.095),H_(-.008,.003)]),ne,s.rig(s.H),220);s.pieza('chcinta',tubo(H_(.022,.0585),.009,6,True),ro,s.rig(s.H),70)
    oj=s.oj;boca=s.oj[1]-.088
    s.pinturas=[(lambda Q:((Q[:,1]>s.menton-.09)&(np.abs(Q[:,0])<.2))*.93,'#d8d2c4'),(lambda Q:((((np.abs(Q[:,0])-oj[0])/.020)**2<1)&(np.abs(Q[:,1]-oj[1])<.075)&(Q[:,2]>s.cc[2]+.03))*.9,'#22365a'),(lambda Q:((Q[:,0]/.052)**2+((Q[:,1]-boca-.32*np.abs(Q[:,0]))/.024)**2<1)*(Q[:,2]>s.cc[2]+.04)*.95,'#7a1010')]
    s.ve(True,True);s.fin((1,1,1,1),tris=3400,brillo=.3)
def f_gruben():
    ficha('gruben',FUERTE,MACHO,2.05,'old_caucasian_male','ice',{**MED,**DURO,'eyes/*-eye-bag-incr':.8},marca=.4)
    s=Sastre('gruben');T=s.T;li=T('burda','#6c6450','#484234');pa=T('burda','#3c3e44','#26272c');cu=T('cuero','#5a3820','#341e10');br=T('hierro','#a88030','#6e5018');hi=T('hierro','#7c7f84','#4e5156');ma=T('madera','#5c3c22');ro=T('fieltro','#8a1c16')
    s.pantalon(pa,None,.024,600,-.05);s.botas(cu,None,.2,doblez=T('cuero','#3a2414'));o=s.tunica(li,1.2,.030,y0=s.cin-.19,tris=820,arruga=-.16,escote=.08);s.cinto(cu,br,.065,.034)
    bt=s.sup()
    for k in(1,-1):
        L=[]
        for t in np.linspace(0,1,40):
            a=t*pi;y=s.cin+.03+(s.c.hombro+.12-s.cin)*np.sin(a)**.8;zz=np.cos(a);x=k*(.085+.03*np.sin(a));r=bt.ray_cast(Vector((x,y if y<s.c.hombro+.0 else s.c.hombro,2*np.sign(zz))),Vector((0,0,-np.sign(zz))));L.append([x,y,(r[0][2] if r[0] is not None else 0)+.008*np.sign(zz)])
        L=np.array(L);top=np.arange(15,25)
        for i in range(12,28):r=bt.ray_cast(Vector((L[i,0],s.c.alto,np.interp(i,[12,27],[.07,-.09]))),Vector((0,-1,0)));L[i]=[L[i,0],(r[0][1] if r[0] is not None else s.c.hombro)+.007,np.interp(i,[12,27],[.07,-.09])]
        s.pieza('tirante%d'%k,correa(L,np.cross(np.gradient(L,axis=0),[1.,0,0])*(1 if np.cross(np.gradient(L,axis=0)[3],[1.,0,0])[2]>0 else -1),.019,.005,False),cu,s.c.pesa,170)
    s.brazales(cu,None,1.35,1.92,.010)
    cy=s.cy+.0;s.casquete(br,cy,.026,0,420);s.ala(br,cy,1.0,1.28,.01,hol=.026,tris=260);s.pieza('cresta',tubo([s.domo(f,0 if f<1.57 else pi,1.02,cy,.026) if f<1.57 else s.domo(pi-f,pi,1.02,cy,.026) for f in np.linspace(.1,3.0,20)],.013,7,arr=(1,0,0)),br,s.rig(s.H),110)
    p=s.domo(.42,0,1.03,cy,.03);s.pieza('foco',tubo([p-[0,0,.02],p+[0,0,.03],p+[0,0,.034]],[.040,.044,.036],14,arr=(0,1,0)),hi,s.rig(s.H),130);s.luz(bola(p+[0,0,.026],[.034,.034,.018],12,6),s.H,'#ffe090',.9)
    p,d,f,l=s.eje('R');s.asta('R',ma,-.30,.80,.019);h=p+d*.76
    s.pieza('pico',tubo([h+f*t*.46-d*.13*t*t for t in np.linspace(-1,1,21)],[.003 if abs(t)==1 else .014+.026*(1-abs(t)) for t in np.linspace(-1,1,21)],8,arr=l,plano=.8),hi,s.el('R'),200);s.loft('R',[(.70,.034,.034),(.81,.034,.034)],hi,50);s.farol('L',br)
    for i in range(4):q=s.cuelga(.55+i*.13,-.045,.066);s.pieza('dina%d'%i,une(tubo([q+[0,-.085,.0],q+[0,.045,0]],.0165,8,arr=(1,0,0)),tubo([q+[0,.045,0],q+[.006,.07,.004]],.003,4,arr=(1,0,0))),ro,s.rig('Pelvis_Chassis'),36)
    a=np.array([s.hx*1.02,s.c.hombro+.06,-.03]);s.cristal([(a,[.5,1,-.1],.34,.036),(a+[.05,-.02,.03],[1,.7,.2],.25,.028),(a+[-.05,0,-.03],[.05,1,-.35],.24,.027),(a+[.03,-.02,-.06],[.9,.5,-.6],.2,.024),(a+[0,.0,.05],[.35,.8,.6],.17,.02)],'Torso_Main','#70c8e0',.35)
    s.rostro('eyebrow008',('#2a2826','#6a6660'),ojos='#c8f0ff');s.tonos('#2c2a28','#8a857c',52);s.barba((.13,.22),130);s.melena((.12,.18),70,.045,.6,.1)
    s.pinturas=[(lambda Q:np.clip(np.sin(Q[:,0]*41+Q[:,1]*27)*np.sin(Q[:,1]*37+Q[:,2]*29)*1.7-.7,0,1)*.55,'#17161a')];s.ve(True,True,(.9,2.4),(s.c.cuello-.2,9),cy=cy+.02);s.fin(srgb('#8a9298'),.6,.8,tris=3400,brillo=.9)
def f_vladrek():
    ficha('vladrek',{**FLACO,'spine02':(1.22,1.05,1.12),'spine01':(1.28,1.04,1.15),'clavicle':(1.3,1.1),'upperarm':(1.2,1.12),'lowerarm':(1.35,1.15),'wrist':(1.6,1.4),'upperleg':(1.0,1.0),'neck':(1.0,1.1)},HOMBRE,2.12,'middleage_caucasian_male','brownlight',{**MED,**ENJUTO,'ears/*-ear-shape-pointed':1.,'ears/*-ear-scale-incr':1.,'eyebrows/eyebrows-angle-up':.6,'x:eyebrows-*-extern-up':.8,'nose/nose-curve-convex':.5,'chin/chin-prominent-incr':.5,'x:mouth-open':.25},abierta='L')
    s=Sastre('vladrek');T=s.T;ne=T('lana','#1c181e','#100d11','#8a6a30');chal=T('lana','#5a1218','#380a0e','#a8823c');bl=T('lino','#b8b0a0','#847c6c');for_=T('lana','#5e1016','#3c080c');or_=T('hierro','#b08a3c');cu=T('cuero','#161214',rug=.4);mem=T('cuero','#4a1418','#2a0a0d',esc=.3);hu=T('cuero','#3a2c30','#22181b');pap=T('hueso','#d8d0b8')
    s.pantalon(ne,None,.012,460);s.botas(cu,None,.30,.03);s.tunica(bl,1.80,.016,tris=640,arruga=-.18,escote=.10);o=s.coraza(chal,.026,ancho=.86,tris=560,escote=.17,y0=s.cin-.10,esc=1.2)
    s.faldon(ne,s.rod-.12,.12,6,.02,.03,angs=(.75,2*pi-.75),rasga=.06,tris=460,n=100);s.cinto(cu,or_,.045,.036)
    for i in range(4):y=s.cin+.05+i*.06;r=s.sup(o).ray_cast(Vector((0,y,3)),Vector((0,0,-1)));s.pieza('bot%d'%i,bola([0,y,r[0][2]+.004],[.009,.009,.005],8,5),or_,s.rig('Torso_Main'),20)
    # cuello alto
    y0=s.c.cuello-.03;z0=s.c.J('neck01')[2];L=[]
    for t in np.linspace(0,1,9):L.append([np.array([(.10+.115*t)*np.sin(h),y0+.26*t*(1-.25*max(0,-np.cos(h))**2)*(.75+.25*abs(np.sin(h))),z0-.0+(.10+.10*t)*np.cos(h)]) for h in np.linspace(.62,2*pi-.62,46)])
    g=anillos(L,False);v=g[0];n=np.cross(v[46]-v[0],v[1]-v[0])@(v[0]-[0,y0,z0]);g=g if n>0 else gira(g);s.pieza('cuelloalto',g,ne,s.rig('Torso_Main'),190);s.pieza('forro',gira((g[0]-(g[0]-[0,0,z0])*[1,0,1]*.035,g[1],g[2])),for_,s.rig('Torso_Main'),190)
    # medallón y chorrera
    r=s.sup().ray_cast(Vector((0,s.c.cuello-.17,3)),Vector((0,0,-1)));p=np.array(r[0])+[0,0,.018];s.pieza('medalla',tubo([p+[.030*np.cos(a),.030*np.sin(a),0] for a in np.linspace(0,2*pi,18,endpoint=False)],.007,6,True,arr=(0,0,1)),or_,s.rig('Torso_Main'),90);s.luz(bola(p,[.026,.026,.012],12,6),'Torso_Main','#c01020',.5);s.pieza('cadena',une(*[tubo([p+[0,.034,0],np.array([k*.075,s.c.cuello-.02,.075]),np.array([k*.10,s.c.cuello+.02,-.0])],.0035,5) for k in(1,-1)]),or_,s.rig('Torso_Main'),50)
    s.alas(hu,mem,1.08);s.brazales(ne,or_,1.55,1.9,.02)
    for q in'LR':
        f=lambda b:(s.h.H[s.h.b(b+'.'+q)],s.h.T[s.h.b(b+'.'+q)])
        s.pieza('garras'+q,une(*[tubo([b-(b-a)*.35,b+(b-a)*.35,b+(b-a)*1.1+[0,-.006,0]],[.0085,.0065,.0008],6,arr=(0,0,1)) for a,b in [f('finger%d-3'%i) for i in range(2,6)]]),T('hueso','#4a3c30'),s.el(q),110)
    s.rostro('eyebrow010',('#100c0c','#241c1c'),ojos='#ff5040');yb=s.oj[1]-.082
    s.pieza('colmillos',une(*[tubo([[k*.0135,yb+.006,s.nariz-.032],[k*.014,yb-.004,s.nariz-.028],[k*.0135,yb-.016,s.nariz-.028]],[.0036,.0030,.0005],6,arr=(0,0,1)) for k in(1,-1)]),pap,s.rig(s.H),40)
    s.tonos('#0c0a0c','#3a3036',70,onda=2);s.melena((.16,.24),150,.045,.92,.55,copa=170,caida=.25,onda=0,cae=-.004,zc=.86)
    s.pinturas=[(lambda Q:((((np.abs(Q[:,0])-s.oj[0])/.030)**2+((Q[:,1]-s.oj[1])/.022)**2<1)&(Q[:,2]>s.cc[2]+.03))*.5,'#3a1420')];s.ve(True,True,(1.7,2.6),(s.c.cuello-.2,9));s.fin(srgb('#a8a4a8'),.62,.7,tris=3600,brillo=.9)
def f_sir_malrec():
    ficha('sir_malrec',BESTIA,MACHO,2.4,'old_caucasian_male','ice',{**VIEJO,**ENJUTO})
    s=Sastre('sir_malrec');T=s.T;ne=T('hierro','#3a3d46','#1e2026');ne2=T('hierro','#24262c','#121317');pl=T('hierro','#8a8478','#5a564c');ma=T('malla','#3c3e44','#24262a');tel=T('lana','#3a1a2a','#22101a','#5c5a60');cu=T('cuero','#1c1614');hu=T('hueso','#c8c0a8','#8a8068')
    s.pantalon(ma,s.pie+.02,.016,380);s.tunica(ma,1.86,.016,tris=440,arruga=0);o=s.coraza(ne,.044,ancho=.92,suave=10,laminas=0,y0=s.cin+.10,tris=760);s.pon(s.concha('vientre',s.tr&(s.y>s.cin-.03)&(s.y<s.cin+.16),.032,ne2,8,2),s.c.pesa,200)
    fa=s.faldon(tel,s.rod-.26,.12,8,.022,.034,rasga=.3,tris=460,sobre=(s.pan,))
    for i in range(6):s.panel(ne,-2.62+i*1.047,.88,s.cin+.01,s.cin-.26,.085,abre=.08,off=.05)
    s.cinto(cu,None,.07,.058);p=s.cuelga(0,.02,.095);s.craneo(p,.062,hu,s.rig('Pelvis_Chassis'));r=s.sup(o).ray_cast(Vector((0,s.c.cuello-.22,3)),Vector((0,0,-1)));p=np.array(r[0])+[0,0,.012];s.craneo(p,.085,pl,s.rig('Torso_Main'),tris=260)
    for k in(1,-1):s.luz(bola(p+[k*.026,-.002,.066],[.013]*3,7,5),'Torso_Main','#60c8ff',.8)
    s.botas(ne2,None,.06,.05);s.grebas(ne,pl,.022);s.hombreras(ne,pl,4,k=1.18,tris=520)
    for q in'LR':
        a,b=s.c.brazo[q][:2];ax=(b-a)/np.linalg.norm(b-a);k=1 if q=='L' else -1;up=np.array([k*.4,.9,0.]);R=(s.RB[q]+.03)*1.15;s.pieza('puas'+q,une(*[tubo([a+ax*(-.05+.055*j)+up*R*.85+[0,0,z],a+ax*(-.05+.055*j)+up*(R+.17-.03*j)+[k*.02,0,z*1.8]],[.024,.001],8,arr=(0,0,1)) for j in range(3) for z in(-.05,.05)]),pl,s.rig('Arm_Or_Foreleg_'+q),130)
        for h,r_ in((s.c.pierna[q][1],.075),):s.pieza('rodillera'+q,une(bola(h+[0,.0,.055],[r_*1.1,r_*1.1,.06],14,8),tubo([h+[0,0,.10],h+[0,.02,.19]],[.024,.001],7)),ne,s.rig('Knee_Hock_'+q),130)
        s.pon(s.concha('guante'+q,(s.c.dom==n_('Elbow_Joint_'+q))&(s.tb>1.15)&(s.tb<1.95),.024,ne,6),s.el(q),240);s.aro(*s.c.brazo[q][1:],.22,'Elbow_Joint_'+q,'ag',pl,.03,.009);s.aro(*s.c.brazo[q][1:],.86,'Elbow_Joint_'+q,'ag',pl,.03,.009);s.pon(s.concha('mano'+q,(s.c.dom==n_('Elbow_Joint_'+q))&(s.tb>1.88),.006,ne2,1),s.el(q),380)
    s.capa(tel,s.pie+.08,s.hx*2.7,.30,sobre=(o,fa),tris=620)
    e=s.oj[1];ab=lambda x,y,z:not(z>s.cc[2] and (abs(y-abs(x)*.22+.004)<.0095 and .008<abs(x)<.072 or (y<-.06 and y>-.13 and abs(((x*60)%1)-.5)<.2 and abs(x)<.045)))
    s.capucha(ma,lambda x,y,z:y>-.05,.018,s.menton-.10,tris=200);s.yelmo(ne,s.menton-.03,ab,hol=.026,cierra=.16,tris=1150,atras=.03);ce,rx,rz,fr=s.yel;s.banda(pl,s.cy+.03,.032,.010);s.pieza('nervio',tubo([s.domo(f,0,1.03,s.cy,.026) for f in np.linspace(1.5,.1,10)]+[[0,e+.01,ce[2]+rz+fr+.004],[0,e-.05,ce[2]+rz+fr+.006]],.010,7,arr=(1,0,0)),pl,s.rig(s.H),110)
    s.pieza('cuernos',une(*[tubo([[k*(rx*.8),s.cy+.05,ce[2]],[k*(rx+.07),s.cy+.055,ce[2]],[k*(rx+.15),s.cy+.10,ce[2]+.01],[k*(rx+.17),s.cy+.20,ce[2]+.02],[k*(rx+.12),s.cy+.31,ce[2]+.03],[k*(rx+.05),s.cy+.39,ce[2]+.05]],[.036,.036,.032,.026,.016,.002],10,arr=(0,0,1)) for k in(1,-1)]),T('hueso','#4a4440','#2a2624'),s.rig(s.H),300)
    for k in(1,-1):s.luz(bola([k*s.oj[0],e+.004,s.oj[2]+.032],[.028,.009,.008],10,6),s.H,'#70d0ff',1.)
    s.espada('R',1.6,.088,ne2,pl,cu,.014,.21,.038,tris=260,ancha=.75);p,d,f,l=s.eje('R')
    s.craneo(p+d*.10*s.E+l*.02,.05,hu,s.el('R'),d,l,160)
    for k in(1,-1):
        q=[p+d*t+f*x*.0165+l*k*.0155*(1-.35*(t-.2)/1.2) for t,x in((.2,-1),(1.4,-.7),(1.46,0),(1.4,.7),(.2,1))];n=np.cross(q[1]-q[0],q[3]-q[0]);s.luz((np.array(q),[[0,1,2,3,4] if n@(l*k)>0 else [4,3,2,1,0]],[np.zeros((5,2))]),'Elbow_Joint_R','#58c0ff',.9)
    s.cristal([(p+d*t+f*x*.075,f*x+d*.6,.10,.016) for t,x in((.5,1),(.8,-1),(1.05,1),(.35,-1))],'Elbow_Joint_R','#9adcff',.5)
    s.rostro('eyebrow004');s.ve(False,False);s.vis|=s.cabV&(s.V[:,2]>s.cc[2])&(np.abs(s.y-e)<.05);s.fin((.18,.18,.2,1),tris=460,tapado=True)
def f_brack():
    ficha('brack',{**BESTIA,'spine04':(1.35,1.02,1.35)},MACHO,2.18,'old_caucasian_male','ice',{**VIEJO,**DURO,'eyes/*-eye-bag-incr':1.,'x:mouth-open':.2},marca=.4)
    s=Sastre('brack');T=s.T;az=T('lana','#22304a','#141c2c','#8a7a4a',mugre=.7);li=T('burda','#7a7862','#4e4e3e');pa=T('burda','#4a4434','#2c2a20');cu=T('cuero','#3a2c20');br=T('hierro','#8a7a3c','#4c6a50');ox=T('hierro','#5a4030','#332620',metal=.7,rug=.6);pe=T('hueso','#a8a48c','#6a6a58',esc=.05);so=T('burda','#8a7a54')
    s.pantalon(pa,s.pie+.13,.02,520,-.08);s.pon(s.concha('camisa',s.tr&(s.y>s.cin-.05)&(s.y<s.c.cuello-.10),.012,li,6),s.c.pesa,260);ab=lambda y:.06+.10*np.clip((s.c.cuello-y)/.5,0,1)
    o=s.tunica(az,1.35,.028,tris=1000,arruga=-.12,abierta=ab,y0=s.cin-.05);fa=s.faldon(az,s.rod-.05,.15,8,.026,.05,angs=(.62,2*pi-.62),rasga=.30,tris=560,sobre=(s.pan,),n=110);s.cinto(cu,br,.07,.034);s.botas(cu,None,.10)
    bt=s.sup(o)
    for i in range(4):
        for k in(1,-1):
            y=s.cin+.06+i*.085;r=bt.ray_cast(Vector((k*(ab(y)+.035),y,3)),Vector((0,0,-1)))
            if r[0] is not None:s.pieza('bot%d%d'%(i,k),bola([k*(ab(y)+.035),y,r[0][2]+.004],[.014,.014,.007],9,5),br,s.rig('Torso_Main'),28)
    # percebes
    V=s.V;sel=np.where(((V[:,0]>s.hx*.7)&(s.y>s.c.hombro-.12)&(V[:,2]>-.12)&(s.tr|s.br)&(s.tb<.7))|((s.tb>1.35)&(s.tb<1.7)&(V[:,0]<0)))[0];rg=s.rg;G_={}
    for i in rg.choice(sel,26,False):
        n=s.c.N[i];p=V[i]+n*(.036 if s.tb[i]<1.35 else .0);r=rg.uniform(.014,.034);u=np.cross(n,[.3,.2,.9]);u/=np.linalg.norm(u);v=np.cross(n,u);C=lambda h,k:[p+n*h*r+r*k*(1+.10*np.sin(4*a))*(np.cos(a)*u+np.sin(a)*v) for a in np.linspace(0,2*pi,10,endpoint=False)];g=anillos([C(.45,.2),C(1.15,.45),C(1.0,.62),C(-.4,1.25)]);vv=g[0];ok=np.cross(vv[30]-vv[20],vv[21]-vv[20])@(vv[20]-p-n*r*1.0)>0;G_.setdefault(int(s.c.dom[i]),[]).append(g if ok else gira(g))
    for k,g in G_.items():s.pieza('percebes%d'%k,une(*g),pe,s.rig(JUEGO[k]),44*len(g))
    # ancla
    p,d,f,l=s.eje('R');f,l=l,-f;s.loft('R',[(-.30,.022,.022),(.0,.022,.022),(.95,.034,.030),(1.0,.034,.030)],ox,120);h=p+d*.97;arc=[h+f*.36*np.sin(a)-d*(.30*(1-np.cos(a))-.03) for a in np.linspace(-1.15,1.15,19)];G_=[tubo(arc,[.024+.022*(1-abs(t)) for t in np.linspace(-1,1,19)],9,arr=l)]
    for k,e in((0,arc[0]),(1,arc[-1])):
        t=(arc[0]-arc[1]) if k==0 else (arc[-1]-arc[-2]);t/=np.linalg.norm(t);b=np.cross(t,l);G_.append(tubo([e-t*.06,e+t*.0,e+t*.09],[.06,.055,.002],8,plano=.35,arr=b))
    s.pieza('ancla',une(*G_,tubo([p-d*.18+l*x for x in(-.17,0,.17)],[.018,.022,.018],8,arr=d)),ox,s.el('R'),420);s.pieza('argolla',tubo([p-d*.35+d*.055*np.cos(a)+f*.055*np.sin(a) for a in np.linspace(0,2*pi,18,endpoint=False)],.010,6,True,arr=l),ox,s.el('R'),90)
    # cadena cruzada
    L=[]
    for i in range(26):
        h_=-1.25+2.5*i/25;y=s.cin+.28-.20*np.sin(h_);u=np.array([np.sin(h_),0,np.cos(h_)]);r=bt.ray_cast(Vector(3*u+[0,y,0]),Vector(-u));R=3-(r[3] or 2.85);R=max(R,s.c.radio(y,h_)+.02);L.append(u*(min(R,s.hx/max(abs(u[0]),.01))+.02)+[0,y,0])
    G_=[]
    for i in range(1,25):
        t=L[i+1]-L[i-1];t/=np.linalg.norm(t);n=L[i]*[1,0,1];n/=np.linalg.norm(n);b=np.cross(t,n);w=b if i%2 else n;G_.append(tubo([L[i]+t*.034*np.cos(a)+w*.017*np.sin(a) for a in np.linspace(0,2*pi,12,endpoint=False)],.006,5,True,arr=np.cross(t,w)))
    s.pieza('cadena',une(*G_),ox,s.c.pesa,900)
    s.rostro('eyebrow012',('#1c2a1c','#4a5a38'),ojos='#d8fff0');s.tonos('#1a2818','#6a7c44',26,ralo=.5,onda=12);s.barba((.16,.30),120,.05,onda=.25);s.melena((.24,.42),150,.05,.95,.5,copa=130,onda=.22,zc=.86)
    s.pinturas=[(lambda Q:np.clip(np.sin(Q[:,0]*35+Q[:,1]*25)*np.sin(Q[:,1]*29+Q[:,2]*33)*1.8-.7,0,1)*.5,'#24382c')];s.ve(True,True,(1.0,2.4),(s.c.cuello-.25,9),(s.pie,s.pie+.35));s.fin(srgb('#7a9a88'),.75,.9,tris=3900,brillo=.8)
if __name__=='__main__':usa_ficha(sys.argv[1])
