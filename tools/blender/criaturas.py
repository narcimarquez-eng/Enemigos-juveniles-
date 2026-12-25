# Criaturas que en el diseño clásico iban casi sin ropa: ahora vestidas, con cabeza propia, colas, pezuñas y pelo.
from bestias import *
from bestias import _uv,_rota
# ------------------------------------------------------------------ piezas
def pezunas(s,pez):
    for q in'LR':
        a=s.c.pierna[q][2];h=s.pie;C=lambda y,rx,rz,z:[np.array([a[0]+rx*np.sin(x),y,a[2]+z+rz*np.cos(x)]) for x in np.linspace(0,2*pi,28,endpoint=False)]
        g=anillos([C(h+.045,.052,.058,.0),C(h*.75+.02,.062,.072,.012),C(h*.62,.066,.080,.02),C(h*.25,.078,.098,.034),C(.0,.086,.112,.044),C(.0,.004,.004,.04)]);v=g[0].copy();v[(np.abs(v[:,0]-a[0])<.018)&(v[:,2]>a[2]+.03),2]-=.035;n=np.cross(g[0][28]-g[0][0],g[0][1]-g[0][0])@(g[0][0]-g[0][:28].mean(0));s.pieza('pezuna'+q,(v,g[1],g[2]) if n>0 else gira((v,g[1],g[2])),pez,s.rig('Knee_Hock_'+q),220)
def espalda(s,y,x=0.):r=s.c.b.ray_cast(Vector((x,y,-2)),Vector((0,0,1)));return -2+(r[3] or 1.85)
def cola(s,mat,pts,radios,tris=420,y=None,anillado=0,nom='cola',arr=(1,0,0)):
    """pts en metros desde la base de la espalda; z negativa hacia atrás. Devuelve la punta y su dirección."""
    y=s.cin-.10 if y is None else y;o=np.array([0,y,espalda(s,y)+.05]);t=np.linspace(0,1,len(pts));T_=np.linspace(0,1,40);Q=np.array(pts,float);Q=np.stack([np.interp(T_,t,Q[:,k]) for k in range(3)],1)
    for _ in range(6):Q[1:-1]=.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    R=np.interp(T_,np.linspace(0,1,len(radios)),radios)*(1+anillado*np.sin(T_*150));Q=Q+o;Q[:,1]=np.maximum(Q[:,1],R+.01);s.pieza(nom,tubo(Q,R,10,arr=arr),mat,s.rig('Pelvis_Chassis'),tris,1.5);return Q,R
def pelo_cuerpo(s,mat,q,tris=1300,sep=.012):o=s.concha('manto%d'%len(s.pr),q,sep,mat,3);s.pon(o,s.c.pesa,tris,1.4);return o
def venas(s,color,donde,r=.0075,fuerza=.9,pasos=7,paso=.034):
    """Grietas encendidas que recorren la piel; donde: {hueso: cuántas}."""
    V=s.V;N=s.c.N;rg=s.rg
    for hu,(n,f) in donde.items():
        ix=np.where((s.c.dom[:len(V)]==n_(hu))&f(V))[0]
        if not len(ix):continue
        S_=V[ix];G=[]
        for i in rg.choice(len(ix),n):
            p=S_[i];d=rg.normal(0,1,3);P=[p]
            for _ in range(pasos):
                nn=N[ix[((S_-p)**2).sum(1).argmin()]];d=d-nn*(d@nn);d=d/np.linalg.norm(d)+rg.normal(0,.55,3)*[1,.8,1];q=p+d/np.linalg.norm(d)*paso;hit=s.c.b.find_nearest(Vector(q));q=np.array(hit[0])
                if ((S_-q)**2).sum(1).min()>.05**2:break
                P.append(q);p=q
            if len(P)>3:G.append(tubo(P,r*np.interp(np.linspace(0,1,len(P)),[0,.3,1],[.35,1,.2]),5))
        if G:s.luz(une(*G),hu,color,fuerza)
def grietas(s,sep=.085,an=.011,k=.9):
    P=[]
    for p in s.V[np.random.default_rng(5).permutation(len(s.V))]:  # semillas repartidas por igual en toda la piel
        if all((p-q)@(p-q)>sep*sep for q in P):P.append(p)
    P=np.array(P)
    def f(Q):
        o=np.zeros(len(Q))
        for a in np.array_split(np.arange(len(Q)),12):d=np.sort(np.linalg.norm(Q[a,None]-P[None],axis=2),1)[:,:2];o[a]=np.clip(1-(d[:,1]-d[:,0])/an,0,1)
        return o*k
    return f
def lunares(s,f=1.,u=.6,k=.6):return lambda Q:np.clip((np.sin(Q[:,0]*23*f+3*np.sin(Q[:,1]*9*f))*np.sin(Q[:,1]*19*f+2*np.sin(Q[:,2]*14*f))-u)*6,0,1)*k
def panza_clara(s,k=.8,an=.85):return lambda Q:np.clip((Q[:,2]-.055)*14,0,1)*np.clip((s.hx*an-np.abs(Q[:,0]))*14,0,1)*np.clip((Q[:,1]-s.cin+.2)*9,0,1)*np.clip((s.c.cuello+.02-Q[:,1])*12,0,1)*k
def par_tubo(s,nom,pts,radios,mat,W,tris=260,n=10,anillado=0,U=None):
    """Tubo suave a ambos lados de la cabeza, en unidades de cabeza."""
    U=U or s.U;t=np.linspace(0,1,len(pts));T_=np.linspace(0,1,30);Q=np.array(pts,float);Q=np.stack([np.interp(T_,t,Q[:,k]) for k in range(3)],1)
    for _ in range(5):Q[1:-1]=.5*Q[1:-1]+.25*(Q[:-2]+Q[2:])
    R=np.interp(T_,np.linspace(0,1,len(radios)),radios)*U*(1+anillado*np.sin(T_*80));s.pieza(nom,une(*[tubo([s.P(k*x,y,z) for x,y,z in Q],R,n,arr=(0,0,1)) for k in(1,-1)]),mat,W,tris);return Q
def hojas_falda(s,mats,y=None,n=26,L=(.26,.40),an=.055,off=.045,filas=2):
    y=s.cin+.02 if y is None else y;rg=s.rg
    for j in range(filas):
        G=[]
        for h in np.linspace(0,2*pi,n,endpoint=False)+j*.12:r=s.c.radio(y,h)+off+.012*(filas-j);q=np.array([np.sin(h),0,np.cos(h)]);G.append(hoja_(q*r+[0,y,0],q*.22+[rg.normal(0,.07),-1,rg.normal(0,.07)],rg.uniform(*L)*(1-.28*j),an,q,.08))
        s.pieza('hojas%d'%j,une(*G),mats[j%len(mats)],s.rig('Pelvis_Chassis'),26*n)
def soga_cinto(s,so,nudo=True):
    s.pieza('soga',cinturon(s.c,s.cin+.02,.045,.022,.045),so,s.rig('Pelvis_Chassis'),240)
    if nudo:p=s.cuelga(.0,.02,.095);s.pieza('nudo',une(bola(p,[.05,.035,.03],12,7),*[tubo([p,p+[k*.04,-.10,.02],p+[k*.05,-.22,.03]],[.017,.015,.02],6,arr=(0,0,1)) for k in(1,-1)]),so,s.rig('Pelvis_Chassis'),130)
def setas(s,puntos,W,tallo,som,k=1.):
    G1=[];G2=[]
    for a,h in puntos:h=h*k;a=np.array(a);G1.append(tubo([a-[0,.02,0],a+[0,h,0]],[.016*k,.011*k],7,arr=(1,0,0)));G2.append(anillos([[a+[r*k*np.sin(x),h+y*k,r*k*np.cos(x)] for x in np.linspace(0,2*pi,14,endpoint=False)] for r,y in((.002,.040),(.030,.032),(.050,.006),(.046,-.006),(.004,.002))]))
    s.pieza('setas_t',une(*G1),tallo,W,100);s.pieza('setas',une(*G2),som,W,360)
def eslabones(P,r=.016,g=.0045):
    G=[]
    for i,(a,b) in enumerate(zip(P,P[1:])):
        c=(a+b)/2;d=(b-a)/np.linalg.norm(b-a);e=np.cross(d,[0,0,1.] if i%2 else [1.,0,0]);e/=np.linalg.norm(e);G.append(tubo([c+d*r*1.35*np.cos(x)+e*r*.8*np.sin(x) for x in np.linspace(0,2*pi,10,endpoint=False)],g,4,True))
    return une(*G)
def grillete(s,q,mat,n=5):
    s.aro(*s.c.brazo[q][1:],.80,'Elbow_Joint_'+q,'gri'+q,mat,.020,.016,180);a,b,c=s.c.brazo[q];p=b+(c-b)*.80+[0,-.03,-.05];s.pieza('cadena'+q,eslabones([p-np.array([0,.036*i,.0]) for i in range(n+1)]),mat,s.el(q),60*n)
