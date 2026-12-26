# Protagonistas, primera tanda: caballero, maga, aviador y gato aventurero.
from heroe import *
from fauna import _malla,_bvh
def f_nico():
    s=nuevo('nico','espada','#f6c8a4');T=s.T;s.cuerpo_h();s.cara_j('#2c84e8','#8cd8ff','#6c3410','feliz',pecas=True,cejas=(-.004,.012,.010))
    pe=T('pelaje','#8c4c1c','#6c3410','#c88040',rel=.6,rug=.65);s.casquete(pe,1.60,1.20,lado=1.44);L=[]
    for az,x,l in zip(np.linspace(-.95,.95,8),(-.9,-.65,-.35,.1,.45,.7,.85,1.),(.20,.19,.17,.15,.17,.19,.20,.20)):L.append((az,.86,(x*.8,-.6,.6),l*1.12,.056,.10))
    s.peina('flequillo',pe,L);L=[]
    for el,n,l,w,sa in((1.05,7,.30,.080,.55),(.55,9,.30,.076,.40),(.12,9,.25,.070,.30)):
        for k,az in enumerate(np.linspace(pi-1.75,pi+1.75,n)):L.append((az+.12*np.sin(k*5.),el+.05*np.sin(k*7.),(np.sin(az)*.6+.18*np.sin(k*3.),-.7,np.cos(az)*.6),l*(1+.14*np.sin(k*4.)),w,sa))
    L+=[(.25,1.30,(.75,.35,-.5),.24,.066,.9),(-.55,1.22,(-.8,.35,-.45),.22,.064,.9),(1.6,1.35,(.5,.3,-.8),.25,.066,.9),(-2.2,1.35,(-.4,.3,-.9),.25,.066,.9),(3.1,1.2,(.05,.2,-1),.24,.066,.9)];s.peina('melena',pe,L)
    az=TELA(s,'#2c64c8','#1c48a0','#f8d048');bl=TELA(s,'#fbf6ea','#e4dac4');ac,or_=ACERO(s),DOR(s);cu=CUERO(s);s.camisa(bl,.62,1.085,1.45,.010);s.concha('tabardo',az,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.60,1.080-V[:,1]),.150-np.abs(V[:,0])),.028,.010,520)
    s.coraza_(ac,or_);z=s.radio(.90,0)+.076;s.pieza('emblema',une(pon(torneado([(.036,-.006),(.036,.004),(.026,.012),(.001,.014)],20),(0,.900,z),(0,.02,1))),or_,s.rig('body'),110);s.pieza('gemae',bola((0,.900,z+.012),(.018,.018,.010),12,8),T('laca','#e8304c',rug=.06),s.rig('body'),70)
    s.faldon('faldon',az,.675,.455,.085,8,.008,.030,560);s.calzon(TELA(s,'#6c5038','#543c28'),.16,.69,.012,ar=.002);s.botas(cu,T('cuero','#3c2414','#2c180c',rug=.7),.265,T('cuero','#a86c34','#8c5424',rug=.5));s.cinto_h(cu,or_);s.bolsa(cu,or_,-1.25)
    s.hombreras(ac,or_);s.guante_(cu,1.42,puño=T('cuero','#a86c34','#8c5424',rug=.5));ro=TELA(s,'#e03430','#b81c20','#f8c840');s.capa_h(ro,1.03,.24,.19,1.30,TELA(s,'#f8c048','#e0a028'))
    s.aro_('cuello',ro,1.085,.028,.034,ondas=.08,h='body',tris=300,plano=1.2)
    s.espada('R',.44,(.10,.55,.75),.036);s.rodela(az,or_,.165,(.80,.05,.60),(.045,.0,.030));s.fin()
