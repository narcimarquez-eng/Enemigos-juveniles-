# Juveniles rehechos en Blender, una función por personaje.
from juvenil import *
from sastre import tubo as _tubo
from juvenil import _malla,_caja,_dk,_iris,_hex
sua=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
def dentro(L,m=.008):
    """1 dentro (o casi) de los volúmenes L: pinta el interior de la boca."""
    return lambda V,N:sua(-np.min([np.minimum(_dk(p,V),_dk(p,V*[-1,1,1])) for p in L],0),-m,-m+.006)
def suma(*F):return lambda V,N:np.clip(sum(f(V,N) for f in F),0,1)
# ------------------------------------------------------------------ dragón de brasa
def f_brasko():
    s=Juve('brasko');s.kab=1.1;T=s.T;s.infante(panza=(.235,.24,.215),dedos=3)
    boca=[C_((0,1.258,.50),(.165,1.290,.40),.046,.034,.02,(1,1,1.7),1,1)]
    s.mus('head',C_((0,1.02,0),(0,1.2,0),.12,.12,.06),E_((0,1.50,-.01),(.385,.325,.335),.10),E_((.21,1.33,.10),(.20,.17,.20),.10,1),E_((0,1.35,.33),(.255,.135,.20),.09),E_((0,1.185,.285),(.220,.100,.225),.05),E_((.085,1.455,.46),(.060,.050,.055),.05,1),C_((.12,1.66,.27),(.27,1.71,.17),.045,.035,.06,(1,1,1),1),*boca,E_((.095,1.468,.515),(.020,.015,.03),.012,1,1))
    # cola que sube, con placa de llamas
    Q,R=perfil([(0,.50,-.12),(0,.34,-.34),(0,.24,-.58),(0,.30,-.80),(0,.46,-.92)],[.150,.125,.090,.060,.035],14);[s.mus('tail',C_(tuple(Q[i]),tuple(Q[i+1]),R[i],R[i+1],.02)) for i in range(13)]
    cr=lambda V,N:sua(1-np.hypot(V[:,0]/.165,(V[:,1]-.60)/.235),0,.10)*sua(N[:,2],.05,.25)*(V[:,2]>0)
    hoc=lambda V,N:sua(1.32-.10*np.abs(V[:,0])-V[:,1],0,.02)*sua(V[:,2],.10,.20)*(V[:,1]>1.05)*(np.abs(V[:,0])<.30)
    bajo_cola=lambda V,N:sua(-N[:,1],.45,.65)*(V[:,2]<-.30)*(V[:,1]<.6)
    rayas=lambda V,N:sua(np.sin(V[:,1]*30+np.abs(V[:,0])*9),.55,.75)*sua(-N[:,2],.35,.6)*(np.abs(V[:,0])<.20-.05*np.cos(V[:,1]*9))
    punta=lambda V,N:.75*np.maximum(sua(V[:,1],.62,.30)*(np.abs(V[:,0])>.33),sua(V[:,1],.26,.04)*(V[:,2]>-.2))
    piel=T('cuero','#e8481c','#d83c18','#f6dfae',borde2='#5c0f14',borde3='#a81f14',rug=.42,rel=.30,esc=.07,hueco=.16);ps=lambda P:-.0045*sua(np.sin(P[...,0]*75)*np.sin(P[...,1]*75)*np.sin(P[...,2]*75),.18,.5)*(P[...,2]<.12)
    s.cuerpo(piel,rel=ps,relc=ps,borde=suma(cr,hoc,bajo_cola),borde2=dentro(boca),borde3=suma(rayas,punta))
    cre=T('cuero','#f8e4b8','#eccd90',rug=.45)
    # placas de la barriga
    for i,y in enumerate(np.linspace(.42,.76,5)):
        w=.150*np.sqrt(max(.05,1-((y-.58)/.25)**2));h=np.linspace(-w,w,17);L=[]
        for t in np.linspace(-1,1,7):
            r=[]
            for x in h:
                yy=y+t*.036-.016*(1-(x/w)**2);p=s.bt.ray_cast(Vector((x,yy,2)),Vector((0,0,-1)))[0];r.append(A_(p)+[0,0,.004+.013*np.sqrt(max(0,1-abs(t)**3))*np.sqrt(max(0,1-(x/w)**6))])
            L.append(r)
        g=anillos(L,False);s.pieza('placa%d'%i,g if np.cross(g[0][17]-g[0][0],g[0][1]-g[0][0])[2]>0 else gira(g),cre,s.rig('body'),90)
    ma=T('hueso','#fff6e0','#ecd8b0',rug=.25);s.uñas(ma,.024,.05)
    for q,k in(('L',1),('R',-1)):
        x=A_([.35,0,1.])/1.06;G=[]
        for j in(-1,0,1):p=s.m+s.dm*.075*2.05+x*j*.055+A_([-.018,0,.007]);G.append(tubo([p*[k,1,1],(p+s.dm*.03)*[k,1,1],(p+s.dm*.055+[-.015,0,0])*[k,1,1]],[.018,.014,.001],7,arr=(0,0,1)))
        s.pieza('garra'+q,une(*G),ma,s.rig('arm_'+q),110)
    d=T('hueso','#fffaf0','#f0e4cc',rug=.15);s.dientes(d,[((k*x,1.318+.012*abs(x)/.1,z-.006),(k*x*1.02,1.297-l,z+.012),r) for k in(1,-1) for x,z,l,r in((.040,.520,.034,.018),(.092,.500,.068,.024),(.140,.455,.036,.017))])
    s.dientes(d,[((k*.115,1.215,.452),(k*.12,1.262,.468),.015) for k in(1,-1)])
    s.pieza('lengua',tubo([(0,1.215,.30),(0,1.232,.40),(0,1.228,.475),(.0,1.215,.52)],[.055,.075,.068,.035],12,plano=.35,arr=(0,1,0)),T('goma','#f0607c','#c83c5c',rug=.18),s.rig('head'),110)
    s.ojo_((.165,1.525,.262),.112,(.16,.02,1),'#14b8a4',piel,ab=.44,ira=.55,claro='#7cf0d8',abajo=.80)
    s.ceja(T('cuero','#7c1812','#5c100c',rug=.4),[(.060,1.605,.385),(.15,1.665,.375),(.27,1.735,.285)],.034)
    # cuernos y aletas de las orejas
    cu=T('hueso','#f8d878','#e8a840','#fff4cc',rug=.35);[s.pieza('cuerno%d'%k,tubo(*(lambda Q,R:(Q,R*(1+.10*(np.arange(18)%3==0))))(*perfil([(k*.19,1.74,-.04),(k*.27,1.88,-.08),(k*.29,2.0,-.20),(k*.25,2.10,-.28)],[.062,.052,.034,.003],18)),12,arr=(0,0,1)),cu,s.rig('head'),170) for k in(1,-1)]
    me=T('goma','#ffb030','#f08020','#fff0a0',rug=.35);sp=T('cuero','#e8481c','#c83414',rug=.4)
    for k in(1,-1):
        O=A_([k*.35,1.50,-.02]);T_=[(k*.68,1.80,-.16),(k*.74,1.60,-.18),(k*.66,1.42,-.14)];G=[tubo([O,(O+A_(t))/2+[0,.015,.02],t],[.036,.022,.004],8,arr=(0,0,1)) for t in T_];s.pieza('var%d'%k,une(*G),sp,s.rig('head'),150);L=[]
        for a,b in zip(T_,T_[1:]):
            for v in np.linspace(0,1,7):L.append([O+(A_(a)*(1-v)+A_(b)*v-O)*u*(1-.24*np.sin(pi*v)*u) for u in np.linspace(.12,.97,8)])
        o=s.pieza('aleta%d'%k,anillos(L,False),me,s.rig('head'),170);bordea(o,np.tile(np.linspace(0,1,8)**3,14));modif(o,'SOLIDIFY',thickness=.010,offset=0);aplica(o)
    # cresta y punta de cola de fuego, en tres capas
    def fuego(h,L):
        for p,d,l,w,c in L:
            Q,R=perfil([p,A_(p)+A_(d)*l*.5+[0,0,.02],A_(p)+A_(d)*l+A_(c)*l],[w,w*1.25,w*.7,.002],13)
            for a,b,co in((0,4,'#ffd23c'),(3,8,'#ff8a14'),(7,13,'#f0420e')):s.luz(_tubo(Q[a:b],R[a:b],8,arr=(1,0,0)),h,co,1.)
    fuego('head',[((0,1.78,.10),(0,.95,.05),.30,.060,(0,0,-.35)),((0,1.80,-.02),(0,1,-.10),.42,.080,(0,.0,-.40)),((0,1.76,-.16),(0,.9,-.4),.34,.070,(0,.1,-.40)),((.07,1.78,.02),(.35,.9,-.05),.24,.045,(.1,0,-.3)),((-.07,1.78,.02),(-.35,.9,-.05),.24,.045,(-.1,0,-.3))])
    fuego('tail',[((0,.44,-.91),(0,1,-.10),.36,.075,(0,0,.18)),((.03,.44,-.91),(.45,.85,-.1),.22,.045,(.1,.1,.1)),((-.03,.44,-.91),(-.45,.85,-.1),.22,.045,(-.1,.1,.1)),((0,.42,-.94),(0,.6,-.8),.22,.05,(0,.3,0))])
    s.pieza('espinas',une(*[tubo([(0,y,z+.03),(0,y+.045,z-.05),(0,y+.075,z-.13)],[.045,.034,.002],8,arr=(1,0,0)) for y,z in((.98,-.13),(.84,-.17),(.69,-.19))]),cu,s.rig('body'),130)
    # bufanda y muñequeras
    bu=T('lana','#14a08c','#0c7c70','#f8d048',rel=.5,esc=.05,rug=.9);s.aro_('bufanda1',bu,1.080,.070,.005,ondas=.10,h='body',tris=560,inc=-.02);s.aro_('bufanda2',bu,.965,.056,.020,ondas=.12,h='body',tris=520,inc=.015,m=2)
    s.pieza('nudo',bola((.17,.965,.150),(.062,.056,.05),14,10),bu,s.rig('body'),130);s.paño('punta1',bu,[(.17,.95,.17),(.215,.84,.215),(.21,.70,.225)],[.040,.062,.070],'body');s.paño('punta2',bu,[(.19,.96,.15),(.30,.90,.15),(.37,.80,.13)],[.036,.056,.060],'body',arr=(0,1,.3))
    cu2=T('cuero','#5c3018','#40200f','#f0c040',rug=.5)
    for q,k in(('L',1),('R',-1)):
        c=s.m-s.dm*.035;u=np.cross(s.dm,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(s.dm,u);an=lambda r,t:[(c+s.dm*t+(u*np.cos(a)+v*np.sin(a))*r)*[k,1,1] for a in np.linspace(0,2*pi,26,endpoint=False)];g=anillos([an(.070,-.045),an(.090,-.045),an(.093,0),an(.090,.045),an(.070,.045)]);n=np.cross(g[0][26*2]-g[0][26],g[0][27]-g[0][26]);g=g if n@(g[0][26]-(c-s.dm*.045)*[k,1,1])>0 else gira(g);o=s.pieza('muñ'+q,g,cu2,s.rig('arm_'+q),150)
        s.pieza('pinchos'+q,une(*[tubo([(c+(u*np.cos(a)+v*np.sin(a))*.088)*[k,1,1],(c+(u*np.cos(a)+v*np.sin(a))*.135)*[k,1,1]],[.018,.001],7,arr=(.2,1,.1)) for a in np.linspace(0,2*pi,7,endpoint=False)]),T('hierro','#e8e8f0','#b0b4c4',rug=.25),s.rig('arm_'+q),100)
    s.fin()
# ------------------------------------------------------------------ zorro ninja
def f_zorrin():
    s=Juve('zorrin');s.kab=1.14;T=s.T;s.infante(panza=(.195,.22,.175),pecho=(.155,.135),brazo=(.072,.062),mano=.070,pierna=(.105,.085),pie=(.092,.070,.145),muñeca=(.42,.46,.09))
    boca=[C_((0,1.255,.50),(.125,1.278,.38),.032,.020,.010,(1,1,1.7),1,1)]
    s.mus('head',C_((0,1.02,0),(0,1.2,0),.105,.11,.05),E_((0,1.46,-.01),(.335,.285,.30),.09),E_((.215,1.33,.05),(.155,.135,.165),.09,1),C_((0,1.36,.20),(0,1.315,.42),.150,.070,.08,(1.12,.85,1)),C_((0,1.18,.18),(0,1.165,.385),.115,.092,.05,(1.2,.85,1)),C_((.215,1.62,-.03),(.285,1.86,-.05),.115,.030,.05,(1,1,.55),1),C_((.215,1.64,.035),(.275,1.81,.012),.070,.012,.02,(1,1,.55),1,1),C_((.10,1.60,.24),(.23,1.63,.17),.035,.030,.06,(1,1,1),1),*boca)
    Q,R=perfil([(0,.50,-.13),(.05,.46,-.36),(.16,.56,-.60),(.28,.84,-.70),(.30,1.12,-.62),(.24,1.36,-.52)],[.060,.105,.165,.195,.150,.030],16);[s.mus('tail',C_(tuple(Q[i]),tuple(Q[i+1]),R[i],R[i+1],.03)) for i in range(15)]
    cara=lambda V,N:sua(1.375-.35*np.clip(.20-np.abs(V[:,0]),0,.2)+.20*np.clip(np.abs(V[:,0])-.2,0,.2)+.012*np.sin(V[:,0]*70)-V[:,1],0,.012)*sua(V[:,2],-.10+.02*np.cos(1),.0)*(V[:,1]>1.05)
    oreja=lambda V,N:sua(.105-np.hypot((np.abs(V[:,0])-.245)*1.35,(V[:,1]-1.70)*.62),0,.02)*sua(N[:,2],.1,.3)*(V[:,1]>1.60)
    cola=lambda V,N:sua(V[:,1]+.03*np.sin(np.arctan2(V[:,0]-.28,V[:,2]+.6)*7),1.10,1.13)*(V[:,2]<-.36)
    pecho=lambda V,N:sua(1-np.hypot(V[:,0]/.13,(V[:,1]-.72)/.32),0,.1)*sua(N[:,2],.1,.3)*(V[:,1]<1.05)*(V[:,2]>0)
    negro=lambda V,N:np.maximum(sua(V[:,1]+.012*np.sin(V[:,0]*90),.30,.24)*(V[:,2]>-.22),np.maximum(sua(V[:,1],.60,.52)*(np.abs(V[:,0])>.27)*(V[:,2]>-.2),sua(V[:,1],1.74,1.82)*(np.abs(V[:,0])>.17)*(V[:,2]>-.3)))
    pe=T('pelaje','#f07818','#e06410','#fdf4e4',borde2='#481018',borde3='#2c1c20',rel=.55,esc=.10,rug=.85);bu=lambda P:-.0035*np.sin(P[...,1]*60+4*np.sin(P[...,0]*11)+3*np.sin(P[...,2]*13))
    s.cuerpo(pe,rel=bu,borde=suma(cara,oreja,cola,pecho),borde2=dentro(boca,.012),borde3=negro)
    cr=T('pelaje','#fdf4e4','#eeddc4',rel=.5,rug=.85);na=T('pelaje','#f07818','#d85c0c','#fdf4e4',rel=.5,rug=.85);L=[]
    for k in(1,-1):
        L+=[((k*.33,1.36-.055*i,.05-.02*i),(k*1,-.10-.28*i,-.15),.13-.012*i,.045,.15) for i in range(3)]
        s.mechones('oreja%d'%k,[((k*.225,1.63,.045),(k*(-.35+.35*i),1,.35),.13,.026,0) for i in range(3)],cr,'head')
    s.mechones('mejillas',L,cr,'head');s.mechones('flequillo',[((.0,1.735,.10),(.12,.75,.45),.15,.045,.25),((.055,1.735,.08),(.6,.7,.25),.13,.04,.25),((-.05,1.735,.08),(-.5,.8,.3),.14,.04,.25)],na,'head')
    G=[]
    for i in range(4,15,2):
        for a in np.linspace(0,2*pi,6,endpoint=False)+i*.5:
            t=Q[min(i+1,15)]-Q[i];t/=np.linalg.norm(t);u=np.cross(t,[1,.2,0]);u/=np.linalg.norm(u);v=np.cross(t,u);e=u*np.cos(a)+v*np.sin(a);G.append((Q[i]+e*R[i]*.80,t*1.+e*.55,.17,.055,0,i))
    s.mechones('colaA',[g[:5] for g in G if g[0][1]+g[1][1]*.05<1.06],T('pelaje','#f07818','#e06410',rel=.5,rug=.85),'tail',tris=1100);s.mechones('colaB',[g[:5] for g in G if g[0][1]+g[1][1]*.05>=1.06]+[((.25,1.32,-.53),(-.2,1,.25),.20,.06,0)],cr,'tail')
    s.ojo_((.142,1.468,.222),.092,(.20,.0,1),'#2cc46c',T('lino','#2a2838','#1c1a28'),hue='v',ab=.40,ira=.55,claro='#b4f47c',abajo=.86)
    # antifaz de tela con los ojos recortados y su nudo
    te=T('lino','#2a2838','#1c1a28',rel=.45,esc=.045);Lm=[p for p in s.Lh if not p[5]]
    s.concha('antifaz',te,Lm,lambda V:np.minimum(np.minimum(.078-np.abs(V[:,1]-1.475+.10*np.clip(-V[:,2],0,1)*.2),1.60-V[:,1]),np.where(V[:,2]>0,np.hypot(np.abs(V[:,0])-.158,(V[:,1]-1.468)*1.12)-.082,1)),.012,.010,900,'head',.0085,1.2)
    s.paño('cinta1',te,[(.03,1.47,-.32),(.12,1.42,-.43),(.16,1.28,-.50)],[.03,.042,.046],'head');s.paño('cinta2',te,[(-.03,1.47,-.32),(-.08,1.40,-.42),(-.07,1.24,-.48)],[.03,.042,.046],'head');s.pieza('nudoc',bola((0,1.475,-.325),(.05,.036,.03),12,8),te,s.rig('head'),80)
    ne=T('laca','#1c1418',rug=.10);s.pieza('nariz',bola((0,1.368,.494),(.048,.036,.034),14,10),ne,s.rig('head'),120);d=T('hueso','#fffaf0','#f0e4cc',rug=.15);s.dientes(d,[((k*.066,1.285,.432),(k*.068,1.225,.438),.018) for k in(1,-1)]);s.pieza('lengua',tubo([(0,1.215,.30),(0,1.226,.39),(0,1.220,.435)],[.05,.056,.03],10,plano=.35),T('goma','#f0708c','#c84868',rug=.18),s.rig('head'),70)
    # chaqueta ninja cruzada, faja y pantalón corto
    gi=T('lino','#34386c','#282c58','#f0b030',rel=.5,esc=.05);Lb=[p for h,p in s.q if h=='body'];Lc=Lb+[p for h,p in s.q if h=='arm_'];cu=lambda V:np.where(V[:,2]>0,np.abs(V[:,0])-.40*(V[:,1]-.76),1)
    s.concha('chaqueta',gi,Lc,lambda V:np.minimum(np.minimum(np.minimum(V[:,1]-.50,1.03-V[:,1]),cu(V)),.265-np.abs(V[:,0])),.016,.013,1500)
    pan=T('lino','#2a2c54','#20224a','#f0b030',rel=.5,esc=.05);s.concha('pantalon',pan,[p for h,p in s.q if h in('body','leg_')],lambda V:np.minimum(.56-V[:,1],V[:,1]-.235-.0*V[:,0]),.018,.012,900,rel=lambda P:.006*np.sin(P[...,1]*55+np.sin(P[...,0]*20)*2))
    fa=T('lino','#e83c2c','#c42c20','#f8c040',rel=.45,esc=.045);s.aro_('faja',fa,.565,.048,.012,h='body',tris=420,plano=1.05,ondas=.07);s.paño('fajap1',fa,[(-.10,.55,.205),(-.15,.42,.27),(-.15,.29,.28)],[.03,.05,.055],'body');s.paño('fajap2',fa,[(-.07,.55,.205),(-.05,.44,.27),(-.02,.34,.28)],[.03,.045,.05],'body');s.pieza('fajan',bola((-.085,.565,.215),(.050,.045,.036),12,8),fa,s.rig('body'),90)
    bf=T('lana','#e83c2c','#c42c20','#f8c040',rel=.5,esc=.05,rug=.9);s.aro_('bufanda1',bf,1.092,.064,.004,ondas=.10,h='body',tris=520,inc=-.02);s.aro_('bufanda2',bf,1.0,.048,.014,ondas=.12,h='body',tris=460,inc=.015,m=2);s.paño('bp1',bf,[(-.08,1.02,-.17),(-.20,.96,-.32),(-.38,.99,-.44),(-.52,.92,-.52)],[.04,.06,.07,.075],'body',arr=(0,1,.2),onda=.035);s.paño('bp2',bf,[(-.04,1.0,-.17),(-.12,.88,-.30),(-.28,.82,-.40),(-.40,.72,-.44)],[.04,.055,.062,.068],'body',arr=(0,1,.2),onda=.035)
    # vendas, botín y daga
    ve=T('lino','#f0e8d8','#d8ccb4',rel=.45,esc=.045)
    for q,k in(('L',1),('R',-1)):
        a=A_([.36,.63,-.01]);u=np.cross(s.dm,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(s.dm,u);P=[(a+s.dm*(.01+.13*t)+(u*np.cos(t*2*pi*4)+v*np.sin(t*2*pi*4))*.066)*[k,1,1] for t in np.linspace(0,1,60)];s.pieza('venda'+q,tubo(P,.021,7,arr=tuple(s.dm*[k,1,1]),plano=.7),ve,s.rig('arm_'+q),420)
    sa=T('burda','#b8884c','#94683a','#6c4420',rel=.6,esc=.09);s.pieza('saco',tubo([(-.17,.36,-.25),(-.17,.42,-.26),(-.17,.52,-.27),(-.17,.60,-.26),(-.17,.635,-.25),(-.17,.68,-.25)],[.07,.115,.115,.065,.035,.065],16,arr=(0,0,1)),sa,s.rig('body'),260);s.pieza('cuerda',tubo([(-.17+.042*np.sin(a),.637,-.25+.042*np.cos(a)) for a in np.linspace(0,2*pi,16,endpoint=False)],.012,6,True),T('lana','#6c4420'),s.rig('body'),90)
    or_=T('hierro','#f8c840','#d89820',rug=.25);s.pieza('monedas',une(*[tubo([p,A_(p)+A_(d)*.012],[.036,.036],14,arr=(0,0,1)) for p,d in(((-.15,.69,-.24),(.3,1,.3)),((-.19,.70,-.26),(-.4,1,0)),((-.17,.715,-.23),(0,.7,.7)))]),or_,s.rig('body'),150)
    ac=T('hierro','#dfe6f2','#a8b4c8',rug=.22)
    for q,k in(('R',-1),('L',1)):
        c=(s.m+s.dm*.085+A_([-.005,0,.01]))*[k,1,1];d_=A_([k*.10,.10,1.]);d_/=np.linalg.norm(d_);W=s.rig('arm_'+q);s.pieza('puño'+q,tubo([c-d_*.10,c+d_*.10],[.024,.024],9,arr=(0,1,0)),T('cuero','#3c2430','#281820'),W,60);s.pieza('pomo'+q,une(bola(c-d_*.115,[.034]*3,10,7),tubo([c+d_*.10+[k*-.07,0,0],c+d_*.105,c+d_*.10+[k*.07,0,0]],[.018,.024,.018],8,arr=(0,1,0))),or_,W,120)
        x=np.cross([0,1.,0],d_);x/=np.linalg.norm(x);y=np.cross(d_,x);L=[]
        for t,w,g in((0,.045,.013),(.10,.052,.014),(.24,.056,.013),(.32,.040,.010),(.385,.002,.002)):L.append([c+d_*(.115+t)+y*w*np.sin(a)+x*g*np.cos(a)*(1+.4*(abs(np.cos(a))>.9)) for a in np.linspace(0,2*pi,12,endpoint=False)])
        g=anillos(L);n=np.cross(g[0][12]-g[0][0],g[0][1]-g[0][0]);s.pieza('hoja'+q,g if n@x>0 else gira(g),ac,W,120)
    s.ceja(T('pelaje','#5c2408','#401804',rel=.4),[(.070,1.565,.292),(.15,1.625,.285),(.245,1.675,.205)],.026)
    s.fin()
# ------------------------------------------------------------------ cerdo vikingo
def f_tocino():
    s=Juve('tocino');s.kab=1.08;T=s.T;s.infante(panza=(.300,.275,.265),pecho=(.215,.15),brazo=(.095,.080),mano=.080,pierna=(.125,.105),pie=(.108,.080,.145),muñeca=(.47,.47,.10),codo=(.42,.66,.0),cuello=.14,dp=2)
    boca=[C_((0,1.175,.42),(.150,1.215,.33),.040,.028,.015,(1,1,1.7),1,1)]
    s.mus('head',C_((0,1.02,0),(0,1.2,0),.145,.14,.06),E_((0,1.45,-.01),(.375,.325,.33),.10),E_((.225,1.28,.08),(.185,.155,.19),.10,1),E_((0,1.135,.20),(.20,.085,.17),.06),C_((0,1.36,.26),(0,1.35,.44),.150,.128,.04,(1.12,.86,1)),E_((.055,1.355,.485+.075),(.026,.040,.05),.010,1,1),C_((.10,1.60,.27),(.25,1.63,.19),.045,.038,.06,(1,1,1),1),C_((.30,1.58,-.02),(.44,1.66,.05),.075,.035,.04,(1,1,.5),1),*boca)
    rub=lambda V,N:.85*sua(1-np.hypot((np.abs(V[:,0])-.27)/.10,(V[:,1]-1.295)/.075),0,.7)*(V[:,2]>.10)
    hoc=lambda V,N:.9*sua(V[:,2],.44,.55)*(V[:,1]>1.23)*(V[:,1]<1.5)
    piel=T('cuero','#f6a4a8','#ee9098','#e86478',borde2='#641828',borde3='#7c4438',rug=.45,rel=.22,esc=.08);pez=lambda V,N:sua(V[:,1],.105,.085)*(np.abs(V[:,0])<.4)
    s.cuerpo(piel,borde=suma(rub,hoc),borde2=dentro(boca,.012),borde3=pez)
    d=T('hueso','#fff6e0','#ecd8b0',rug=.2);s.dientes(d,[((k*.125,1.175,.375),(k*.158,1.285,.415),.026) for k in(1,-1)],tris=60);s.dientes(d,[((k*x,1.207,.448),(k*x,1.172,.452),.017) for k in(1,-1) for x in(.020,.062)],tris=30)
    s.pieza('lengua',tubo([(0,1.145,.30),(0,1.155,.40),(0,1.145,.445)],[.05,.062,.03],10,plano=.35),T('goma','#e85070','#b83050',rug=.18),s.rig('head'),70)
    s.ojo_((.158,1.485,.255),.100,(.16,.02,1),'#4c9c28',piel,ab=.44,ira=.50,claro='#c4ec5c',abajo=.78)
    s.ceja(T('pelaje','#d88428','#b8681c',rel=.5),[(.055,1.560,.362),(.145,1.605,.360),(.255,1.655,.275)],.036)
    # barba trenzada y bigote rubios
    ba=T('pelaje','#f0a838','#d88420','#ffd070',rel=.7,esc=.09,rug=.8);L=[]
    for k in(1,-1):L+=[((k*.055,1.235,.455),(k*1,-.10,.10),.22,.056,.25),((k*.06,1.225,.440),(k*.8,-.55,.05),.16,.040,.1)]
    s.mechones('bigote',L,ba,'head');L=[((.23*np.sin(a),1.115,.12+.20*np.cos(a)),(.35*np.sin(a),-1,.30*np.cos(a)+.10),.17+.05*np.cos(a),.060,0) for a in np.linspace(-1.25,1.25,9)];s.mechones('barba',L,ba,'head')
    for k in(1,-1):
        c=[(k*.075,1.07-.052*i,.345+.010*i) for i in range(5)];s.pieza('trenza%d'%k,une(*[bola(A_(p)+[k*.012*(-1)**i,0,0],(.044-.003*i,.036,.038-.003*i),12,8) for i,p in enumerate(c)]),ba,s.rig('head'),260);s.pieza('anilla%d'%k,tubo([A_(c[-1])+[0,-.03,0],A_(c[-1])+[0,-.065,0]],[.034,.034],12,arr=(0,0,1)),T('hierro','#f8c840','#d89820',rug=.25),s.rig('head'),60);s.mechones('fleco%d'%k,[(A_(c[-1])+[0,-.06,0],(.0,-1,.1),.075,.032,0)],ba,'head')
    # casco: cúpula, aro remachado, nervios, protector y cuernos
    ac=T('hierro','#b8c4d8','#8c9ab4','#f0b838',rug=.32,rel=.25);or_=T('hierro','#f8c030','#d08c18',rug=.28);Lm=[p for p in s.Lh if not p[5]][:3];H=s.rig('head')
    s.concha('casco',ac,Lm,lambda V:V[:,1]-1.625+.10*np.clip(-V[:,2],0,.35),.030,.014,700,'head',.011)
    hs=np.linspace(0,2*pi,48,endpoint=False);bh=s.bh
    def cas(a,y):
        d=Vector((math.sin(a),0,math.cos(a)));v,q=0,0;r=caja.ray_cast(Vector((0,y,0))+d*2,-d);return 2-r[3] if r[0] is not None else .05
    v,q=_malla(Lm,.018);caja=BVHTree.FromPolygons([Vector(x) for x in v],q.tolist());yb=lambda a:1.632-.10*np.clip(-.33*np.cos(a),0,.35);P=[((cas(a,yb(a))+.045)*np.sin(a),yb(a),(cas(a,yb(a))+.045)*np.cos(a)) for a in hs];s.pieza('aro',tubo(P,.030,8,True,plano=.62,arr=(0,1,0)) if 0 else tubo(P,.028,8,True,arr=(0,1,0)),or_,H,360)
    s.pieza('remaches',une(*[bola(A_(P[i])*[1.075,1,1.075],[.015]*3,8,6) for i in range(0,48,4)]),ac,H,300)
    def nervio(ax):
        o=[]
        for a in np.linspace(-1.42,1.42,26):d=Vector((math.sin(a)*ax[0],math.cos(a),math.sin(a)*ax[1]));r=caja.ray_cast(Vector((0,1.48,0))+d*2,-d);p=A_(Vector((0,1.48,0))+d*(2-r[3]+.050));o.append(p)
        return [p for p in o if p[1]>1.63]
    s.pieza('nervio1',tubo(nervio((0,1)),.026,8,arr=(1,0,0),plano=.7),or_,H,200);s.pieza('nervio2',tubo(nervio((1,0)),.022,8,arr=(0,0,1),plano=.7),or_,H,180);s.pieza('pico',tubo([(0,1.82,0),(0,1.86,0),(0,1.92,0)],[.05,.035,.003],10,arr=(0,0,1)),or_,H,70)
    ho=T('hueso','#fdf0d4','#dcc094','#5c4430',rug=.35);HU=H
    for k in(1,-1):
        Q,R=perfil([(k*.30,1.70,-.02),(k*.46,1.72,-.02),(k*.56,1.83,.0),(k*.56,2.00,.04)],[.080,.070,.046,.003],20);o=s.pieza('cuerno%d'%k,tubo(Q,R*(1+.05*(np.arange(20)%4==0)),14,arr=(0,0,1)),ho,H,260);n=len(o.data.vertices)//14;bordea(o,np.repeat(sua(np.linspace(0,1,n),.72,.95),14)[:len(o.data.vertices)]);s.pieza('base%d'%k,tubo([(k*.30,1.70,-.02),(k*.345,1.705,-.02)],[.100,.092],14,arr=(0,0,1)),or_,H,90)
    # capa corta de pelo, cinturón, faldón y botas
    pi_=T('pelaje','#8c6440','#6c4828','#c89c68',rel=.7,esc=.09,rug=.9);L=[]
    for j,(y,l,n) in enumerate(((1.02,.19,17),(.95,.20,19))):
        for i,a in enumerate(np.linspace(0,2*pi,n,endpoint=False)+j*.17):r=s.radio(y,a)-.01;L.append((((r+.015-.01*j)*np.sin(a),y+.035,(r+.015-.01*j)*np.cos(a)),(np.sin(a)*.75,-.85,np.cos(a)*.75),l*s.rg.uniform(.9,1.1),.062,.12))
    s.mechones('pieles',L,pi_,'body',tris=1350);cu=T('cuero','#5c3418','#44240f','#e8b040',rug=.5,rel=.35);s.falda_('faldon',T('cuero','#9c5c30','#7c4420','#5c3014',rug=.6,rel=.4),.50,.265,.055,.022,9,.014,.014,560);s.aro_('cinto',cu,.525,.046,.016,h='body',tris=360,plano=1.15);r=s.radio(.525,0)
    s.pieza('hebilla',tubo([(.078*np.sign(np.cos(a))*abs(np.cos(a))**.35,.525+.066*np.sign(np.sin(a))*abs(np.sin(a))**.35,r+.062) for a in np.linspace(0,2*pi,28,endpoint=False)],.016,8,True,arr=(0,0,1)),or_,s.rig('body'),200);s.craneo([0,.525,r+.066],.042,ho,s.rig('body'),fr=(0,0,1),tris=200)
    s.concha('botas',T('cuero','#6c4426','#50301a','#d8b888',rug=.6,rel=.4),[p for h,p in s.q if h=='leg_'],lambda V:np.minimum(V[:,1]-.125,.27-V[:,1]),.014,.012,420);[s.pieza('piel'+q,une(*[bola((k*.165+.118*np.sin(a),.27,-.01+.118*np.cos(a)),(.036,.034,.036),8,6) for a in np.linspace(0,2*pi,11,endpoint=False)]),pi_,s.rig('leg_'+q),300) for q,k in(('L',1),('R',-1))]
    [s.aro2('br'+q,T('cuero','#5c3418','#44240f',rug=.5),s.m-s.dm*.06,s.dm,.092,.05,'arm_'+q,k,or_) for q,k in(('L',1),('R',-1))]
    # hacha barbada en la derecha
    W=s.rig('arm_R');c=(s.m+s.dm*.095)*[-1,1,1];d_=A_([-.12,.75,.62]);d_/=np.linalg.norm(d_);ma=T('madera','#a06c3c','#7c4c24',rel=.5,esc=.2);a0,b0=c-d_*.22,c+d_*.50;s.pieza('mango',tubo([a0,c,b0],[.030,.026,.030],10,arr=(1,0,0)),ma,W,110);s.pieza('cuero_m',tubo([c+d_*(-.10+.20*t)+(np.cross(d_,[1,0,0])*np.cos(t*38)+A_([1,0,0])*np.sin(t*38))*.024 for t in np.linspace(0,1,44)],.010,6,arr=tuple(d_)),cu,W,220)
    f_=A_([0,-.62,.75]);f_-=d_*(f_@d_);f_/=np.linalg.norm(f_);x=np.cross(d_,f_);h0=c+d_*.40
    perf=[(-.055,-.055),(.045,-.050),(.12,-.115),(.215,-.175),(.262,-.10),(.280,.0),(.262,.11),(.205,.20),(.12,.115),(.045,.060),(-.055,.055)];L=[]
    for z,e in((-.034,.0),(-.030,.4),(0,1),(.030,.4),(.034,0)):L.append([h0+f_*u+d_*v+x*z*(1.25 if u<.05 else 1-.92*sua(A_(u),.10,.27)) for u,v in perf])
    L=[np.mean(L[0],0)[None].repeat(11,0)]+L[0:1]+L[4:]+[np.mean(L[4],0)[None].repeat(11,0)];g=anillos(L);q=np.cross(g[0][22]-g[0][11],g[0][12]-g[0][11]);o=s.pieza('hacha',g,ac,W,220);bpy.context.view_layer.objects.active=o;edita([o],lambda:bpy.ops.mesh.normals_make_consistent(inside=False));V=verts(o);bordea(o,sua((V-h0)@f_,.225,.240)*0.);s.pieza('hachac',une(tubo([h0-d_*.075,h0+d_*.075],[.046,.046],12,arr=tuple(f_)),bola(h0+d_*.115,[.038]*3,12,8)),or_,W,190)
    # escudo redondo de tablas
    W=s.rig('arm_L');c=(s.m+s.dm*.05)*[1,1,1]+A_([.10,-.01,.06]);n_=A_([.62,.0,.78]);n_/=np.linalg.norm(n_);u=np.cross([0,1.,0],n_);v=np.cross(n_,u);R_=.245;L=[]
    for r in np.linspace(.02,1,9):L.append([c+(u*np.cos(a)+v*np.sin(a))*R_*r+n_*(.055*(1-r*r)-.007*(np.abs(np.sin(np.cos(a)*r*R_/.082*pi+pi/2))>.97)) for a in np.linspace(0,2*pi,72,endpoint=False)])
    g=anillos(L);g=g if np.cross(g[0][72*5]-g[0][72*4],g[0][72*4+1]-g[0][72*4])@n_>0 else gira(g);o=s.pieza('tablas',g,T('madera','#2c74d0','#1c58ac','#f4e8cc',rel=.5,esc=.16,rug=.6),W,300);a=np.tile(np.linspace(0,2*pi,72,endpoint=False),9);bordea(o,(np.sin(a*2)>0)*1.);modif(o,'SOLIDIFY',thickness=.022,offset=-1);aplica(o)
    s.pieza('orla',tubo([c+(u*np.cos(a)+v*np.sin(a))*R_ for a in np.linspace(0,2*pi,44,endpoint=False)],.024,8,True,arr=tuple(n_)),or_,W,330);s.pieza('umbo',une(bola(c+n_*.045,[.070]*3,16,10),*[bola(c+(u*np.cos(a)+v*np.sin(a))*R_+n_*.022,[.015]*3,8,6) for a in np.linspace(0,2*pi,10,endpoint=False)]),or_,W,380)
    s.pieza('rabo',tubo([(0,.60,-.25),(.0,.62,-.31)]+[(.035*np.sin(t),.62+.035*np.cos(t)-.035+.02*t/6,-.32-.018*t) for t in np.linspace(0,7,20)],[.030]+[.026]*19+[.020,.012],9),piel,s.rig('tail'),200);s.fin()
def aro2(s,nom,mat,c,d,r,l,h,k,met=None):
    """Brazalete recto alrededor de un miembro."""
    u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);an=lambda r_,t:[(c+d*t+(u*np.cos(a)+v*np.sin(a))*r_)*[k,1,1] for a in np.linspace(0,2*pi,28,endpoint=False)];g=anillos([an(r*.8,-l),an(r,-l),an(r*1.03,0),an(r,l),an(r*.8,l)]);n=np.cross(g[0][28*2]-g[0][28],g[0][29]-g[0][28]);s.pieza(nom,g if n@(g[0][28]-(c-d*l)*[k,1,1])>0 else gira(g),mat,s.rig(h),150)
    if met:s.pieza(nom+'r',une(*[tubo([(c+d*t+(u*np.cos(a)+v*np.sin(a))*r)*[k,1,1] for a in np.linspace(0,2*pi,24,endpoint=False)],.011,6,True,arr=tuple(d*[k,1,1])) for t in(-l,l)]),met,s.rig(h),220)
Juve.aro2=aro2
# ------------------------------------------------------------------ hamburguesa
def f_hamburguin():
    s=Juve('hamburguin');T=s.T;boca=[C_((0,.735,.60),(.200,.775,.50),.062,.040,.012,(1,1,1.8),1,1)]
    pan=[E_((0,.80,0),(.565,.285,.565),.05),E_((0,.72,0),(.550,.115,.550),.07)];aba=[E_((0,.375,0),(.520,.135,.520),.05),E_((0,.43,0),(.525,.075,.525),.05)];plano=C_((-1.5,.45,0),(1.5,.45,0),.27,.27,.03,(1,1,3),0,1)
    s.mus('head',*pan,E_((0,.38,0),(.50,.245,.50),.02,0,1),C_((.12,.985,.42),(.30,1.0,.33),.035,.030,.05,(1,1,1),1),*boca)
    tosta=lambda V,N:sua(V[:,1]+.02*ruido(V,1.2),.80,1.02)*.85;miga=lambda V,N:sua(-N[:,1],.55,.75)*(np.hypot(V[:,0],V[:,2])<.56)*(V[:,1]<.72);rub=lambda V,N:.8*sua(1-np.hypot((np.abs(V[:,0])-.33)/.085,(V[:,1]-.80)/.060),0,.8)*(V[:,2]>.2)
    pa=T('cuero','#f0a848','#e89c3c','#c8641c',borde2='#64141c',borde3='#fbe6b8',rug=.38,rel=.18,esc=.12);s.Lh=[p for h,p in s.q];s.Vh,s.Nh=s.masa('pan','head',s.Lh,pa,3000,.0095,None,1.4,borde=suma(tosta),borde2=dentro(boca,.012),borde3=miga)
    s.masa('base','body',aba,pa,900,.012,None,1.,borde=lambda V,N:sua(.36-V[:,1],0,.12)*.8,borde3=lambda V,N:sua(N[:,1],.6,.8));v,q=_malla(s.Lh,.02);b=BVHTree.FromPolygons([Vector(x) for x in v],q.tolist())
    # sésamo grande
    G=[];rg=s.rg;K=[]
    for _ in range(600):
        x,z=rg.uniform(-.48,.48,2);r=b.ray_cast(Vector((x,2,z)),Vector((0,-1,0)))
        if r[0] is None or r[0][1]<.88 or (z>.30 and r[0][1]<1.0):continue
        p=A_(r[0]);n=A_(r[1])
        if any(np.linalg.norm(p-q)<.105 for q in K):continue
        K.append(p);t=np.cross(n,rg.normal(0,1,3));t/=np.linalg.norm(t);G.append(tubo([p-t*.026,p-t*.010+n*.004,p+t*.012+n*.004,p+t*.030],[.007,.017,.015,.003],8,arr=tuple(n),plano=.75))
    s.pieza('sesamo',une(*G),T('hueso','#fff4d4','#f0dcac',rug=.35),s.rig('head'),30*len(G))
    # capas: carne, queso fundido, tomate, pepinillo, lechuga
    def disco(nom,y,r,g,mat,tris,f=lambda a:0,dy=lambda a,t:0,h='body',n=110,**k):
        hs=np.linspace(0,2*pi,n,endpoint=False);L=[]
        for rr,yy in((.2,g/2),(.7,g/2),(.93,g/2),(1,g*.28),(1.012,0),(1,-g*.28),(.93,-g/2),(.7,-g/2),(.2,-g/2)):L.append([((r+f(a))*rr*np.sin(a),y+yy+dy(a,rr),(r+f(a))*rr*np.cos(a)) for a in hs])
        g_=anillos(L);c=np.cross(g_[0][n]-g_[0][0],g_[0][1]-g_[0][0]);o=s.pieza(nom,g_ if c[1]>0 else gira(g_),mat,s.rig(h),tris);return o
    ca=T('cuero','#74381c','#54260f','#8c4824',rug=.55,rel=.9,esc=.10,hueco=.35);V,F=_malla([E_((0,.515,0),(.548,.058,.548),.02)],.0095,lambda P:.006*ruido(P,3.)+.005*np.sin(P[...,0]*70)*np.sin(P[...,2]*66));s.pieza('carne',(V,F.tolist(),_caja(V,F)),ca,s.rig('body'),760)
    qu=T('goma','#ffc02c','#f8a818',rug=.25)
    cu=lambda a:.555*(1/max(abs(np.cos(a+.6)),abs(np.sin(a+.6)))-1)*.42;disco('queso',.578,.545,.026,qu,560,lambda a:cu(a),lambda a,t:-(max(0,t-.8)/.2)*(.020+.55*cu(a)+.02*max(0,np.sin(a*5))))
    s.pieza('gotas',une(*[tubo([((r:=.575)*np.sin(a),.575,r*np.cos(a)),(.590*np.sin(a),.545,.590*np.cos(a)),(.592*np.sin(a),.545-l,.592*np.cos(a)),(.590*np.sin(a),.535-l,.590*np.cos(a))],[.030,.030,.024,.012],9,arr=(np.cos(a),0,-np.sin(a)),plano=.6) for a,l in((.35,.075),(-.55,.05),(1.5,.09),(-1.9,.07),(2.7,.08),(3.6,.05))]),qu,s.rig('body'),380)
    to=T('goma','#e83420','#c42014','#ff8060',rug=.18);[s.pieza('tom%d'%i,tubo([(.30*np.sin(a),.590,.30*np.cos(a)),(.30*np.sin(a),.622,.30*np.cos(a))],[.275,.275],30,arr=(0,0,1)),to,s.rig('body'),130) for i,a in enumerate((.9,-1.1,3.0))]
    le=T('goma','#7cc83c','#54a428','#c4ec7c',rug=.38,rel=.35,esc=.12);o=disco('lechuga',.648,.565,.014,le,1500,lambda a:.045+.030*np.sin(a*9)+.015*np.sin(a*23+1),lambda a,t:max(0,t-.62)*(.085*np.sin(a*15)+.045*np.sin(a*31+2))-.045*max(0,t-.8),n=220);V=verts(o);bordea(o,sua(np.hypot(V[:,0],V[:,2]),.52,.62))
    s.ojo_((.158,.905,.455),.112,(.14,.10,1),'#a85c1c',pa,ab=.46,ira=.42,claro='#f8bc50',abajo=.80)
    s.ceja(T('pelaje','#5c2c10','#401c08',rel=.4),[(.050,.985,.540),(.15,1.040,.510),(.27,1.070,.430)],.033)
    d=T('hueso','#fffaf0','#f0e4cc',rug=.15);s.dientes(d,[((k*x,.790+.10*x*x*4,z),(k*x,.790+.1*x*x*4-l,z+.004),r) for k in(1,-1) for x,z,l,r in((.035,.575,.045,.026),(.095,.565,.078,.029),(.152,.540,.040,.022))],tris=46)
    s.pieza('lengua',tubo([(0,.700,.36),(0,.705,.50),(0,.690,.575),(.0,.655,.605)],[.09,.105,.095,.05],14,plano=.30),T('goma','#f0607c','#c83c5c',rug=.18),s.rig('head'),130)
    # brazos con guante blanco y zapatillas
    br=T('cuero','#a85c28','#8c481c',rug=.4);gu=T('goma','#fdf8f0','#e8dfd0','#e8402c',rug=.4);za=T('goma','#e83c2c','#c02c20','#fff8ec',rug=.3)
    for q,k in(('L',1),('R',-1)):
        K=A_([k,1,1]);Wb=s.rig('arm_'+q);s.pieza('brazo'+q,tubo([(k*.44,.43,0),(k*.545,.385,.02),(k*.605,.335,.07)],[.052,.050,.044],12,arr=(0,0,1)),br,Wb,130);m=A_([.625,.315,.105]);P=[E_(tuple(m*K),(.080,.072,.085),.02),*[C_(tuple((m+A_([.03*j,-.012,.055]))*K),tuple((m+A_([.036*j-.01,-.030,.115]))*K),.036,.033,.012) for j in(-1.2,0,1.2)],C_(tuple((m+A_([-.045,.035,.02]))*K),tuple((m+A_([-.075,.070,.055]))*K),.031,.027,.02)];s.masa('guante'+q,'arm_'+q,P,gu,520,.007)
        s.pieza('puñog'+q,tubo([(A_([.600,.345,.055])+A_([0,.040,.030])*np.cos(a)*1.0+A_([.040,0,-.02])*np.sin(a)+A_([0,.01,0]))*K for a in np.linspace(0,2*pi,20,endpoint=False)],.018,8,True,arr=(k*.5,-.5,.6)),gu,Wb,130)
        Wp=s.rig('leg_'+q);s.pieza('pierna'+q,tubo([(k*.19,.30,0),(k*.20,.10,0)],[.060,.055],12,arr=(0,0,1)),br,Wp,90);V,F=_malla([E_((k*.225,.075,.055),(.100,.082,.150),.03),C_((k*.215,.10,-.02),(k*.21,.15,-.02),.078,.072,.03)],.008);V[:,1]=np.maximum(V[:,1],.028);o=s.pieza('zapa'+q,(V,F.tolist(),_caja(V,F)),za,Wp,380);bordea(o,((V[:,2]>.130)&(V[:,1]<.115))*1.);V,F=_malla([E_((k*.225,.025,.055),(.112,.030,.162),.01)],.008);V[:,1]=np.maximum(V[:,1],0);s.pieza('suela'+q,(V,F.tolist(),_caja(V,F)),gu,Wp,180);s.pieza('cordon'+q,une(*[tubo([(k*(.225-.045),.128+.018*i,.115-.045*i),(k*.225,.150+.015*i,.120-.045*i),(k*(.225+.045),.128+.018*i,.115-.045*i)],.010,6) for i in range(3)]),gu,Wp,130)
    s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