LIMPIO=dict(pest=False,dientes=False)
# ------------------------------------------------------------------ ogro
def f_gorvak():
    def esc(b):orco(b.orejas(2.2,(.98,.15,-.15),1.5),1.15);b.mueve((0,-1.2,1.),(.8,.6,.7),(0,-.05,.35)).escala((0,2.6,-.8),(3,1.6,3),(.90,.92,.95)).mueve((0,-3.6,.2),(2.6,.9,1.6),(0,-.25,.25))
    ficha('gorvak',{**GORDO,'upperarm':(1.35,1.9),'lowerarm':(1.5,1.9),'head':(1.2,1.2)},PANZA,2.30,'middleage_caucasian_male','brown',{**TORSO,**ORCO,'head/head-fat-incr':.8,'nose/nose-scale-horiz-incr':.8},marca=.3,esculpe=esc,luzpiel=.95)
    s=Sastre('gorvak');T=s.T;cu=T('cuero','#5a3824','#321c10');pi_=T('pelaje','#5c4a34','#382a1c');so=T('burda','#8a7648');hu=T('hueso','#d0c4a0','#8c7a54');li=T('burda','#6a5c44','#463a28');hi=T('hierro','#6c6a68','#403c38')
    s.pantalon(li,hasta=s.c.cadera-.16,tris=170);bt=tronco(s);s.faldon(cu,s.rod+.04,.13,8,.016,.024,rasga=.26,sobre=(s.pan,),tris=520);s.faldon(pi_,s.rod+.20,.14,7,.014,.044,rasga=.20,tris=380);soga_cinto(s,so,False);s.tahali(cu,1,.040,bt)
    s.craneo(s.cuelga(0,.00,.11),.070,hu,s.rig('Pelvis_Chassis'),tris=240)
    for i,h in enumerate((-.95,-.6,.6,.95)):p=s.cuelga(h,-.02,.09);s.pieza('huesito%d'%i,une(tubo([p,p+[0,-.03,.0],p+[.01,-.15,.01],p+[.012,-.18,.01]],[.017,.010,.010,.018],7,arr=(1,0,0))),hu,s.rig('Pelvis_Chassis'),50)
    s.vendas(li,'Elbow_Joint_',.40,.92,7,140);s.hombreras(cu,hi,3,'R',1.10,tris=380);s.tonos('#2a2414','#5c5030',50);pelliza(s,pi_,.16);s.pelambre(s.hombros(.16),420,(.09,.17),('#241a10','#7c6648'))
    s.rostro('eyebrow012',('#241c10','#4a3c24'),ojos='#ffc070');colmillos(s,hu,1.05,-2.75,1.35,.30,.15)
    for i in s.raices(lambda u,x,z,N:(u>.86 and abs(x)<.4 and z<.3),46):x=s.V[i,0]/s.rx;s.tira(i,s.rg.uniform(.10,.18),[x*.8,1.4,-.5],.04,s._m('m'),5,.7,.4,onda=.1)
    # garrote: un fémur gigante
    p,d,f,l=s.eje('R');t=np.linspace(0,1,14);s.pieza('femur',une(tubo([p+d*(-.22+1.10*x) for x in t],np.interp(t,[0,.05,.15,.5,.82,1],[.03,.045,.032,.034,.050,.060]),10,arr=f),*[bola(p+d*.90+f*k*.055,[.075]*3,14,9) for k in(1,-1)],*[bola(p-d*.22+f*k*.03,[.040]*3,10,7) for k in(1,-1)]),hu,s.el('R'),520);s.pieza('ato',une(*[tubo([p+d*(-.07+.02*i)+.037*(np.cos(a)*f+np.sin(a)*l) for a in np.linspace(0,2*pi,12,endpoint=False)],.012,5,True,arr=d) for i in range(8)]),cu,s.el('R'),260)
    dedos_garra(s,T('hueso','#4c4430'),.6);garras_pie(s,T('hueso','#4c4430'))
    s.pinturas=[(manchas(29,35,.55,.5),'#3c3c1c'),(lunares(s,1.3,.75,.5),'#a89c5c')];s.ve(True,True,(0,2.4),(s.cin-.05,9),(-1,s.c.cadera));s.fin(srgb('#8c8852'),.80,1.2,tris=5400,brillo=.25)
# ------------------------------------------------------------------ minotauro
def f_asteron():
    ficha('asteron',BESTIA,MACHO,2.24,'middleage_caucasian_male','brown',{**TORSO},marca=.7,luzpiel=.50)
    s=Sastre('asteron');T=s.T;pl=T('pelaje','#5a3824','#34200f','#241812',esc=.08,rel=.55);cu=T('cuero','#4a2a18','#28150c');br=T('hierro','#a87838','#5c3c18');ne=T('hierro','#3c3c42','#1e1e22');ro=T('lana','#6c1c12','#3c0e0a','#b08a3c');hu=T('hueso','#d8ccac','#6c5a40');pez=T('hueso','#2a2018','#14100c');ma=T('madera','#3c2618')
    s.pantalon(pl,s.pie+.0,.022,560,0);s.tonos('#1c100a','#6a4228',60);s.pelambre(s.c.pi&(s.y<s.rod+.05)&(s.y>s.pie+.03),300,(.08,.14),off=.022,baja=1.1,an=.06);pezunas(s,pez)
    bt=tronco(s);s.faldon(ro,s.rod+.02,.12,9,.016,.028,rasga=.14,sobre=(s.pan,),tris=520);s.tiras(cu,br,14,.30);s.cinto(cu,br,.11,.050);s.tahali(cu,1,.034,bt);s.tahali(cu,-1,.034,bt)
    mz=lambda V:np.clip((V[:,2]-1.18)*5,0,1);cabeza(s,'asteron',pl,1.42,mz,'#ff8a1c','r',3000,fuerza=.8);P=s.P
    Q=par_tubo(s,'cuernos',[(.55,.72,-.10),(1.05,.92,-.12),(1.75,1.02,.0),(2.25,1.45,.22),(2.32,2.10,.40),(2.15,2.55,.45)],[.24,.23,.20,.16,.09,.01],hu,s.rig(s.H),460,11,.03)
    s.pieza('argollas',une(*[tubo([P(k*1.62,1.0,-.02)+.225*s.U*np.array([.25*k*np.sin(a),np.cos(a),np.sin(a)]) for a in np.linspace(0,2*pi,18,endpoint=False)],.012,6,True) for k in(1,-1)]),br,s.rig(s.H),200)
    s.pieza('aro_n',tubo([P(.20*np.cos(a),-.70+.20*np.sin(a),1.84) for a in np.linspace(0,2*pi,20,endpoint=False)],.0095,7,True,arr=(0,0,1)),br,s.rig(s.H),130)
    pelliza(s,pl,.22);s.pelambre(s.hombros(.22),620,(.12,.22),('#160c08','#6a4026'));s.hombreras(br,cu,4,'LR',1.12,tris=720);picos(s,hu,'LR',1.22,2,.16)
    s.brazales(cu,br,1.2,1.9,.014);p,d,f,l=s.eje('R')
    m,h=hacha(p,d,f,1.12,.40);_,h2=hacha(p,d,-f,1.12,.40);s.pieza('mango',m,ma,s.el('R'),130);s.pieza('hoja',h,ne,s.el('R'),290,liso=False);s.pieza('hoja2',h2,ne,s.el('R'),290,liso=False);s.loft('R',[(1.0,.032,.032),(1.24,.036,.036),(1.30,.022,.022),(1.42,.001,.001)],br,80)
    for k in(1,-1):
        for t in(.98,1.12,1.26):s.luz(tubo([p+d*(t)+f*k*.09+l*.014,p+d*(t+.03)+f*k*.15+l*.011,p+d*(t-.01)+f*k*.21+l*.008],[.006,.008,.002],5),'Elbow_Joint_R','#ff6a14',.95);s.luz(tubo([p+d*(t)+f*k*.09-l*.014,p+d*(t+.03)+f*k*.15-l*.011,p+d*(t-.01)+f*k*.21-l*.008],[.006,.008,.002],5),'Elbow_Joint_R','#ff6a14',.95)
    T_='Torso_Main';venas(s,'#ff5a10',{T_:(6,lambda V:(V[:,2]>.05)&(V[:,1]>s.cin+.10)&(V[:,1]<s.c.hombro-.08)),'Arm_Or_Foreleg_L':(2,lambda V:V[:,1]>0),'Arm_Or_Foreleg_R':(2,lambda V:V[:,1]>0)},.006)
    s.rostro(None,**LIMPIO);s.pinturas=[(manchas(33,29,.5,.5),'#1c0e08')];s.ve(False,True,(0,2.4),(s.cin-.05,9));s.fin(srgb('#5c3a24'),.88,1.3,tris=4200,brillo=.25,tapado=True)