def f_luna():
    tiro_(PU*[-1,1,1]+A_([0.06, 0.97, 0.2])*0.62,'R');s=nuevo('luna','baston','#f8d4bc',rubor='#f08c98');T=s.T;s.cuerpo_h(.94,.92,.92,.94,1.02,.92);s.cara_j('#8c44e0','#e0a0ff','#8c5cd0','dulce',ojo=(.047,.066),pestaña=2,cejas=(.002,.012,.0),grueso=.008,barbi=.85,cara=.97)
    pe=T('pelaje','#b48cf4','#9468dc','#e8d0ff',rel=.55,rug=.6);s.casquete(pe,1.58,1.14,lado=1.38);L=[]
    for az,x in zip(np.linspace(-.92,.92,9),(-.45,-.3,-.18,-.06,.08,.18,.28,.38,.5)):L.append((az,.72,(x,-1,.45),.185-.035*abs(np.sin(az*9)),.046,.12))
    s.peina('flequillo',pe,L);L=[]
    for k in(1,-1):L+=[(k*1.18,.62,(k*.18,-1,.10),.50,.052,.0),(k*1.42,.55,(k*.14,-1,.0),.56,.060,.04)]
    s.peina('laterales',pe,L,caida=.25);L=[]
    for el,n,l,sa in((.85,7,.66,.10),(.40,8,.56,.16)):
        for k,az in enumerate(np.linspace(pi-1.45,pi+1.45,n)):L.append((az,el,(np.sin(az)*.45,-1,np.cos(az)*.45),l*(1+.07*np.sin(k*4.)),.078,sa))
    s.peina('melena',pe,L,mueve='hair',caida=.22,n=13)
    no=TELA(s,'#38307c','#282060','#f8d048');mo=TELA(s,'#6c4cc0','#5438a0','#f8d048');or_=DOR(s);cr=TELA(s,'#fdf6ff','#e8dcf4');s.camisa(mo,.60,1.090,1.72,.014,tris=1500);s.concha('corpiño',no,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.64,.90+.12*np.clip(np.abs(V[:,0])-.02,0,.1)-V[:,1]),1),.028,.009,520)
    s.faldon('falda',mo,.70,.36,.115,9,.016,.026,820);s.faldon('enagua',cr,.68,.335,.100,11,.014,.012,560);s.calzon(T('lino','#282050','#1c163c','#8c70d8',rel=.3,esc=.05),.10,.66,.008,ar=0.);s.botas(CUERO(s,'#5c3480','#40205c'),T('cuero','#281638','#1c1028',rug=.6),.27,cr,.92,.95,.060);s.cinto_h(CUERO(s,'#f0b040','#d08c24'),or_,.690,.018,.032)
    for q,k in(('L',1),('R',-1)):a=es.P['fore_L']+(es.P['hand_L']-es.P['fore_L'])*.62;b=a+s.dm*.085;W=s.rig('fore_'+q);g=anillos([[(a+s.dm*t+(np.cross(s.dm,[0,0,1.])/np.linalg.norm(np.cross(s.dm,[0,0,1.]))*np.cos(h)+np.cross(s.dm,np.cross(s.dm,[0,0,1.])/np.linalg.norm(np.cross(s.dm,[0,0,1.])))*np.sin(h))*r)*[k,1,1] for h in np.linspace(0,2*pi,24,endpoint=False)] for t,r in((-.03,.046),(0,.054),(.035,.068),(.065,.084))]);n=np.cross(g[0][48]-g[0][24],g[0][25]-g[0][24]);g=g if n@(g[0][24]-a*[k,1,1])>0 else gira(g);o=s.pieza('campana'+q,g,mo,W,190);bordea(o,np.repeat([0,0,0,1.],24));modif(o,'SOLIDIFY',thickness=.008,offset=-1);aplica(o)
    s.capa_h(no,1.035,.52,.13,1.55,TELA(s,'#f0a8d8','#d888c0'),8,.012,.028);z=s.radio(1.0,0)+.040;s.pieza('brochel',pon(tubo([(.030*np.sin(a),0,.030*np.cos(a)) for a in np.linspace(.6,2*pi-.6,16)],np.interp(np.linspace(0,1,16),[0,.5,1],[.003,.013,.003]),8,arr=(0,1,0)),(0,1.0,z),(0,.02,1)),or_,s.rig('body'),110)
    c=s.mago(no,CUERO(s,'#f0b040','#d08c24'),1.630,.262,.455,.44,(.16,0,-.14),(0,0,-.035));rng=np.random.default_rng(4)
    def estrella(p,n,r):n=A_(n)/np.linalg.norm(n);G=[tubo([A_(p)-n*.004,A_(p)+n*.007],[r*.5,r*.42],10,arr=(.3,1,.1))];x=np.cross(n,[0,1,.1]);x/=np.linalg.norm(x);y=np.cross(n,x);return une(*G,*[tubo([A_(p),A_(p)+(x*np.cos(a)+y*np.sin(a))*r*1.25],[r*.46,.001],6,arr=tuple(n),plano=.3) for a in np.arange(5)*2*pi/5+.3])
    G=[]
    for t,a in((.16,.5),(.22,-.45),(.34,.1),(.18,2.2),(.30,3.4),(.2,4.6)):r=.262*1.04*(1-t)**.85;q=A_(c)+[.16*t**2.4,.44*(t-.22*t**3),-.14*t**2.2];n=A_([np.sin(a),.45,np.cos(a)]);G.append(estrella(q+A_([np.sin(a),0,np.cos(a)])*(r+.004),n,.026))
    s.pieza('estrellas',une(*G),or_,s.rig('head'),420)
    p,d=s.palo('R',T('madera' if 0 else 'cuero','#8c5c34','#6c4020',rug=.6),(.50,.46),.0165,(.06,.97,.20),'baston');x=A_([1.,0,0]);x-=d*(x@d);x/=np.linalg.norm(x);cc=p+d*.095;s.pieza('luna',tubo([cc+(x*np.sin(a)+d*np.cos(a))*.088 for a in np.linspace(.75,2*pi-.35,22)],np.interp(np.linspace(0,1,22),[0,.5,1],[.003,.030,.003]),10,arr=tuple(np.cross(x,d))),or_,s.rig('arm_R'),260);s.pieza('anillob',une(bola(p,[.026]*3,10,8),bola(p-d*.06,[.021]*3,10,8)),or_,s.rig('arm_R'),120);s.luz(bola(cc+x*.012,[.040]*3,14,10),'hand_R','#c8a0ff',.9);orbe_(s,'#ffe88a','#c89cff');s.fin()