# ------------------------------------------------------------------ licántropo de escarcha
def f_hrodulf():
    ficha('hrodulf',{**ATLETA,'lowerarm':(1.35,1.5)},MACHO,2.20,'middleage_caucasian_male','ice',{**TORSO},marca=.7,luzpiel=.6)
    s=Sastre('hrodulf');T=s.T;pl=T('pelaje','#5c646c','#343a42','#a4acb2',esc=.085,rel=.6);li=T('burda','#3c4450','#232830','#5c6470');cu=T('cuero','#33261e');hi=T('hierro','#8a929c','#4c525a');di=T('hueso','#e8e4d8','#a8a08c');ga=T('hueso','#24282e','#14161a')
    c=s.c;pelo_cuerpo(s,pl,(s.tr&(s.y>s.cin-.06))|(s.br&(s.tb<1.80)),1900);s.pantalon(li,s.rod-.16,.020,480);s.faldon(li,s.rod+.10,.10,7,.014,.026,rasga=.30,sobre=(s.pan,),tris=420);s.cinto(cu,hi,.07,.046)
    vi=lambda V:np.clip((-.10-V[:,1]+.02*V[:,2])*6,0,1)*np.clip((V[:,2]-.1)*4,0,1);cabeza(s,'hrodulf',pl,1.40,vi,'#6cc8f0',True,3000,fuerza=.45);P=s.P
    s.pieza('trufa',bola(P(0,-.07,1.90),np.array([.16,.12,.10])*s.U,14,9),T('goma','#1c1c20','#0c0c0e',rug=.3),s.rig(s.H),90)
    dientes(s,[(.17,-.36,1.42,1.6),(.21,-.36,1.15),(.24,-.36,.90),(.08,-.36,1.55,.7)],di,.20,.055,s.rig(s.H),-1);dientes(s,[(.14,-.52,1.30,1.5),(.19,-.50,1.05),(.22,-.48,.82)],di,.18,.05,s.rig(MAND));s.pieza('lengua',tubo([P(0,-.44,.5),P(0,-.42,1.0),P(0,-.46,1.32)],np.array([.17,.16,.08])*s.U,9,plano=.35,arr=(0,1,0)),T('goma','#a04850','#6c2830'),s.rig(MAND),90)
    s.tonos('#262c32','#b4bec6',60);s.pelambre(s.hombros(.26),760,(.13,.25),('#22282e','#bcc6ce'));s.pelambre(s.tr&(s.V[:,2]>.05)&(s.y>s.cin+.10)&(np.abs(s.V[:,0])<s.hx*.8),200,(.08,.14),off=.02,baja=1.1)
    s.pelambre(s.br&(s.tb>1.1)&(s.tb<1.8),260,(.08,.14),off=.02,baja=1.2);s.pelambre(c.pi&(s.y<s.rod-.02)&(s.y>s.pie+.02),200,(.07,.12),off=.012,baja=1.1)
    Q,R=cola(s,pl,[(0,0,0),(0,-.06,-.14),(0,-.26,-.30),(0,-.50,-.36),(0,-.66,-.30)],[.05,.075,.105,.085,.01],460)
    for q in'LR':grillete(s,q,hi)
    dedos_garra(s,ga,1.5);garras_pie(s,ga)
    # escarcha pegada a los hombros
    rg=s.rg
    for q_,k in(('L',1),('R',-1)):a,b=c.brazo[q_][:2];ax=(b-a)/np.linalg.norm(b-a);s.cristal([(a+ax*(.07*j-.05)+np.array([0,s.RB[q_]+.03,.04*z]),[k*(.15+.3*j),1.,.4*z-.3],rg.uniform(.10,.20),.017) for j in range(3) for z in(-1,1)],'Arm_Or_Foreleg_'+q_,'#a8ecff',.4)
    s.rostro(None,**LIMPIO);s.pinturas=[(manchas(33,29,.5,.5),'#2c343c')];s.ve(False,True,(1.6,2.4),(s.cin-.05,s.cin-.04),(-1,s.rod));s.fin(srgb('#6c747c'),.9,1.4,tris=3000,brillo=.2,tapado=True)
# ------------------------------------------------------------------ gárgola
def f_mordek():
    def esc(b):orco(b.orejas(2.4,(.85,.55,-.3),1.2),.85);b.mueve((.95,.85,.5),(.9,.4,.8),(0,.0,.30)).mueve((0,-1.2,1.),(.6,.5,.7),(0,.25,-.25)).mueve((1.5,-1.2,.2),(.7,.7,.9),(.18,.1,.2))
    ficha('mordek',ATLETA,MACHO,2.24,'middleage_caucasian_male','ice',{**TORSO,**ORCO,**ENJUTO,'x:mouth-open':.25,'ears/*-ear-shape-pointed':1.},marca=.9,esculpe=esc,luzpiel=.95)
    s=Sastre('mordek');T=s.T;pi_=T('hueso','#8c8e8a','#5c5f5c',mugre=.6,rel=.7);pi2=T('hueso','#74776f','#454843',mugre=.7,rel=.8);mu=T('burda','#5c6c40','#38452a');li=T('lino','#7c7c74','#54544e','#a8a498');hi=T('hierro','#5c6064','#343638')
    s.pantalon(li,hasta=s.c.cadera-.16,tris=160);bt=tronco(s);s.faldon(li,s.rod-.08,.09,5,.014,.032,rasga=.16,angs=(-.75,.75),tris=300,n=60,sobre=(s.pan,));s.faldon(li,s.rod+.10,.10,11,.014,.026,rasga=.20,sobre=(s.pan,),tris=440);s.cinto(pi2,pi_,.12,.050)
    s.coraza(pi2,.030,ancho=.80,tris=620,y0=s.c.hombro-.30,escote=.10);s.hombreras(pi2,pi_,3,'LR',1.12,tris=560);s.brazales(pi2,pi_,1.25,1.9,.016);s.grebas(pi2,pi_,.020)
    p=np.array([0,s.c.hombro-.10,s.sup_z(0,s.c.hombro-.10)+.045]);s.pieza('roseton',une(*[tubo([p+r*np.array([np.sin(a),np.cos(a),0]) for a in np.linspace(0,2*pi,24,endpoint=False)],.0085,6,True,arr=(0,0,1)) for r in(.075,.030)],*[tubo([p+.030*np.array([np.sin(a),np.cos(a),0]),p+.075*np.array([np.sin(a),np.cos(a),0])],.006,5,arr=(0,0,1)) for a in np.linspace(0,2*pi,8,endpoint=False)]),pi_,s.rig('Torso_Main'),420);s.luz(bola(p-[0,0,.004],[.027,.027,.012],12,7),'Torso_Main','#7ae0ff',.95)
    s.alas(pi_,T('cuero','#787a74','#4c4f4a',esc=.2),1.12);Q,R=cola(s,pi_,[(0,0,0),(0,-.10,-.20),(.05,-.45,-.42),(.14,-.72,-.62),(.24,-.72,-.86),(.26,-.56,-1.0)],[.075,.062,.045,.034,.026,.016],420,anillado=.05);d=Q[-1]-Q[-4];s.pieza('punta',hoja_(Q[-1]-d*.2,d,.17,.055,[1,0,0],.3),pi2,s.rig('Pelvis_Chassis'),60)
    cuernos(s,pi_,[(1.25,2.0,.1),(1.8,3.2,.1),(2.3,4.6,-.4),(2.2,6.0,-1.0),(1.7,7.1,-1.1)],[.75,.66,.50,.30,.03],anillado=.06,tris=380);cuernos(s,pi_,[(.75,1.7,.8),(.95,2.4,1.1),(1.05,3.0,1.0)],[.34,.24,.02],nom='cuernecillos',tris=90)
    colmillos(s,pi_,.9,-2.0,1.0,.22,.1,True);colmillos(s,pi_,.7,-2.8,1.1,.24,.15);s.rostro(None,ojos='#a0f0ff',pest=False);u=ec(s)
    for k in(1,-1):s.luz(bola(cf(s,k,0,-.40),[.52*u,.40*u,.30*u],12,8),s.H,'#8ae8ff',1.)
    dedos_garra(s,pi2,1.3);garras_pie(s,pi2);q=s.hombros(.04)&(s.c.N[:,1]>.5);s.pelambre(q,170,(.05,.09),('#26331a','#64763c'),off=.045,baja=.5)
    B={'Torso_Main':(7,lambda V:(V[:,2]>.04)&(V[:,1]>s.cin+.02)&(V[:,1]<s.c.hombro-.28))};B.update({'Arm_Or_Foreleg_'+q_:(3,lambda V:V[:,2]>-.1) for q_ in'LR'});venas(s,'#5fd0ff',B,.0055,.9)
    s.pinturas=[(grietas(s,.085,.012,.9),'#1c1f22'),(lambda Q:np.clip((np.sin(Q[:,0]*11+2)*np.sin(Q[:,2]*13)*np.sin(Q[:,1]*9)+.15)*3,0,1)*np.clip((Q[:,1]-1.35)*3,0,1)*.5,'#4c5a34')]
    s.ve(True,True,(0,2.4),(s.cin-.05,9),(-1,s.c.cadera));s.fin(srgb('#7a848c'),.99,1.5,tris=5000,brillo=.1)
# ------------------------------------------------------------------ necrófago
def f_sorrel():
    def esc(b):b.orejas(2.6,(.90,.40,-.30)).mueve((0,-1.25,1.15),(.55,.60,.65),(0,.10,-.42)).mueve((0,-3.0,.9),(1.1,.7,.9),(0,-.10,.30)).mueve((1.5,-1.4,.3),(.7,.9,.9),(-.22,0,-.10)).mueve((.95,.85,.5),(.9,.4,.8),(0,-.05,.30)).mueve((0,-1.9,1.2),(1.,.5,.7),(0,.05,.28))
    ficha('sorrel',{**FLACO,'lowerarm':(1.55,1.),'wrist':(1.5,1.4),'head':(1.18,1.18),'clavicle':(1.25,1.)},SECO,2.12,'old_caucasian_male','ice',{**VIEJO,**ENJUTO,'x:mouth-open':.75,'ears/*-ear-shape-pointed':1.},marca=.9,esculpe=esc,luzpiel=.85)
    s=Sastre('sorrel');T=s.T;su=T('burda','#8a8468','#5a543e','#3c3826',esc=.10,hueco=.3);os=T('lana','#3c3a30','#24221a');cu=T('cuero','#3a2a1c');hu=T('hueso','#c8bc98','#7c6c4c');hi=T('hierro','#5c5c54','#3c3024');ma=T('madera','#4a3a28');so=T('burda','#6c5c3c')
    s.pantalon(os,s.rod-.18,.016,440);s.faldon(su,s.rod-.10,.13,9,.018,.026,rasga=.42,sobre=(s.pan,),tris=560,n=130);s.coraza(su,.022,ancho=.70,tris=460,y0=s.c.hombro-.24,escote=.18);soga_cinto(s,so);bt=tronco(s);s.tahali(su,-1,.055,bt)
    s.vendas(su,'Elbow_Joint_',.15,.80,8,160);s.vendas(su,t0=.30,t1=.9,vueltas=7,tris=170)
    cuentas(s,hu,13,.016,.16,1.5,.024,hu,3,30);s.craneo(s.cuelga(.8,-.08,.09),.050,hu,s.rig('Pelvis_Chassis'),tris=190)
    s.rostro('eyebrow010',('#3c382c','#8a846c'),ojos='#f0ffb0');s.tonos('#3a362a','#9a947c',40,ralo=.6,onda=8);s.melena((.20,.38),110,.045,.90,.2,caida=.8,fuera=.3,onda=.16,cae=.03,zc=.45);u=ec(s)
    for k in(1,-1):s.luz(bola(cf(s,k,0,-.36),[.46*u,.36*u,.26*u],12,8),s.H,'#d8ff8a',.9)
    dedos_garra(s,T('hueso','#5c5040','#2c241c'),2.1);garras_pie(s,T('hueso','#5c5040','#2c241c'))
    # pala de sepulturero y farol verde
    s.asta('R',ma,-.95,.78,.018);p,d,f,l=s.eje('R');L=[[p+d*(.74+.46*t)+f*w*x+l*(.030*np.cos(x*1.4)-.012) for x in np.linspace(-1,1,9)] for t in np.linspace(0,1,9) for w in[.115*np.interp(t,[0,.08,.6,.85,1],[.55,1,1,.7,.05])]];g=anillos(L,False);o=s.pieza('pala',g,hi,s.el('R'),200);modif(o,'SOLIDIFY',thickness=.012,offset=0);aplica(o);s.loft('R',[(.66,.024,.024),(.82,.026,.022),(.92,.004,.004)],hi,60);s.pieza('asidero',tubo([p-d*.95-f*.07,p-d*.95+f*.07],.017,7),ma,s.el('R'),40)
    s.farol('L',hi,'#90ff5a',1.1)
    s.pinturas=[(manchas(27,31,.35,.6),'#5c4038'),(lunares(s,.8,.6,.55),'#6a4c50'),(lunares(s,1.7,.72,.5),'#3c4430')];s.ve(True,True,(0,2.4),(s.cin-.05,9),(-1,s.rod));s.fin(srgb('#74806c'),.82,1.5,tris=5200,brillo=.25)
# ------------------------------------------------------------------ cocodrilo
def f_sobekar():
    ficha('sobekar',BESTIA,MACHO,2.14,'middleage_caucasian_male','brown',{**TORSO},marca=.6,luzpiel=.55)
    s=Sastre('sobekar');or_,az,ro,tur,li=EG(s);T=s.T;pl=T('escamas','#6c7a44','#3c4a28','#c4b886',esc=.075,rel=.9,rug=.72,hueco=.5,desgaste=.05);di=T('hueso','#ece4cc','#a89c7c');cu=T('cuero','#5a3420')
    egipcio(s,T('lana','#1c7c74','#0f4c48','#c89a3c'));bt=tronco(s);vi=lambda V:np.clip((-.22-V[:,1])*7,0,1);cabeza(s,'sobekar',pl,1.34,vi,'#ffd23c',True,3400,dz=-.01,fuerza=.8);P=s.P
    dientes(s,[(np.interp(z,[.5,1.6,2.4],[.52,.36,.26]),-.36,z,e) for z,e in zip(np.linspace(.55,2.45,11),(.7,.9,1.2,.8,1.,1.3,.9,.8,1.3,1.1,.9))],di,.22,.055,s.rig(s.H),-1,n=12);dientes(s,[(np.interp(z,[.4,1.5,2.2],[.50,.32,.20]),-.50,z,e) for z,e in zip(np.linspace(.62,2.18,9),(.7,1,.8,1.2,.9,.8,1.2,1.,.8))],di,.20,.05,s.rig(MAND),1,n=12);s.pieza('lengua',tubo([P(0,-.46,.4),P(0,-.44,1.1),P(0,-.47,1.75)],np.array([.30,.26,.12])*s.U,9,plano=.3,arr=(0,1,0)),T('goma','#a8505a','#702c34'),s.rig(MAND),90)
    collar(s,(or_,tur,or_,ro,or_),bt,.120,.040)
    # tocado: disco y plumas
    c0=P(0,.62,-.25);s.pieza('disco',une(bola(c0+[0,.17,0],[.085,.085,.020],20,12)),T('hierro','#d0702c','#8a3c14'),s.rig(s.H),200);s.pieza('plumas',une(*[hoja_(c0+[k*.035,.02,-.02],[k*.10,1,-.08],.36,.050,[0,0,1],.12) for k in(1,-1)]),tur,s.rig(s.H),120);s.pieza('base',tubo([P(.62*np.sin(a),.52+.05*np.cos(a),-.20+.62*np.cos(a)) for a in np.linspace(0,2*pi,28,endpoint=False)],.017,7,True),or_,s.rig(s.H),180)
    # espinazo y cola
    Q,R=cola(s,pl,[(0,0,0),(0,-.10,-.24),(0,-.42,-.52),(.05,-.70,-.80),(.18,-.80,-1.08),(.38,-.82,-1.26)],[.135,.125,.095,.068,.042,.008],760);G=[]
    for i in range(2,37,2):t=(Q[i+1]-Q[i-1]);t/=np.linalg.norm(t);n=np.cross(t,[1,0,0]);n=n if n[1]>0 or n[2]<0 else -n;n/=np.linalg.norm(n);[G.append(tubo([Q[i]+n*R[i]*.8+[k*R[i]*.42,0,0],Q[i]+n*(R[i]+.045)+[k*R[i]*.5,0,0]-t*.0],[.026,.002],5,arr=t)) for k in(1,-1)]
    s.pieza('crestas_c',une(*G),pl,s.rig('Pelvis_Chassis'),360);G=[]
    for y in np.linspace(s.cin+.10,s.c.hombro+.0,8):
        for k in(-1.6,-.55,.55,1.6):z=espalda(s,y,k*.05);G.append(tubo([[k*.05,y,z+.02],[k*.052,y+.012,z-.045]],[.030,.002],6,arr=(1,0,0)))
    s.pieza('crestas',une(*G),pl,s.rig('Torso_Main'),380)
    s.brazales(or_,tur,1.3,1.9,.016);s.grebas(or_,tur,.022)
    for q in'LR':s.aro(*s.c.brazo[q][:2],.62,'Arm_Or_Foreleg_'+q,'ar'+q,or_,.014,.013,160)
    ga=T('hueso','#2c281c');dedos_garra(s,ga,1.);garras_pie(s,ga);p,d,f,l=s.eje('R');m,h=hacha(p,d,f,1.10,.42);s.pieza('mango',m,T('madera','#3a2418'),s.el('R'),130);s.pieza('hoja',h,or_,s.el('R'),300,liso=False);s.loft('R',[(.92,.030,.030),(1.26,.032,.032),(1.30,.02,.02),(1.36,.001,.001)],tur,70)
    s.rostro(None,**LIMPIO);s.pinturas=[(ESC(105,.6),'#1c2410'),(lunares(s,.9,.5,.5),'#2c381c'),(panza_clara(s,.85),'#c0b484')];s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.c.cadera));s.fin(srgb('#5c6a38'),.92,1.7,tris=4800,brillo=.4,tapado=True)