def f_max():
    s=nuevo('max','punos','#f0b88c');T=s.T;s.cuerpo_h(1.04,1.02,1.05,1.02);s.cara_j('#3c9c34','#b8f068','#c8541c','risa',pecas=True,cara=1.05)
    pe=T('pelaje','#f0742c','#d0541c','#ffb060',rel=.6,rug=.65);cu=CUERO(s,'#8c5428','#6c3c18');or_=DOR(s);bo=T('lana','#fdf2dc','#e8d8b8',rel=.7,esc=.06,rug=.95)
    s.casquete(cu,1.585,1.19,.030,1.30,1000,.014,'gorro');s.filo('ribete',bo,1.590,1.195,1.305,.036,.024);L=[]
    for az,x in zip(np.linspace(-.55,.60,6),(-.8,-.5,-.1,.4,.7,.95)):L.append((az,.55,(x,-.55,.55),.150,.052,.10))
    s.mata('flequillo',pe,L,tris=560,out=.016)
    for k in(1,-1):s.pieza('orejera%d'%k,pon(torneado([(.001,-.02),(.070,-.02),(.078,.0),(.066,.024),(.001,.030)],20),(k*.262,1.335,-.030),(k,.05,.05)),cu,s.rig('head'),150);s.pieza('remache%d'%k,bola((k*.297,1.335,-.029),[.016]*3,8,6),or_,s.rig('head'),50);s.mechones('patilla%d'%k,[((k*.225,1.42,.085),(k*.05,-1,.35),.13,.034,0)],pe,'head',tris=70)
    # gafas de aviador en la frente
    for k in(1,-1):
        p,n=s.sup(k*.36,.66);n=n+A_([0,-.10,.15]);n/=np.linalg.norm(n);p=p+n*.050;s.pieza('gafa%d'%k,pon(torneado([(.062,-.030),(.082,-.030),(.086,-.008),(.080,.014),(.066,.018),(.062,.006)],26),p,n),or_,s.rig('head'),230);s.pieza('cristal%d'%k,pon(torneado([(.064,-.004),(.050,.012),(.026,.020),(.001,.022)],22),p,n),T('laca','#5cc8f4','#38a0dc',rug=.03),s.rig('head'),110)
    s.pieza('puente',tubo([s.sup(-.12,.66)[0]+[0,0,.052],s.sup(0,.67)[0]+[0,.004,.060],s.sup(.12,.66)[0]+[0,0,.052]],[.015]*3,8,arr=(0,1,0)),or_,s.rig('head'),60);P=[s.sup(a,.66-.30*sua(A_(abs(a)),.6,2.6)) for a in np.r_[np.linspace(.68,pi,14),np.linspace(-pi+.2,-.68,13)]];s.pieza('correag',tubo([p+n*.046 for p,n in P],.019,7,arr=(0,1,0),plano=1.3) if 0 else tubo([p+n*.046 for p,n in P],.017,7,arr=(0,1,0)),CUERO(s,'#4c2c18','#38200f'),s.rig('head'),260)
    am=T('cuero','#f8b828','#e09814','#fff0b0',rug=.5,rel=.35,esc=.06);bl=TELA(s,'#fdf8ee','#e4dccc');s.camisa(bl,.62,1.085,.2,.010,tris=700);s.camisa(am,.655,1.090,1.80,.026,.014,1900,lambda y:.020+.26*np.clip(y-.82,0,1),'chaqueta',.002);s.aro_('cuellop',bo,1.060,.036,.030,ondas=.10,h='body',tris=360,plano=1.1);s.aro_('bajo',bo,.665,.028,.036,ondas=.10,h='body',tris=340,plano=1.1)
    for q,k in(('L',1),('R',-1)):s.aro2_('bocam'+q,bo,es.P['fore_L']+(es.P['hand_L']-es.P['fore_L'])*.76,s.dm,.060,.021,'fore_'+q,k)
    s.calzon(TELA(s,'#3c5488','#2c406c'),.20,.70,.015,ar=.002,hol=.003);s.cinto_h(cu,or_,.690);s.botas(cu,T('cuero','#3c2414','#2c180c',rug=.7),.225,bo,1.08,1.04,.068);s.guante_(cu,1.82,dedos=True);ro=TELA(s,'#e83440','#c01c2c','#fdf4e0')
    s.aro_('bufanda',ro,1.110,.036,.020,ondas=.10,h='body',tris=420,inc=-.012);s.pieza('nudob',bola((.06,1.085,-.140),(.040,.036,.034),12,8),ro,s.rig('body'),90);i=s.N.index
    for n,P,w in(('bufa1',[(.06,1.05,-.16),(.10,.93,-.22),(.10,.74,-.27),(.13,.55,-.31)],[.032,.048,.054,.060]),('bufa2',[(.05,1.05,-.16),(.00,.95,-.22),(-.02,.80,-.26),(-.03,.66,-.28)],[.030,.044,.050,.054])):
        s.paño(n,ro,P,w,'body',tris=170,onda=.03);s.pr[-1]=(s.pr[-1][0],lambda X:(lambda t:np.stack([1-t if j==i('cape') else t if j==i('cape2') else 0*t for j in range(s.M)],1))(sua(X[:,1],.80,.58)),s.pr[-1][2])
    s.banda_('bandolera',cu,[(-.9,1.0),(-.45,.93),(0,.84),(.5,.76),(1.1,.70),(1.8,.69),(2.6,.76),(3.3,.87),(4.2,.96),(5.0,1.01)]);s.bolsa(cu,or_,1.35,.645,1.15);s.fin()