# ------------------------------------------------------------------ horror abisal
def f_nerthul():
    ficha('nerthul',BESTIA,MACHO,2.16,'middleage_caucasian_male','ice',{**TORSO},marca=.4,luzpiel=.50)
    s=Sastre('nerthul');T=s.T;pl=T('cuero','#24606a','#12343c','#94aeb0',esc=.22,rel=.3,rug=.28,desgaste=.02);al=T('cuero','#2c6a4c','#16382a',esc=.05);al2=T('cuero','#4a8450','#24482c',esc=.05);cu=T('cuero','#2c2824');hi=T('hierro','#5c6458','#6a3c20');di=T('hueso','#dce8e4','#8ca49c');so=T('burda','#5c5c44');co=T('hueso','#b4a894','#6c6050')
    s.pantalon(T('burda','#28383c','#162024'),s.rod-.10,.018,440);hojas_falda(s,(al,al2),n=24,L=(.34,.52),an=.050);soga_cinto(s,so);bt=tronco(s);s.tahali(cu,1,.034,bt)
    vi=lambda V:np.clip((-.30-V[:,1])*6,0,1)*np.clip((V[:,2]+.1)*4,0,1);cabeza(s,'nerthul',pl,1.42,vi,'#58c8b4','r',2800,dz=-.02,fuerza=.40);P=s.P
    arc=lambda y,rx,rz,z0,n:[(rx*np.sin(a),y+.10*np.sin(a)**2,z0+rz*np.cos(a),e) for a,e in zip(np.linspace(.06,1.35,n),s.rg.uniform(.7,1.35,n))];dientes(s,arc(-.36,.70,.86,.10,8),di,.46,.05,s.rig(s.H),-1);dientes(s,arc(-.94,.72,1.05,.12,9),di,.62,.055,s.rig(MAND),1,dz=.1)
    s.pieza('boca',bola(P(0,-.66,.30),np.array([.62,.30,.60])*s.U,16,9),T('goma','#5c2c44','#2c1422'),s.rig(s.H),130)
    # señuelo
    q=[P(0,.95,.35),P(0,1.55,.62),P(0,2.05,1.15),P(0,2.05,1.72),P(0,1.72,1.98)];s.pieza('cana',tubo(q,np.array([.10,.065,.045,.035,.03])*s.U,7,arr=(1,0,0)),pl,s.rig(s.H),130);s.luz(bola(P(0,1.52,2.0),[.055,.062,.055],14,9),s.H,'#8ffff0',1.);s.luz(une(*[tubo([P(.12*np.sin(a),1.25,2.0+.12*np.cos(a)),P(.20*np.sin(a),.98,2.0+.20*np.cos(a))],[.007,.002],4,arr=(1,0,0)) for a in np.linspace(0,2*pi,5,endpoint=False)]),s.H,'#4ac8c0',.7)
    # aletas de cabeza y espalda
    G=[]
    for i,t in enumerate(np.linspace(.1,2.5,11)):b=np.array([0,.25+.78*np.sin(t),-.10+.95*np.cos(t)]);n=np.array([0,np.sin(t),np.cos(t)-.3]);G.append(hoja_(P(*b),n,.10+.05*np.sin(t),.035,[1,0,0],.10))
    s.pieza('cresta',une(*G),al,s.rig(s.H),260);G=[]
    for y in np.linspace(s.cin+.12,s.c.hombro,7):G.append(hoja_([0,y,espalda(s,y)+.02],[0,.45,-1],.19,.045,[1,0,0],.10))
    s.pieza('dorsal',une(*G),al,s.rig('Torso_Main'),220)
    for q_,k in(('L',1),('R',-1)):
        a,b,c=s.c.brazo[q_];ax=(c-b)/np.linalg.norm(c-b);e=np.array([k*.5,.1,-1.]);e-=ax*(e@ax);e/=np.linalg.norm(e);s.pieza('aletin'+q_,une(*[hoja_(b+(c-b)*t+e*.035,e-ax*.6,.17*(1-.4*t),.035,ax,.10) for t in(.12,.3,.48,.66)]),al,s.el(q_),130)
    # manchas luminosas
    rg=s.rg;V=s.V;N=s.c.N
    for hu,n,f in(('Torso_Main',16,(V[:,1]>s.cin+.08)&(np.abs(V[:,0])>.10)),('Arm_Or_Foreleg_L',9,V[:,1]>0),('Arm_Or_Foreleg_R',9,V[:,1]>0),('Elbow_Joint_L',7,s.tb<1.8),('Elbow_Joint_R',7,s.tb<1.8)):
        ix=np.where((s.c.dom[:len(V)]==n_(hu))&f)[0]
        if len(ix):s.luz(une(*[bola(V[i]+N[i]*.001,[r]*3,7,5) for i in rg.choice(ix,n) for r in[rg.uniform(.006,.013)]]),hu,'#5af0dc',.85)
    ix=rg.choice(np.where(s.hombros(.10)&(N[:,1]>.2))[0],16,False);s.pieza('balanos',une(*[tubo([V[i]-N[i]*.01,V[i]+N[i]*.02,V[i]+N[i]*.030,V[i]+N[i]*.018],np.array([.024,.017,.011,.003])*rg.uniform(.8,1.5),8) for i in ix]),co,s.c.pesa,460)
    # ancla
    s.asta('R',hi,-.55,.98,.020);p,d,f,l=s.eje('R');t=np.linspace(-1.15,1.15,17);s.pieza('ancla',une(tubo([p+d*(.62+.36*np.cos(a))+f*.34*np.sin(a) for a in t],np.interp(np.abs(t),[0,.8,1.15],[.034,.026,.018]),8,arr=l),*[hoja_(p+d*(.62+.36*np.cos(k*1.15))+f*.34*np.sin(k*1.15)+d*.06,-d+f*k*.35,.17,.060,l,.25) for k in(1,-1)],tubo([p-d*.38-f*.13,p-d*.38+f*.13],.016,7),tubo([p-d*.62+.055*(np.cos(a)*d+np.sin(a)*f) for a in np.linspace(0,2*pi,16,endpoint=False)],.012,6,True)),hi,s.el('R'),620)
    s.brazales(cu,hi,1.4,1.9,.012);ga=T('hueso','#14282c');dedos_garra(s,ga,1.3);garras_pie(s,ga);s.rostro(None,**LIMPIO)
    s.pinturas=[(lunares(s,1.,.45,.5),'#0c262e'),(panza_clara(s,.7),'#8ca8a8')];s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.rod));s.fin(srgb('#22606a'),.92,1.,tris=4600,brillo=.9,tapado=True)
# ------------------------------------------------------------------ yeti
def f_umgorr():
    def esc(b):orco(b.orejas(.6,(.95,.2,-.2),1.1),1.1);b.mueve((0,-1.25,1.),(.8,.6,.7),(0,.10,.0)).escala((0,-1.2,1.),(.9,.6,.8),(1.35,.9,1.)).mueve((0,-2.3,.9),(1.6,.7,1.),(0,.0,.45)).mueve((.95,.9,.5),(1.,.45,.8),(0,-.05,.25))
    ficha('umgorr',{**BESTIA,'head':(1.25,1.25)},PANZA,2.34,'old_caucasian_male','ice',{**TORSO,**ORCO,'x:mouth-open':.2},marca=.3,esculpe=esc,luzpiel=.95)
    s=Sastre('umgorr');T=s.T;pl=T('pelaje','#c4d0d8','#8a9aa8','#f0f6fa',esc=.085,rel=.6,mugre=.15);cu=T('cuero','#4a3a30','#2a201a');pi_=T('pelaje','#5c4a3c','#382c24');hu=T('hueso','#5c6470','#2c323c');mf=T('hueso','#e4dcc4','#a89c80');so=T('burda','#8a7c60');ma=T('madera','#4c3c30')
    c=s.c;pelo_cuerpo(s,pl,(s.tr&(s.y>s.cin-.10))|(s.br&(s.tb<1.82))|(c.pi&(s.y>s.pie+.03)),2700);s.faldon(cu,s.rod+.10,.12,7,.016,.040,rasga=.24,tris=460,sobre=());s.faldon(pi_,s.rod+.24,.13,6,.014,.056,rasga=.18,tris=320);soga_cinto(s,so)
    s.tonos('#8496a4','#f4faff',60);s.pelambre(s.hombros(.26),760,(.14,.27),('#90a2b0','#ffffff'));s.pelambre(s.br&(s.tb>.35)&(s.tb<1.82),420,(.10,.19),off=.02,baja=1.3);s.pelambre(s.tr&(s.V[:,2]>.05)&(s.y>s.cin+.06)&(s.y<s.c.hombro-.05),260,(.10,.16),off=.02,baja=1.2);s.pelambre(c.pi&(s.y<s.rod+.10)&(s.y>s.pie+.06),340,(.09,.15),off=.018,baja=1.2)
    s.rostro('eyebrow012',('#a8b8c4','#f0f8ff'),ojos='#b0f0ff');s.melena((.20,.34),200,.055,.97,.45,copa=130,caida=.4,fuera=.5,onda=.08,cae=.02,zc=.62);s.barba((.16,.30),190,.055,onda=.06,bigote=False)
    colmillos(s,mf,1.0,-2.75,1.5,.28,.15);cuernos(s,hu,[(1.7,1.9,-.3),(3.0,2.3,-.5),(4.3,3.0,-.2),(4.8,4.6,.3),(4.3,6.2,.5)],[.95,.88,.68,.40,.03],anillado=.06,tris=480)
    for i,h in enumerate((-.7,.7)):s.craneo(s.cuelga(h,-.06,.12),.050,mf,s.rig('Pelvis_Chassis'),tris=170)
    # maza de hielo
    s.loft('R',[(-.22,.030,.030),(.1,.028,.028),(.55,.040,.040),(.78,.060,.055),(.84,.03,.03)],ma,180);p,d,f,l=s.eje('R');rg=s.rg;L_=[(p+d*.66,d,.62,.115)]
    for a in np.linspace(0,2*pi,6,endpoint=False):n=np.cos(a)*f+np.sin(a)*l;L_+=[(p+d*rg.uniform(.70,.78),d*.75+n,rg.uniform(.30,.42),.070),(p+d*rg.uniform(.86,.96),d*.9+n,rg.uniform(.24,.32),.055)]
    s.cristal(L_,'Elbow_Joint_R','#9adcf8',.30);s.pieza('atado',une(*[tubo([p+d*(.56+.022*i)+(.052+.002*i)*(np.cos(a_)*f+np.sin(a_)*l) for a_ in np.linspace(0,2*pi,12,endpoint=False)],.012,5,True,arr=d) for i in range(6)]),so,s.el('R'),220)
    a,b=c.brazo['L'][:2];ax=(b-a)/np.linalg.norm(b-a);s.cristal([(a+ax*(.08*j-.06)+np.array([0,s.RB['L']+.04,.05*z]),[.2+.3*j,1.,.4*z-.2],rg.uniform(.14,.26),.024) for j in range(3) for z in(-1,1)],'Arm_Or_Foreleg_L','#a8e4ff',.35)
    ga=T('hueso','#2c343e');dedos_garra(s,ga,1.1);garras_pie(s,ga);s.pinturas=[(manchas(31,27,.5,.5),'#34465c')];s.ve(True,True,(1.6,2.4),(s.cin-.05,s.cin-.04),(-1,s.pie+.10));s.fin(srgb('#7488a4'),.88,1.2,tris=4400,brillo=.25)
# ------------------------------------------------------------------ sapo
def f_glopp():
    ficha('glopp',{**GORDO,'neck':(.7,1.2)},PANZA,2.0,'middleage_caucasian_male','brown',{**TORSO},marca=.1,emp={'L':ESCUDO,'R':[-.12,.35,.93]},luzpiel=.62)
    s=Sastre('glopp');T=s.T;pl=T('cuero','#5c8c34','#34601c','#d0c890',esc=.22,rel=.35,rug=.32,desgaste=.03);v1=T('cuero','#4c6c28','#2c4218',esc=.05);v2=T('cuero','#70883a','#465a20',esc=.05);cu=T('cuero','#4c3820');so=T('burda','#8a7a4c');br=T('hierro','#8c8a4c','#4c5a34');hu=T('hueso','#d4caa8','#8c7e5c');ma=T('madera','#4a3420')
    s.pantalon(T('burda','#5c5034','#3c3420'),hasta=s.c.cadera-.18,tris=160);hojas_falda(s,(v1,v2),n=24,L=(.32,.46),an=.062);soga_cinto(s,so);bt=tronco(s);s.tahali(cu,1,.034,bt)
    vi=lambda V:np.clip((-.38-V[:,1])*8,0,1)*np.clip((V[:,2]+.3)*4,0,1);cabeza(s,'glopp',pl,1.44,vi,'#ffd040','r',2800,dz=-.01,fuerza=.45);P=s.P
    s.pieza('boca',bola(P(0,-.50,.45),np.array([.92,.16,.62])*s.U,18,8),T('goma','#7c2c3c','#441620'),s.rig(s.H),140);s.pieza('lengua',tubo([P(.1,-.52,.8),P(.14,-.52,1.18),P(.20,-.80,1.36),P(.24,-1.25,1.34),P(.25,-1.55,1.38)],np.array([.24,.25,.22,.20,.13])*s.U,10,plano=.30,arr=(0,0,1)),T('goma','#c84c60','#8c2c40',rug=.3),s.rig(MAND),170)
    setas(s,[(P(.30,.60,-.10),.09),(P(-.18,.62,-.25),.06),(P(-.42,.55,.0),.045)],s.rig(s.H),hu,T('goma','#b0341c','#7c2010'),1.15);V=s.V;N=s.c.N;rg=s.rg
    ix=rg.choice(np.where(s.hombros(.16)&(N[:,2]<.4))[0],26,False);s.pieza('verrugas',une(*[bola(V[i],[rg.uniform(.010,.022)]*3,7,5) for i in ix]),pl,s.c.pesa,520)
    cuentas(s,hu,17,.020,.20,1.7,.03,T('laca','#a03a24'),4,40);s.brazales(cu,None,1.45,1.9,.012);lanza(s,ma,hu,-.92,.92,.36,.060);p,d,f,l=s.eje('R');s.pieza('flecos',une(*[hoja_(p+d*.86+n*.02,-d+n*.35,.16,.022,n,.12) for a in np.linspace(0,2*pi,8,endpoint=False) for n in[np.cos(a)*f+np.sin(a)*l]]),v2,s.el('R'),180)
    s.redondo(T('madera','#6c7c34','#46541e','#8c8a4c'),br,.40,lambda x,y:((np.abs(np.sin(4*np.arctan2(y,x)))<.10)&(np.hypot(x,y)>.25))*1.);s.umbo(br,.10)
    for i,h in enumerate((-.8,.8)):p=s.cuelga(h,-.03,.11);s.pieza('odre%d'%i,une(bola(p+[0,-.09,.01],[.055,.070,.045],14,9),tubo([p+[0,-.03,.01],p+[0,.0,.01]],[.020,.024],8,arr=(1,0,0))),cu,s.rig('Pelvis_Chassis'),150)
    s.rostro(None,**LIMPIO);s.pinturas=[(lunares(s,.9,.12,.9),'#1e4010'),(panza_clara(s,.9,1.0),'#d0c890')];ga=T('hueso','#3c4424');garras_pie(s,ga);s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.c.cadera));s.fin(srgb('#588a30'),.92,.9,tris=5000,brillo=.8,tapado=True)