def f_miko():
    s=nuevo('miko','punos','#f4943c',cola=True,rubor='#fff2dc',osc='#a04c14');T=s.T;s.cuerpo_h(1.02,1.,1.04,1.04,1.,1.12);y=s.cy=1.425
    s.cb=1.06;L=s.craneo_((.312,.278,.285),1.43,mej=(.170,1.315,.060,.150,.120,.16),hoc=(1.290,.105,.070,.075,.225),cuello=.068);s.orejas('punta',((.190,1.60,-.02),(.285,1.86,-.05)),1.02);i=s.N.index
    Q,R=perfil([(0,.62,-.09),(0,.55,-.24),(.0,.50,-.36),(.0,.60,-.50),(.0,.78,-.54),(.0,.92,-.50)],[.036,.040,.042,.044,.046,.034],16)
    for j in range(15):s.mus('cape' if Q[j][2]>-.34 else 'cape2',C_(tuple(Q[j]),tuple(Q[j+1]),R[j],R[j+1],.01))
    s.boca('alegre',y=1.252,w=.080,h=.024);cl=s.claro_cara(1.45,1.5);ti=lambda V,N:np.maximum.reduce([sua(.016-np.abs(np.abs(V[:,0])-.0-a)-.12*np.clip(1.60-V[:,1],0,1),0,.006)*(V[:,1]>1.555)*(V[:,2]>-.1) for a in(0,.062)]+[sua(np.sin(V[:,1]*42+.5),.55,.75)*(np.abs(V[:,0])>.262)*(V[:,1]<1.44)*(V[:,1]>1.24)*(V[:,2]<.14)]+[sua(np.sin((V[:,1]-V[:,2]*.6)*34),.35,.6)*(V[:,2]<-.20)*(V[:,1]<1.0)]+[sua(np.sin(s.bra_(V)*9.),.5,.75)*(s.bra_(V)>1.)*(s.bra_(V)<1.9)]) if 1 else 0
    pal=lambda V,N:np.maximum(sua(s.bra_(V),2.12,2.2),0);s.cuerpo(s.pel,borde=suma(cl,s.oido(),pal,lambda V,N:sua(V[:,1],.80,.84)*(V[:,2]<-.42)),borde2=dentro(s.bo,.010),borde3=ti);s.lengua();s.colmillos([(.046,.024,.011)]);s.nariz('#e8586c',(.030,.021,.020),.62)
    s.gs='gato';s.mirada('gato','#34c878',s.pel,x=.128,y=1.425,r=.100,hunde=.86,claro='#d0ff7c',hue='v',ceja='#a04c14',grueso=.014);cr=T('pelaje','#fff2dc','#ecd8b8',rel=.5,rug=.85);L=[]
    for k in(1,-1):L+=[((k*.275,1.335-.045*j,.06-.02*j),(k,-.12-.3*j,-.1),.105,.036,.1) for j in range(3)]
    s.mechones('mejillas',L,cr,'head',tris=360);s.mechones('tupe',[((.0,1.70,.08),(.25,.8,.35),.13,.038,.2),((.05,1.70,.05),(.7,.7,.1),.12,.034,.2),((-.045,1.70,.05),(-.35,.9,.1),.12,.034,.2)],s.mch if hasattr(s,'mch') else s.pel,'head',tris=180)
    s.pieza('bigotes',une(*[tubo([(k*.095,1.290+dy,.262),(k*.20,1.300+dy*2.0,.245),(k*.31,1.290+dy*3.4,.17)],[.0045,.0035,.001],5,arr=(0,1,0)) for k in(1,-1) for dy in(.012,-.014)]),T('hueso','#ffffff','#f0f0f0'),s.rig('head'),110)
    te=TELA(s,'#14a89c','#0c847c');bl=TELA(s,'#fdf4e0','#e8dcc0');gr=TELA(s,'#3c4458','#2c3244','#14a89c');s.camisa(te,.605,1.095,1.78,.026,.014,2100,None,'sudadera',.002);s.aro_('bajos',te,.625,.026,.036,ondas=.05,h='body',tris=300,plano=1.2)
    for q,k in(('L',1),('R',-1)):s.aro2_('puñom'+q,bl,es.P['fore_L']+(es.P['hand_L']-es.P['fore_L'])*.78,s.dm,.058,.017,'fore_'+q,k)
    s.concha('bolsillo',bl,s.L_('body','hips'),lambda V:np.minimum(np.minimum(V[:,1]-.665,.790-V[:,1]),np.where(V[:,2]>0,.088-.35*np.clip(V[:,1]-.73,0,1)-np.abs(V[:,0]),-1)),.062,.008,300)
    # capucha caída, cordones
    s.aro_('capucha',te,1.080,.046,.030,ondas=.05,h='body',tris=420,inc=-.030,plano=.9);s.pieza('capu',bola((0,1.02,-.175),(.115,.085,.065),18,12),te,s.rig('body'),200);z=s.radio(1.0,0)+.060
    for k in(1,-1):s.pieza('cordon%d'%k,une(tubo([(k*.045,1.035,z),(k*.050,.985,z+.012),(k*.048,.925,z+.004)],[.0075]*3,6,arr=(1,0,0)),bola((k*.048,.918,z+.004),[.013]*3,8,6)),bl,s.rig('body'),70)
    s.calzon(gr,.36,.70,.014,ar=.002,hol=.004);ro=T('goma','#f4503c','#d43428','#ffffff',rug=.4);s.botas(ro,T('goma','#fdf8f0','#e0d8cc',rug=.5),.165,bl,1.22,1.12,.060,plat=.014)
    s.pieza('cordones',une(*[tubo([(k*(s.pie[0]-.036),.108-.014*j,.075+.028*j),(k*s.pie[0],.124-.014*j,.085+.028*j),(k*(s.pie[0]+.036),.108-.014*j,.075+.028*j)],[.007]*3,6,arr=(0,0,1)) for k in(1,-1) for j in range(3)]),bl,lambda X:np.where((X[:,0]>0)[:,None],s.rig('foot_L')(X),s.rig('foot_R')(X)),150)
    s.fin()