# ------------------------------------------------------------------ rata
def f_skrit():
    ficha('skrit',{**FLACO,'lowerarm':(1.3,1.),'wrist':(1.35,1.3),'clavicle':(1.2,1.)},HOMBRE,1.98,'old_caucasian_male','brown',{**TORSO},marca=.5,luzpiel=.6)
    s=Sastre('skrit');T=s.T;pl=T('pelaje','#6c5a4a','#44362c','#b8908a',esc=.075,rel=.55);ve=T('lana','#46542c','#28321a','#6c5c3c');cu=T('cuero','#4c3220','#2a1a10');li=T('burda','#5c5440','#3c3628');ro=T('goma','#c08c84','#8c5c58',rug=.6);hi=T('hierro','#8c9088','#5c5c48');di=T('hueso','#dcc070','#9a7c3c');vi_=T('laca','#5c7c58','#3c5440',rug=.15);br=T('hierro','#8c7038','#54401c')
    c=s.c;s.pantalon(li,s.rod-.22,.018,460);pelo_cuerpo(s,pl,s.br&(s.tb<1.80)|s.tr&(s.y>s.cin-.05),1400);s.coraza(ve,.034,ancho=.92,tris=620,escote=.16,y0=s.cin-.08);s.faldon(ve,s.rod+.02,.12,7,.018,.03,rasga=.28,angs=(.35,2*pi-.35),tris=460,n=100);bt=s.sup();s.cinto(cu,br,.075,.050);s.tahali(cu,1,.038,bt)
    vm=lambda V:np.clip((V[:,2]-1.35)*5,0,1)+np.clip((V[:,1]-.62)*6,0,1)*np.clip((V[:,2]+.12)*30,0,1)*(np.abs(V[:,0])>.42);cabeza(s,'skrit',pl,1.42,vm,'#ffb030',True,2800,fuerza=.9);P=s.P
    s.pieza('trufa',bola(P(0,-.27,1.84),np.array([.095,.08,.07])*s.U,10,7),ro,s.rig(s.H),60);s.pieza('incisivos',une(*[tubo([P(k*.045,-.40,1.60),P(k*.045,-.58,1.64),P(k*.042,-.78,1.58)],np.array([.052,.048,.018])*s.U,6,arr=(0,0,1),plano=.6) for k in(1,-1)]),di,s.rig(s.H),60)
    G=[]
    for k in(1,-1):
        for i in range(9):a=s.rg.uniform(-.5,.5);b=P(k*.17,-.26+.05*a,1.38+.02*i);G.append(tubo([b,b+np.array([k*.5,.25*a,.12])*s.U,b+np.array([k*1.05,.55*a-.12,.0])*s.U],np.array([.016,.011,.002])*s.U,3))
    s.pieza('bigotes',une(*G),T('hueso','#cfc4b4'),s.rig(s.H),900)
    # capucha caída sobre los hombros
    s.pieza('cogulla',une(tubo([np.array([.150*np.sin(a),c.cuello-.015+.030*np.cos(a*1.)*-1,c.J('neck01')[2]-.01+.145*np.cos(a)]) for a in np.linspace(0,2*pi,36,endpoint=False)],.046,9,True)),ve,s.c.pesa,360);s.tonos('#2c221a','#8c7860',50);s.pelambre(s.hombros(.05),160,(.06,.11),off=.05);s.pelambre(s.br&(s.tb>1.05)&(s.tb<1.8),220,(.05,.09),off=.016,baja=1.2)
    Q,R=cola(s,ro,[(0,0,0),(0,-.14,-.16),(-.03,-.48,-.28),(-.12,-.80,-.50),(-.34,-.90,-.78),(-.62,-.88,-.92),(-.86,-.74,-.88)],[.034,.032,.028,.024,.018,.012,.003],620,anillado=.05)
    # frascos al cinto y en la bandolera
    for i,(h,co) in enumerate(((-1.05,'#a8ff3a'),(-.65,'#5ae0a0'),(.62,'#c8ff50'),(1.0,'#a8ff3a'))):p=s.cuelga(h,-.02,.095);s.luz(bola(p+[0,-.085,.01],[.034,.040,.034],10,7),'Pelvis_Chassis',co,.6);s.pieza('frasco%d'%i,une(tubo([p+[0,-.050,.01],p+[0,-.015,.01],p+[0,-.008,.01]],[.016,.013,.019],8,arr=(1,0,0)),tubo([p+[0,-.008,.01],p+[0,.012,.01]],[.012,.014],7,arr=(1,0,0))),vi_,s.rig('Pelvis_Chassis'),70)
    # mochila de alquimista
    y=s.c.hombro-.20;z=espalda(s,y)-.03;s.pieza('mochila',une(bola([0,y,z-.10],[.15,.19,.11],20,12)),cu,s.rig('Torso_Main'),300,1.4);s.pieza('manta',tubo([[x,y+.20,z-.08] for x in np.linspace(-.17,.17,8)],.052,10,arr=(0,1,0)),ve,s.rig('Torso_Main'),130)
    for k,h_ in((-1,.34),(1,.26)):b=np.array([k*.165,y-.13,z-.10]);s.luz(bola(b+[0,h_*.35,0],[.040,.056,.040],10,7),'Torso_Main','#a8ff3a',.6);s.pieza('redoma%d'%k,tubo([b+[0,h_*.35+.045,0],b+[0,h_*.35+.09,0],b+[0,h_*.35+.10,0]],[.016,.014,.021],8,arr=(1,0,0)),vi_,s.rig('Torso_Main'),50)
    # dos dagas envenenadas
    for q in'LR':
        p,d,f,l=s.eje(q);t=np.linspace(0,1,14);s.pieza('daga'+q,tubo([p+d*(.09+.46*x)-f*.07*np.sin(pi*x*.8)*x for x in t],np.interp(t,[0,.1,.6,1],[.024,.036,.030,.002]),6,plano=.18,arr=l),hi,s.el(q),130);s.luz(tubo([p+d*(.14+.40*x)-f*(.07*np.sin(pi*x*.8)*x-.026*(1-x*.8)) for x in t[::2]],[.007]*6+[.002],5),'Elbow_Joint_'+q,'#a8ff3a',.9);s.pieza('puno'+q,une(tubo([p-d*.10,p+d*.08],.017,7,arr=f),tubo([p+d*.09-f*.06,p+d*.09+f*.06],[.014,.014],6,arr=l)),cu,s.el(q),70)
    s.vendas(li,'Elbow_Joint_',.45,.9,6,120);ga=T('hueso','#4c3c30');dedos_garra(s,ga,1.2);garras_pie(s,ga);s.rostro(None,**LIMPIO);s.pinturas=[(manchas(33,29,.6,.4),'#6c4440')];s.ve(False,True,(1.6,2.4),(s.cin-.05,s.cin-.04),(-1,s.rod));s.fin(srgb('#b08078'),.85,1.3,tris=3000,brillo=.25,tapado=True)
# ------------------------------------------------------------------ wendigo
def f_hollow():
    ficha('hollow',{**FLACO,'upperarm':(1.4,.95),'lowerarm':(1.6,1.),'upperleg':(1.1,.9),'lowerleg':(1.15,.9),'wrist':(1.6,1.5),'clavicle':(1.4,1.1),'spine01':(1.25,1.05,1.1)},SECO,2.36,'old_caucasian_male','brown',{},marca=1.,luzpiel=.35)
    s=Sastre('hollow');T=s.T;hu=T('hueso','#cfc4a4','#80704c',mugre=.7,rel=.5);as_=T('madera','#6a5440','#3c2e22');pl=T('pelaje','#2c241e','#16110e','#4c3e32',esc=.085);cu=T('cuero','#3c2a1e','#1e140e');so=T('burda','#6c5838');di=T('hueso','#e0d8bc','#9c8c64');ga=T('hueso','#1c1614','#0c0a08')
    c=s.c;s.pantalon(pl,s.pie+.0,.018,520,0);s.faldon(cu,s.rod-.06,.11,7,.016,.028,rasga=.40,sobre=(s.pan,),tris=480,n=120);s.faldon(pl,s.rod+.22,.12,6,.014,.044,rasga=.30,tris=320);soga_cinto(s,so);pezunas(s,ga)
    cabeza(s,'hollow',hu,1.36,None,'#ff3a1a',False,3000,fuerza=1.);P=s.P;s.pieza('cuencas',une(*[bola(P(k*.40,.10,.50),np.array([.155,.135,.12])*s.U,12,8) for k in(1,-1)]),T('laca','#0c0808','#050303',rug=.9),s.rig(s.H),160)
    dientes(s,[(np.interp(z,[.8,1.7],[.25,.13]),-.42-.10*(z-.8),z,e) for z,e in zip(np.linspace(.80,1.66,8),(.6,.7,.7,.8,.7,1.8,1.,.9))],di,.15,.045,s.rig(s.H),-1,n=12);dientes(s,[(np.interp(z,[.7,1.4],[.28,.12]),-.46-.18*(z-.7),z,e) for z,e in zip(np.linspace(.74,1.40,7),(.6,.7,.7,.8,1.6,1.,.8))],di,.15,.042,s.rig(MAND),1,n=12)
    # astas
    Q=par_tubo(s,'astas',[(.42,.62,-.25),(.70,1.10,-.42),(1.15,1.75,-.60),(1.45,2.6,-.50),(1.35,3.5,-.15),(1.05,4.2,.15)],[.15,.135,.115,.095,.065,.012],as_,s.rig(s.H),420,9,.03);G=[]
    for i,d,L in((7,(-.1,.8,.9),.75),(12,(.9,.6,.1),1.05),(17,(-.4,.9,.6),.90),(20,(.9,.8,-.1),.85),(24,(.1,.6,.9),.55)):
        d=np.array(d,float);d/=np.linalg.norm(d)
        for k in(1,-1):b=Q[i];G.append(tubo([P(k*x,y,z) for x,y,z in(b,b+d*L*.5+[0,.05,0],b+d*L+[0,.22*L,0])],np.array([.085,.060,.008])*s.U,7,arr=(0,0,1)))
    s.pieza('puntas',une(*G),as_,s.rig(s.H),420)
    pelliza(s,pl,.24);s.tonos('#0e0a08','#4a3c30',60);s.pelambre(s.hombros(.24),820,(.15,.30),('#0e0a08','#54463a'));s.pelambre(s.br&(s.tb>.2)&(s.tb<1.2),240,(.08,.15),off=.01,baja=1.3);s.pelambre(c.pi&(s.y<s.rod+.02)&(s.y>s.pie+.03),260,(.08,.14),off=.022,baja=1.1)
    # costillas marcadas y collar de colmillos
    bt=tronco(s);G=[]
    for j,y in enumerate(np.linspace(s.cin+.16,s.c.hombro-.20,6)):
        for k in(1,-1):
            L=[]
            for h in np.linspace(.22,1.75,14):r=c.b.ray_cast(Vector((2*np.sin(h)*k,y+.06*(h-.2)-.0*j,2*np.cos(h))),Vector((-np.sin(h)*k,0,-np.cos(h))));L.append(np.array(r[0])) if r[0] is not None and abs(r[0][0])<s.hx*1.25 else None
            if len(L)>5:G.append(tubo(L,.0115*np.sin(np.linspace(.5,pi-.4,len(L))),6))
    s.pieza('costillas',une(*G),T('cuero','#4c3c32','#2c2220',esc=.2),s.c.pesa,700)
    L=cuentas(s,so,13,.010,.26,1.4,.05,None,3,20);s.pieza('colmillitos',une(*[tubo([p,p+[0,-.075-.02*(i%2),.012]],[.017,.001],6,arr=(0,0,1)) for i,p in enumerate(L)]),di,s.c.pesa,220)
    dedos_garra(s,ga,2.6);s.vendas(cu,'Elbow_Joint_',.55,.9,5,100);s.rostro(None,**LIMPIO)
    ma_=lambda Q:np.clip((s.tb[:len(Q)]-1.45)*2.2,0,1)*s.br[:len(Q)]*.8 if len(Q)==len(s.tb) else np.zeros(len(Q))
    s.pinturas=[(manchas(33,29,.4,.5),'#1c1410'),(ma_,'#4c100c')];s.ve(False,True,(0,2.4),(s.cin-.05,9));s.fin(srgb('#5c4c40'),.90,1.6,tris=4600,brillo=.2,tapado=True)
# ------------------------------------------------------------------ demonio de las brasas
def f_azgaroth():
    def esc(b):orco(b.orejas(2.0,(.88,.5,-.3)),.95);b.mueve((.95,.85,.5),(.9,.4,.8),(0,-.05,.35)).mueve((0,-3.8,.9),(.7,.6,.8),(0,-.30,.35)).mueve((1.45,-1.2,.3),(.7,.7,.9),(.15,.12,.22)).mueve((0,-1.2,1.),(.7,.5,.7),(0,.1,.0))
    ficha('azgaroth',BESTIA,MACHO,2.40,'middleage_caucasian_male','brown',{**TORSO,**ORCO,**ENJUTO,'x:mouth-open':.35,'ears/*-ear-shape-pointed':1.},marca=1.,esculpe=esc,luzpiel=.62)
    s=Sastre('azgaroth');T=s.T;ne=T('hierro','#2c2a2e','#141316');or_=T('hierro','#b07c30','#6c4414');cu=T('cuero','#2a1814','#140b09');ro=T('lana','#5c100c','#2c0806','#b07c30');hu=T('hueso','#2c221e','#100c0a');di=T('hueso','#dccfae','#8c7850');me=T('cuero','#6c1a12','#380c08',esc=.2);pz=T('hueso','#1a1412','#0a0807')
    s.pantalon(cu,s.pie+.0,.020,540,0);pezunas(s,pz);bt=tronco(s);s.faldon(ro,s.rod-.16,.12,9,.018,.028,rasga=.24,sobre=(s.pan,),tris=580);s.tiras(cu,ne,14,.34,.034);s.cinto(ne,or_,.13,.054);s.craneo(s.cuelga(0,.02,.11),.070,di,s.rig('Pelvis_Chassis'),tris=240)
    s.hombreras(ne,or_,4,'LR',1.16,tris=760);picos(s,ne,'LR',1.28,3,.24);s.brazales(ne,or_,1.2,1.9,.018);s.grebas(ne,or_,.030);[s.tahali(cu,k,.036,bt) for k in(1,-1)]
    s.alas(hu,me,1.32);Q,R=cola(s,T('cuero','#6c1c12','#380d08',esc=.2),[(0,0,0),(0,-.12,-.22),(-.06,-.52,-.46),(-.20,-.84,-.72),(-.40,-.80,-1.0),(-.46,-.58,-1.12)],[.070,.058,.042,.032,.024,.014],480);d=Q[-1]-Q[-4];s.pieza('punta',hoja_(Q[-1]-d*.2,d,.20,.070,[1,0,0],.22),pz,s.rig('Pelvis_Chassis'),70)
    cuernos(s,hu,[(1.5,1.9,.1),(2.9,2.7,.2),(4.1,4.2,.0),(4.4,6.2,-.3),(3.6,8.0,.2),(2.7,9.0,.6)],[1.0,.92,.76,.52,.26,.03],anillado=.06,tris=560);cuernos(s,hu,[(.75,1.8,.7),(.95,2.7,1.0),(1.15,3.5,.8)],[.32,.22,.02],nom='cuernecillos',tris=90)
    s.rostro(None,ojos='#ffd060',pest=False);u=ec(s);colmillos(s,di,.95,-2.75,1.4,.27,.2);colmillos(s,di,.65,-2.0,.9,.20,.05,True)
    for k in(1,-1):s.luz(bola(cf(s,k,0,-.38),[.50*u,.36*u,.28*u],12,8),s.H,'#ffd040',1.)
    # corona de fuego
    rg=s.rg;o=np.array([0,s.oj[1],s.oj[2]])
    for co,n,L,r_ in(('#ff5a10',11,(.12,.22),.028),('#ffc040',8,(.08,.14),.020)):
        G=[]
        for i in range(n):h=rg.uniform(0,2*pi);b=s.domo(rg.uniform(.45,1.1),h,1.0,s.cy,-.012);l=rg.uniform(*L);w=rg.normal(0,.025,3);G.append(tubo([b,b+[w[0],l*.35,w[2]-.01],b+[-w[0],l*.7,w[2]-.03],b+[w[0]*.8,l,-.05]],[r_*.8,r_,r_*.6,.001],6,arr=(1,0,0)))
        s.luz(une(*G),s.H,co,1.)
    B={'Torso_Main':(12,lambda V:(V[:,1]>s.cin+.02)&(V[:,1]<s.c.hombro+.02))};B.update({'Arm_Or_Foreleg_'+q:(4,lambda V:V[:,1]>0) for q in'LR'});B.update({'Elbow_Joint_'+q:(2,lambda V:s.tb<1.2) for q in'LR'});venas(s,'#ff6a14',B,.0075,1.,8)
    # mandoble de obsidiana con filo fundido
    p,d,f,l=s.eje('R');t=np.linspace(0,1,20);w=np.interp(t,[0,.08,.55,.85,1],[.060,.075,.085,.070,.004]);s.pieza('hoja',tubo([p+d*(.16+1.18*x) for x in t],w,8,plano=.17,arr=l),ne,s.el('R'),260)
    for k in(1,-1):s.luz(tubo([p+d*(.18+1.15*x)+f*k*(a+.002) for x,a in zip(t[:-1],w[:-1])],np.interp(t[:-1],[0,.9,1],[.010,.012,.003]),5),'Elbow_Joint_R','#ff7a1c',1.);s.luz(tubo([p+d*(.24+.90*x)+l*k*.0155+f*.012*np.sin(x*22) for x in t[::1]],[.0065]*19+[.001],5),'Elbow_Joint_R','#ffb040',1.)
    s.pieza('guarda',une(*[tubo([p+d*.14,p+d*.15+f*k*.10,p+d*.24+f*k*.19],[.030,.024,.002],8,arr=l) for k in(1,-1)],bola(p-d*.20,[.036]*3,10,7)),or_,s.el('R'),200);s.pieza('puno',tubo([p-d*.18,p+d*.13],.021,8,arr=f),cu,s.el('R'),50)
    dedos_garra(s,pz,1.3);s.pinturas=[(grietas(s,.10,.012,.8),'#1c0604'),(manchas(31,27,.4,.55),'#280806')];s.ve(True,True,(0,2.4),(s.cin-.05,9));s.fin(srgb('#7c1e14'),.90,1.5,tris=5200,brillo=.45)
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