def f_zuri():
    s=nuevo('zuri','martillo','#9c6040',rubor='#d8644c',osc='#5c2c1c');T=s.T;s.cuerpo_h(1.04,1.06,1.12,1.04,1.02,1.12);s.cara_j('#c87818','#ffd058','#2c1814','guiño',ojo=(.046,.063),pestaña=1,cejas=(.0,.014,.004),linea='#241410')
    pe=T('pelaje','#3c2030','#28141f','#7c3c4c',rel=.6,rug=.6);s.casquete(pe,1.585,1.22,lado=1.44);L=[]
    for az,x,l in zip(np.linspace(-.85,.85,7),(-.5,-.3,-.1,.3,.6,.8,.95),(.16,.13,.12,.14,.17,.19,.19)):L.append((az,.86,(x,-.6,.6),l,.056,.12))
    s.peina('flequillo',pe,L);G=[]
    for k in(1,-1):
        c=A_([k*.255,1.60,-.070]);G+=[bola(c+A_([.052*np.sin(a)*np.cos(e),.052*np.sin(e),.052*np.cos(a)*np.cos(e)]),[.062]*3,12,8) for a,e in((0,0),(1.3,.3),(2.6,-.3),(3.9,.4),(5.2,-.2),(0,1.3),(0,-1.2))];s.aro2_('goma%d'%k,T('goma','#ffb02c',rug=.4),(.205,1.560,-.058),(.8,.6,-.2),.040,.016,'head',k)
    s.pieza('moños',une(*G),pe,s.rig('head'),1100);or_=DOR(s);cu=CUERO(s,'#8c5028','#643818');ro=TELA(s,'#d8483c','#b03028','#ffd05c');bl=TELA(s,'#fbf0d8','#e0d0b0');na=TELA(s,'#4c5470','#383e58')
    # pañuelo, camisa, delantal de cuero y guantes de forja
    s.camisa(bl,.70,1.085,.95,.013);s.calzon(na,.16,.69,.015,ar=.003);s.concha('delantal',cu,s.L_('body','hips'),lambda V:np.where(V[:,2]>-.02,np.minimum(np.minimum(V[:,1]-.60,1.000-V[:,1]),.128+.25*np.clip(.86-V[:,1],0,.12)-np.abs(V[:,0])),-1),.032,.012,520,vivo='#e0a860');s.faldon('vuelod',cu,.66,.40,.075,4,.006,.030,420,a0=-1.05,a1=1.05)
    s.banda_('tirante1',cu,[(-.42,.99),(-.75,1.05),(-1.4,1.075),(-2.2,1.04),(-2.9,.95),(-3.5,.84),(-4.1,.74)],.018,alza=.040);s.banda_('tirante2',cu,[(.42,.99),(.75,1.05),(1.4,1.075),(2.2,1.04),(2.9,.95),(3.5,.84),(4.1,.74)],.018,alza=.040)
    s.cinto_h(cu,or_,r=.026);s.bolsa(cu,or_,1.35);s.aro_('panuelo',ro,1.085,.030,.030,ondas=.10,h='body',tris=340,plano=1.1);z=s.radio(1.0,0)+.052;s.pieza('pico',tubo([(0,1.075,z-.02),(0,1.020,z),(0,.955,z+.004)],[.066,.044,.003],8,arr=(0,0,1),plano=.2),ro,s.rig('body'),90)
    s.guante_(cu,1.25,.010,puño=T('cuero','#e0a860','#b07c3c',rug=.5));s.botas(cu,T('cuero','#3c2414','#2c180c',rug=.7),.26,T('cuero','#e0a860','#b07c3c',rug=.5),1.06,1.05)
    ac=ACERO(s);p,d=s.palo('R',T('cuero','#6c4424','#4c2c14',rug=.6),(.16,.40),.021,(.10,.55,.75));x=np.cross(d,[0,1.,0]);x/=np.linalg.norm(x);c=p-d*.010;s.pieza('cabezam',pon(caja_((0,0,0),.074,.074,.135,.34),c,tuple(x),tuple(d)),ac,s.rig('arm_R'),320);s.pieza('zunchos',une(*[pon(caja_((0,0,0),.082,.082,.018,.34),c+x*e,tuple(x),tuple(d)) for e in(.092,-.092)]),or_,s.rig('arm_R'),260);s.luz(pon(torneado([(.034,-.004),(.034,.004),(.001,.012)],6),c+d*.077,tuple(d)),'hand_R','#ff8c1c',.9);s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
