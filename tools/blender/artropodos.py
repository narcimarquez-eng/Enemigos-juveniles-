# Siete de quitina: tejedora, araña, escorpión, cangrejo, hormiga, avispa y ciempiés. Cada tramo es una pieza dura atada a su hueso.
from fabulas import *
import fiera as fi
from fiera import _malla as _malla_,_caja as _caja_
from bestias import _iris
from pelos import _hex
def bicho(id,U,sube=0.,pasa=0.):
    s=Fiera(id);s.U=U;s.O=s.J[HD]+[0,sube,pasa];s.RG=np.eye(3);s.P=lambda x,y,z:s.O+np.array([x,y,z],float)*s.U;s.ojos=[];s.yc=s.J[TM][1];fi.YK[0]=-9;return s
def trozo(s,nom,h,L,mat,tris,paso=.010,rel=None,pat=None,pat2=None,luz=None,esc=1.):
    V,F=_malla_(L,paso,rel);o=s.pieza(nom,(V,F.tolist(),_caja_(V,F)),mat,s.rig(h),tris,esc);nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);nn=a2(nn.reshape(-1,3))
    for f,n in((pat,'borde'),(pat2,'borde2'),(luz,'luz')):
        if f:bordea(o,np.clip(f(V,nn),0,1),n)
    if luz:LUZ.append(1)
    return V,nn
from sastre import LUZ,a2
def quit(s,a,b,c=None,**k):return s.T('hueso',a,b,c,**{**dict(esc=.12,rel=.35,rug=.28,desgaste=.05,mugre=.12),**k})
def perfil(P,R,n=14):
    Q=corta(P,n);return Q,np.interp(np.linspace(0,1,n),np.linspace(0,1,len(R)),R)
def pata(s,i,q,hb,hk,a,k,f,r,mat,matb,arco=.05,puas=None,n=9,tris=(110,190),dobla=(0,0,0),pie=.10):
    """Una pata: del cuerpo a la rodilla con el primer hueso y de la rodilla al suelo con el segundo."""
    sg=1 if q=='L' else -1;a,k,f=(np.array(x,float)*[sg,1,1] for x in(a,k,f));m=(a+k)/2+[0,arco,0];Q,R=perfil([a,m,k],[.80,1.12,1.18,1.0,.78],12);g1=[tubo(Q,R*r,n,arr=(0,0,1)),bola(a,[r*1.25]*3,9,6)];b=k+(f-k)*.52+np.array(dobla)*[sg,1,1]+[sg*.03,.03,0];Q2,R2=perfil([k,b,f],[.86,1.12,.98,.72,.50,.60,.46,.34,.06],16);g2=[tubo(Q2,R2*r,n,arr=(0,0,1)),bola(k,[r*1.02]*3,9,6)]
    s.pieza('fem%s%d'%(hb+q,i),une(*g1),mat,s.rig(hb+q),tris[0]);s.pieza('tib%s%d'%(hk+q,i),une(*g2),matb,s.rig(hk+q),tris[1])
    if puas:
        G=[]
        for j in range(2,13):
            for e in(1,-1):d=np.array([e*.5,.25,e*.8]);t=Q2[j];G.append(tubo([t,t+d/np.linalg.norm(d)*(R2[j]*r+puas[1])-[0,puas[1]*.4,0]],[r*.20,.0008],4,arr=(.3,1,.1)))
        s.pieza('pua%s%d'%(hk+q,i),une(*G),puas[0],s.rig(hk+q),8*len(G))
    return Q,Q2
def patas(s,L,r,mat,matb,**k):
    """L: (hueso base, hueso rodilla, cuerpo, rodilla, pie)"""
    o=[]
    for i,(hb,hk,a,kn,f) in enumerate(L):
        for q in'LR':o.append((hb+q,hk+q,*pata(s,i,q,hb,hk,a,kn,f,r,mat,matb,**k)))
    return o
def ojos_(s,L,color,f=1.):
    for x,y,z,r in L:
        for k in((1,-1) if abs(x)>1e-6 else (1,)):s.luz(bola(s.P(x*k,y,z),[r*s.U]*3,12,8),HD,color,f)
def antena(s,h,pts,R,mat,tris=110):
    for k in(1,-1):Q,r=perfil([np.array(p)*[k,1,1] for p in pts],R,22);s.pieza('ant%d%s'%(k,len(s.pr)),tubo(Q,r*(1+.14*(np.arange(22)%2)),6,arr=(0,0,1)),mat,s.rig(h),tris)
def pinza(s,h,base,dir_,arr,L,w,mat,matd,lado=1,dientes_=5,tris=420):
    """Pinza: palma hinchada, dedo fijo y dedo móvil con dientes; arr = eje de apertura."""
    d=np.array(dir_,float);d/=np.linalg.norm(d);u=np.array(arr,float);u-=d*(u@d);u/=np.linalg.norm(u);b=np.array(base,float);X=lambda t,e:tuple(b+d*L*t+u*w*e)
    V,n=trozo(s,'palma'+str(len(s.pr)),h,[C_(X(.0,0),X(.30,.10),w*.45,w*.95,w*.4),E_(X(.34,.0),(w*.98,)*3,w*.3),*curva([X(.42,-.45),X(.70,-.72),X(.98,-.30)],[w*.52,w*.38,w*.07],8,w*.2)],mat,tris,.0095);Q=corta([X(.42,.55),X(.62,1.02),X(.84,.80),X(1.0,.12)],12);s.pieza('dedo'+str(len(s.pr)),tubo(Q,np.interp(np.linspace(0,1,12),[0,.4,1],[w*.36,w*.32,w*.04]),10,arr=np.cross(d,u)),mat,s.rig(h),tris//3);G=[]
    for t in np.linspace(.52,.88,dientes_):G+=[bola(X(t,.62-.35*max(0,t-.7)),[w*.13]*3,7,5),bola(X(t,-.36),[w*.13]*3,7,5)]
    s.pieza('dient'+str(len(s.pr)),une(*G),matd,s.rig(h),30*len(G));return X
# ------------------------------------------------------------------ araña del osario
def f_velkara():
    s=bicho('velkara',.15);T=s.T;q1=quit(s,'#2c1c18','#120a08','#6c4c38',esc=.09,rel=.6,rug=.45);q2=quit(s,'#3c2820','#1c100c','#8c6c50',rug=.45);pe=T('pelaje','#33231c','#1a100c','#9c7c58',esc=.10,rel=.9,mugre=0,borde2='#c8b48c');Vc,Nc=trozo(s,'cefalo',TM,[E_((0,.80,.12),(.21,.115,.24),.06),E_((0,.86,.24),(.12,.09,.12),.06),C_((0,.78,-.12),(0,.80,-.24),.07,.06,.05)],pe,900,pat=lambda V,N:np.clip(np.sin(np.arctan2(V[:,0],V[:,2]-.06)*9)*2-1.2,0,1)*(N[:,1]>.2));Vh,Nh=trozo(s,'cabeza',HD,[E_((0,.815,.38),(.135,.105,.12),.05),E_((.06,.74,.46),(.065,.095,.07),.04,1)],pe,700,.007)
    ab=[E_((0,.92,-.78),(.36,.335,.46),.08),E_((0,.84,-1.18),(.12,.12,.14),.10),C_((.05,.80,-1.28),(.08,.80,-1.38),.030,.012,.03,(1,1,1),1)];ca=lambda V,N:np.clip(1.5-np.abs(np.hypot(V[:,0]/.75,(V[:,2]+.70)/1.0)-.17)/.030,0,1)*(N[:,1]>.35)+np.exp(-((np.abs(V[:,0])-.055)**2+(V[:,2]+.63)**2)/.0011)*(N[:,1]>.4)+(np.abs(np.sin(V[:,0]*70))>.6)*np.exp(-((V[:,2]+.90)/.045)**2)*(np.abs(V[:,0])<.10)*(N[:,1]>.4);Va,Na=trozo(s,'abdomen',TA,ab,pe,1500,.012,pat2=lambda V,N:ca(V,N)*.95,pat=lambda V,N:np.clip(ruido(V,2.)-.4,0,1)*.5)
    for x,y,z,r in((.030,.90,.475,.022),(.080,.885,.455,.018),(.045,.93,.44,.014),(.105,.915,.405,.014)):
        for k in(1,-1):s.luz(bola([x*k,y,z],[r]*3,12,8),HD,'#ff2414',.95)
    for k in(1,-1):s.pieza('quelic%d'%k,tubo([[k*.055,.76,.46],[k*.070,.72,.55],[k*.068,.64,.58]],[.055,.060,.042],10,arr=(1,0,0)),pe,s.rig(MAND),130);s.pieza('colm%d'%k,tubo([[k*.068,.655,.585],[k*.074,.58,.60],[k*.055,.50,.555]],[.030,.022,.002],9,arr=(1,0,0)),quit(s,'#140c0a','#060404',rug=.15),s.rig(MAND),110);s.pieza('palpo%d'%k,tubo([[k*.12,.75,.42],[k*.20,.78,.58],[k*.19,.62,.72],[k*.15,.55,.74]],[.034,.034,.028,.020],8,arr=(1,0,0)),pe,s.rig(MAND),130);s.pieza('gota%d'%k,bola([k*.054,.485,.553],[.010,.017,.010],7,5),T('goma','#9cdc3c','#5c8c1c',rug=.1),s.rig(MAND),40)
    hu=T('hueso','#dccfac','#9c8a60',esc=.05);PT=patas(s,[(AR,EL,(.15,.79,.26),(.52,1.20,.68),(.95,.02,1.18)),(AR,EL,(.18,.79,.15),(.64,1.24,.42),(1.19,.02,.48)),(LE,KN,(.18,.79,.04),(.64,1.24,-.30),(1.21,.02,-.42)),(LE,KN,(.15,.79,-.06),(.55,1.20,-.60),(1.05,.02,-1.12))],.048,pe,pe,puas=(q1,.030))
    s.tonos('#1c120e','#8c6c4c',80,ralo=.5);s.manto(lambda V,N:N[:,1]>-.6,620,(.07,.13),None,.030,.55,'m',sobre=(Va,Na,TA),baja=.2);s.manto(lambda V,N:N[:,1]>.0,260,(.05,.10),None,.026,.6,'m',sobre=(Vc,Nc,TM))
    for hb,hk,Q,Q2 in PT:
        for h,L_ in((hb,Q),(hk,Q2[:11])):
            w=s.rig(h)(np.zeros((1,3)))[0]
            for i in range(len(L_)-1):
                for _ in range(2):d=s.rg.normal(0,1,3);d/=np.linalg.norm(d);t=(L_[i+1]-L_[i]);t/=np.linalg.norm(t);d=d-t*(d@t)+t*.7;d/=np.linalg.norm(d);p=L_[i]+(L_[i+1]-L_[i])*s.rg.random()+d*.028;l=s.rg.uniform(.05,.085);s.ca.carta(np.array([p,p+d*l]),np.cross(d,s.rg.normal(0,1,3)),[.020,.016],s._m('m'),w,p-d*.1)
    # botín del osario: seda, cráneos y costillas
    se=T('burda','#d8d4c8','#a09c90');hs=np.linspace(0,2*pi,40,endpoint=False);s.pieza('seda',une(*[tubo([[.375*np.sin(a)*c1,.92+.35*np.cos(a)*c1,z] for a in hs],.009,5,True,arr=(0,0,1)) for z,c1 in((-.62,.945),(-.66,.965),(-.98,.905),(-1.02,.86))]),se,s.rig(TA),620)
    for x,y,z,r in((.0,1.30,-.64,.075),(.20,1.20,-.98,.060),(-.23,1.18,-.90,.055)):s.craneo([x,y,z],r,hu,s.rig(TA),arr=(x*1.4,1,-.1),fr=(x,.3,1),tris=230)
    s.fin()
# ------------------------------------------------------------------ escorpión de obsidiana
def f_ankrath():
    s=bicho('ankrath',.14);T=s.T;ob=quit(s,'#1c1a20','#0c0a10','#4c4854',esc=.2,rel=.25,rug=.14,mugre=0,luz='#ff7414',desgaste=.2);oj=quit(s,'#241c20','#100a0c','#5c4448',rug=.2,mugre=0);na=quit(s,'#c8501c','#6c1c0c','#ffb050',rug=.25,mugre=0)
    fac=lambda P:-.006*np.abs(np.sin(P[...,0]*31+P[...,2]*17))-.005*np.abs(np.sin(P[...,2]*37-P[...,1]*23));lz=lambda sep,an,se:(lambda V,N:vetas(V,sep,an,se))
    trozo(s,'cefalo',TM,[E_((0,.52,.12),(.255,.115,.30),.05),E_((0,.58,.10),(.16,.09,.22),.05),C_((.0,.55,.30),(0,.54,.44),.17,.14,.06,(1,.55,1)),E_((0,.67,.10),(.025,.05,.30),.03,0,1)],ob,1000,.0095,fac,luz=lz(.15,.0065,2));trozo(s,'morro',HD,[E_((0,.53,.44),(.155,.085,.10),.05),E_((.07,.50,.52),(.05,.055,.075),.03,1)],ob,420,.008,fac)
    for i in range(6):
        z=-.18-.105*i;w=.265-.020*i-.004*i*i;trozo(s,'seg%d'%i,TM if i<1 else TA,[E_((0,.52+.004*i,z),(w,.115-.006*i,.080),.02),C_((-w*.7,.62-.008*i,z-.02),(w*.7,.62-.008*i,z-.02),.022,.022,.03)],ob,260,.010,fac,luz=lambda V,N,z=z:np.clip(1.5-np.abs(V[:,2]-z-.062)/.012,0,1)*(N[:,1]>-.2))
    # cola arqueada
    Q=corta([(0,.55,-.78),(0,.62,-1.00),(0,.86,-1.18),(0,1.16,-1.20),(0,1.45,-1.10),(0,1.68,-.86),(0,1.78,-.55),(0,1.76,-.32)],15);i0=int(np.argmin(np.linalg.norm(Q-s.J[TB],axis=1)))
    for i in range(0,14,2):
        a,b=Q[i],Q[min(i+2,14)];d=(b-a)/np.linalg.norm(b-a);r=.092-.0032*i;h=TA if i<i0 else TB;trozo(s,'cola%d'%i,h,[C_(tuple(a+d*r*.55),tuple(b-d*r*.55),r*.86,r,.02),E_(tuple((a+b)/2),(r*1.05,r*1.05,r*1.05),.02)],ob,230,.0085,fac,luz=lz(.13,.007,i+3));s.luz(bola(b,[r*.60]*3,10,7),h,'#ff7414',.95)
        n=np.cross([1,0,0],d);n=n if n@np.array([0,1,-1])>0 else -n;s.pieza('pc%d'%i,une(*[tubo([(a+b)/2+n*r*.8+[e*r*.5,0,0],(a+b)/2+n*r*1.75+[e*r*.8,0,0]],[r*.30,.001],6,arr=(1,0,0)) for e in(1,-1)]),oj,s.rig(h),40)
    b=Q[-1];s.pieza('ampolla',bola(b+[0,-.01,.07],[.088,.092,.115],16,11),na,s.rig(TB),200);s.pieza('aguijon',tubo([b+[0,.03,.15],b+[0,.02,.27],b+[0,-.10,.36],b+[0,-.30,.35]],[.055,.044,.026,.001],10,arr=(1,0,0)),quit(s,'#140a08','#060303','#ff9030',rug=.12),s.rig(TB),130);s.luz(une(*[bola(b+[k*.052,.02,.09],[.045,.035,.060],10,6) for k in(1,-1)]),TB,'#ffa030',1.)
    # pinzas
    for q,k in(('L',1),('R',-1)):
        A=[np.array(p)*[k,1,1] for p in((.17,.50,.34),(.42,.60,.55),(.52,.56,.85))]
        for (a,b_),r in zip(zip(A,A[1:]),(.062,.070)):trozo(s,'brazo%s%d'%(q,r*1e3),AR+q,[C_(tuple(a),tuple(b_),r*.8,r,.02),E_(tuple(b_),(r*1.12,)*3,.02)],ob,240,.009,fac,luz=lz(.12,.006,5))
        pinza(s,AR+q,A[-1]+[0,0,.03],(-.22*k,-.03,1.),(k*.9,.42,0),.66,.125,na,oj,k,5,460)
    patas(s,[(AR,EL,(.22,.49,.20),(.52,.88,.52),(.86,.02,.72)),(AR,EL,(.24,.49,.10),(.62,.89,.22),(1.01,.02,.21)),(LE,KN,(.24,.49,-.02),(.62,.89,-.22),(1.01,.02,-.40)),(LE,KN,(.21,.49,-.12),(.54,.88,-.52),(.90,.02,-.98))],.042,ob,oj,puas=(na,.028));ojos_(s,[(.18,.50,.42,.15),(.62,.30,.42,.09),(.85,.16,.30,.08)],'#ffb030');s.pieza('quel',une(*[tubo([s.P(k*.45,-.25,.45),s.P(k*.42,-.40,1.05),s.P(k*.16,-.42,1.25)],[.034,.028,.003],8,arr=(0,1,0)) for k in(1,-1)]),na,s.rig(HD),120)
    s.fin()
# ------------------------------------------------------------------ cangrejo titán
def f_karkinos():
    s=bicho('karkinos',.16);T=s.T;ca=quit(s,'#8c3420','#4c1810','#d88858',esc=.13,rel=.9,rug=.45,mugre=.25,borde2='#e0c8a0');cb=quit(s,'#a84828','#5c2014','#e8c090',esc=.10,rel=.7,rug=.42);cl=quit(s,'#e0c8a0','#a88860',rug=.45);rel=lambda P:-.010*np.clip(np.sin(P[...,0]*33)*np.sin(P[...,2]*31),0,1)-.004*np.sin(P[...,0]*85)*np.sin(P[...,2]*79)
    V,N=trozo(s,'caparazon',TM,[E_((0,.72,-.02),(.52,.20,.42),.08),E_((.24,.86,.02),(.17,.09,.20),.10,1),E_((0,.88,-.14),(.20,.08,.22),.10),E_((0,.52,.0),(.38,.12,.32),.10),E_((0,.62,.42),(.34,.055,.06),.04,0,1)],ca,2000,.0115,rel,pat2=lambda V,N:np.clip((.60-V[:,1])*9,0,1),pat=lambda V,N:np.clip(ruido(V,2.)-.35,0,1));WT=s.rig(TM)
    G=[]
    for a in np.linspace(.62,2*pi-.62,23):
        p=np.array([.51*np.sin(a),.71,-.02+.41*np.cos(a)]);d=np.array([np.sin(a),.25,np.cos(a)]);G.append(tubo([p-d*.03,p+d*.085],[.042,.003],7,plano=.7,arr=(0,1,0)))
    s.pieza('borde',une(*G),cl,WT,380);trozo(s,'cara',HD,[E_((0,.66,.37),(.27,.11,.09),.05),E_((.11,.60,.43),(.075,.10,.05),.03,1)],cb,560,.008)
    for k in(1,-1):s.pieza('ped%d'%k,tubo([[k*.12,.74,.40],[k*.16,.88,.44],[k*.17,.97,.45]],[.030,.024,.030],9,arr=(0,0,1)),cb,s.rig(HD),90);s.luz(bola([k*.172,1.0,.455],[.043]*3,14,9),HD,'#ffc848',.7);s.pieza('pup%d'%k,_iris(np.array([k*.172,1.0,.455]),.043,np.array([k*.25,-.1,.95])/np.linalg.norm([k*.25,-.1,.95]),.50,.30),T('laca','#0a0604',rug=.1),s.rig(HD),40);s.pieza('mxl%d'%k,tubo([[k*.13,.66,.46],[k*.09,.60,.51],[k*.035,.55,.50]],[.040,.036,.014],8,arr=(1,0,0)),cl,s.rig(MAND),100)
    antena(s,HD,[(.07,.74,.44),(.16,.86,.72),(.34,.92,1.02)],[.010,.006,.002],cb,80);trozo(s,'cola',TA,[E_((0,.58,-.36),(.32,.10,.12),.05),C_((-.22,.62,-.42),(.22,.62,-.42),.045,.045,.03)],cb,260,.012)
    # pinza grande a la izquierda y otra menor
    for q,k,E0,M0,L,w in(('L',1,(.60,.80,.62),(.66,.84,.86),.66,.215),('R',-1,(-.56,.78,.52),(-.56,.76,.74),.52,.125)):
        A=[np.array([k*.40,.66,.24]),np.array(E0),np.array(M0)]
        for j,((a,b),r) in enumerate(zip(zip(A,A[1:]),(.085*(w/.17)**.5,.10*(w/.17)**.5))):trozo(s,'br%s%d'%(q,j),AR+q,[C_(tuple(a),tuple(b),r*.75,r,.03),E_(tuple(b),(r*1.15,)*3,.03)],ca,280,.0105,rel)
        X=pinza(s,AR+q,A[-1]+[0,0,.03],(-.42*k,-.10,1.),(k*.55,.85,0),L,w,ca,cl,k,6,760);s.pieza('nud'+q,une(*[tubo([X(t,e)+np.array([k*w*.55,w*.35,0]),X(t,e)+np.array([k*w*1.15,w*.85,-.02])],[w*.20,.002],7,arr=(0,0,1)) for t,e in((.14,.2),(.28,.45),(.42,.2),(.24,-.35),(.40,-.5))]),cl,s.rig(AR+q),110)
    patas(s,[(AR,EL,(.42,.64,.16),(.86,1.0,.36),(1.16,.02,.46)),(LE,KN,(.45,.64,.03),(.92,1.02,.03),(1.23,.02,.0)),(LE,KN,(.42,.64,-.12),(.86,1.0,-.32),(1.16,.02,-.48))],.062,ca,cb,puas=(cl,.030),pie=.12)
    # arrecife en el lomo: corales, anémonas, percebes, algas
    b=BVHTree.FromPolygons([Vector(x) for x in V],[list(p.vertices) for p in s.pr[0][0].data.polygons]);alt=lambda x,z:np.array(b.ray_cast(Vector((x,2,z)),Vector((0,-1,0)))[0]);co=[T('hueso','#d86c84','#8c3048','#ffd0d0',esc=.05,rel=.8,rug=.6),T('hueso','#38988c','#1c5450','#a8e8d0',esc=.05,rel=.8,rug=.6),T('hueso','#d89038','#8c5418','#ffe0a0',esc=.05,rel=.8,rug=.6)];rg=s.rg
    def rama(p,d,l,r,n):
        q=p+d*l;o=[tubo([p,(p+q)/2+rg.normal(0,.012,3),q],[r,r*.85,r*.72],6,arr=(.3,.2,1))]
        if n==0:return o+[bola(q,[r*.95]*3,6,4)]
        for _ in range(2 if n<3 else 3):e=d+rg.normal(0,.55,3)*[1,.5,1]+[0,.25,0];o+=rama(q-d*r*.4,e/np.linalg.norm(e),l*.78,r*.74,n-1)
        return o
    for m,(x,z,l,r) in enumerate(((.24,-.10,.13,.030),(-.20,-.18,.14,.030),(.02,-.24,.12,.026),(-.32,.04,.08,.020),(.10,.12,.07,.017))):s.pieza('coral%d'%m,une(*rama(alt(x,z)-[0,.02,0],np.array([x*.8,1,0])/np.hypot(1,x*.8),l,r,3 if m<3 else 2)),co[m%3],WT,460 if m<3 else 170)
    G=[];G2=[]
    for _ in range(26):
        x,z=rg.uniform(-.40,.40),rg.uniform(-.30,.26)
        if b.ray_cast(Vector((x,2,z)),Vector((0,-1,0)))[0] is None:continue
        p=alt(x,z);r=rg.uniform(.016,.032);G.append(tubo([p-[0,.01,0],p+[0,r*.9,0],p+[0,r*1.5,0],p+[0,r*1.1,0]],[r*1.2,r*.95,r*.55,r*.25],8,arr=(1,0,0)))
    s.pieza('percebes',une(*G),cl,WT,900)
    for x,z in((-.06,.02),(.34,.08)):p=alt(x,z);[G2.append(tubo([p,p+np.array([.35*np.sin(a),1,.35*np.cos(a)])*.05,p+np.array([.9*np.sin(a),1.4,.9*np.cos(a)])*.075],[.011,.009,.006],5,arr=(1,0,0))) for a in np.linspace(0,2*pi,11,endpoint=False)]
    s.pieza('anemona',une(*G2),T('goma','#c878d8','#6c2c8c',rug=.2),WT,420);s.tonos('#1c3c1c','#5c8c34',50,'g',4,ralo=.6)
    for _ in range(60):
        a=rg.uniform(0,2*pi);p=np.array([.49*np.sin(a),.72,-.02+.40*np.cos(a)])
        if np.cos(a)>.75:continue
        l=rg.uniform(.10,.24);s.ca.carta(np.array([p,p+[.03*np.sin(a),-l*.5,.03*np.cos(a)],p+[.02*np.sin(a),-l,.02*np.cos(a)]]),[np.cos(a),0,-np.sin(a)],[.03,.045,.02],s._m('g'),WT(p[None])[0],[0,.7,0])
    s.fin()
# ------------------------------------------------------------------ hormiga soldado
def f_formik():
    s=bicho('formik',.24,.08,.18);T=s.T;q=quit(s,'#8c2c18','#48120a','#d8784c',esc=.10,rel=.45,rug=.24,borde2='#200a08');q2=quit(s,'#a84424','#5c1c10','#e09868',rug=.28);ne=quit(s,'#1c100e','#0a0505','#6c3c30',rug=.18);st=lambda f,k=.003:(lambda P:k*np.sin(P[...,0]*f+P[...,1]*f*.4));P=s.P
    trozo(s,'torax',TM,[E_((0,.86,.18),(.165,.145,.20),.05),E_((0,.90,-.04),(.135,.115,.16),.05),E_((0,.80,.05),(.15,.10,.26),.06),C_((0,.99,.18),(0,.96,-.06),.05,.04,.05)],q,900,.0095,st(60));trozo(s,'cintura',PV,[E_((0,.86,-.27),(.060,.075,.055),.03),C_((0,.84,-.14),(0,.84,-.40),.040,.045,.03),C_((0,.88,-.27),(0,1.00,-.30),.040,.012,.03)],q,240,.007);trozo(s,'cuello',NK,[C_((0,.87,.32),(0,.94,.54),.085,.075,.03)],q2,150,.010)
    Va,Na=trozo(s,'gaster',TA,[E_((0,.82,-.78),(.325,.300,.43),.05),E_((0,.72,-1.18),(.10,.09,.14),.10)],q,1200,.012,lambda P:.010*np.clip(np.sin(P[...,2]*31)-.72,0,1)*3.,pat2=lambda V,N:(np.sin(V[:,2]*31)>.55)*.95);s.pieza('aguijon',tubo([[0,.71,-1.28],[0,.69,-1.38],[0,.64,-1.46]],[.030,.016,.001],8,arr=(1,0,0)),ne,s.rig(TA),60)
    # cabeza acorazonada y mandíbulas de tenaza
    trozo(s,'cabeza',HD,[E_((.30,.22,-.25)*np.array([s.U]*3)+s.O,tuple(np.array([.66,.68,.78])*s.U),.05,1),E_(tuple(P(0,-.05,.40)),tuple(np.array([.80,.56,.60])*s.U),.06),E_(tuple(P(0,.95,-.45)),tuple(np.array([.16,.30,.5])*s.U),.05,0,1)],q,1500,.0095,st(48,.0025),pat2=lambda V,N:np.clip(((V-s.O)[:,2]/s.U-.72)*5,0,1)*.8,esc=1.4);s.pieza('escudete',une(*[tubo([P(k*.22,.52,.62),P(k*.26,.20,.90)],[.018,.024],7,arr=(1,0,0)) for k in(1,-1)]),ne,s.rig(HD),70)
    for k in(1,-1):
        s.pieza('ojo%d'%k,bola(P(k*.80,.20,.22),np.array([.17,.23,.20])*s.U,16,10),T('laca','#0c0808','#1c1414',rug=.08),s.rig(HD),130);Q,R=perfil([P(k*.52,-.32,.85),P(k*.98,-.36,1.45),P(k*.86,-.40,2.15),P(k*.30,-.42,2.55),P(k*.05,-.42,2.55)],[.17,.18,.15,.10,.015],20);s.pieza('mand%d'%k,tubo(Q,R*s.U*1.05,10,plano=.62,arr=(0,1,0)),ne,s.rig(MAND),300);s.pieza('dm%d'%k,une(*[tubo([Q[i],Q[i]+np.array([-k*.30,0,-.05])*s.U*(1-.02*i)],[.030,.002],6,arr=(0,1,0)) for i in(5,8,11,14)]),ne,s.rig(MAND),80)
    trozo(s,'maxila',MAND,[C_(tuple(s.J[MAND]+[0,.03,.02]),tuple(P(0,-.34,.55)),.085,.080,.05,(1.3,.7,1)),C_(tuple(P(.05,-.34,.60)),tuple(P(.50,-.32,.86)),.055,.046,.04,m=1)],q,320,.008)
    antena(s,HD,[P(.36,.30,.85),P(.80,1.05,1.05),P(1.25,1.15,1.40),P(1.60,.60,2.0),P(1.62,.15,2.35)],[.024,.020,.017,.017,.010],q2,170);PT=patas(s,[(AR,EL,(.12,.80,.26),(.38,1.02,.52),(.62,.02,.72)),(LE,KN,(.13,.80,.06),(.50,1.03,.05),(.79,.02,.05)),(LE,KN,(.12,.80,-.10),(.46,1.04,-.42),(.72,.02,-.75))],.043,q,q2,puas=(ne,.020),arco=.02)
    s.tonos('#8c4c28','#f0c090',50,ralo=.7);s.manto(lambda V,N:N[:,1]>-.3,220,(.05,.10),None,.018,.9,'m',sobre=(Va,Na,TA))
    # pintura de la colonia: marcas de guerra
    s.fin()
# ------------------------------------------------------------------ reina avispa
def f_vespara():
    s=bicho('vespara',.19,.05,.10);T=s.T;ne=quit(s,'#1c1612','#0a0806','#e0a020',esc=.10,rel=.4,rug=.24,mugre=0);am=quit(s,'#d89820','#8c5410','#1c1410',rug=.28,mugre=0);am2=quit(s,'#e0a028','#94600f',rug=.3,mugre=0);or_=T('hierro','#d8a840','#8c6420');P=s.P
    Vt,Nt=trozo(s,'torax',TM,[E_((0,1.02,.05),(.225,.20,.27),.06),E_((0,1.12,.0),(.15,.12,.20),.06),E_((0,.90,.05),(.17,.12,.22),.06)],ne,1000,.010,pat=lambda V,N:np.clip(1.4-np.abs(np.abs(V[:,0])-.10)/.030,0,1)*(N[:,1]>.25)*(np.sin(V[:,2]*22)>-.4));trozo(s,'cintura',PV,[C_((0,.99,-.18),(0,.96,-.38),.050,.045,.02),E_((0,.98,-.30),(.055,.055,.05),.02)],am,150,.008);Vn,Nn=trozo(s,'cuello',NK,[C_((0,1.02,.26),(0,1.06,.54),.115,.085,.04),E_((0,1.04,.32),(.17,.13,.07),.04)],ne,260,.010)
    # abdomen anillado que se curva hacia abajo
    Q=corta([(0,.95,-.38),(0,.94,-.52),(0,.86,-.70),(0,.70,-.86),(0,.48,-.94),(0,.32,-.90)],13);R=np.interp(np.linspace(0,1,13),[0,.12,.35,.6,.85,1],[.09,.17,.215,.18,.10,.04]);i0=int(np.argmin(np.linalg.norm(Q-s.J[TB],axis=1)))
    for i in range(12):
        a,b=Q[i],Q[i+1];d=(b-a)/np.linalg.norm(b-a);l=np.linalg.norm(b-a);s.pieza('an%d'%i,tubo([a-d*l*.10,a+d*l*.15,a+d*l*.80,b+d*l*.12,b+d*l*.02],[R[i]*.93,R[i]*1.03,(R[i]*.35+R[i+1]*.65)*1.05,R[i+1]*1.02,R[i+1]*.80],22,arr=(1,0,0)),(am,ne)[i%2],s.rig(TA if i<i0 else TB),170)
    b=Q[-1];s.pieza('aguijon',tubo([b,b+[0,-.09,.05],b+[0,-.17,.16],b+[0,-.20,.30]],[.034,.022,.013,.001],9,arr=(1,0,0)),quit(s,'#0c0806','#040302',rug=.1),s.rig(TB),100)
    trozo(s,'cabeza',HD,[E_(tuple(P(0,.10,-.05)),tuple(np.array([.92,.88,.62])*s.U),.05),E_(tuple(P(0,-.42,.32)),tuple(np.array([.48,.50,.36])*s.U),.05)],am,900,.0085,pat=lambda V,N:np.clip(((V-s.O)[:,1]/s.U-.42)*6,0,1),esc=1.4);ro=T('laca','#5c1008','#2c0604','#b83020',rug=.06,desgaste=0)
    for k in(1,-1):s.pieza('ojo%d'%k,bola(P(k*.66,.16,.26),np.array([.34,.58,.40])*s.U,20,14),ro,s.rig(HD),260);Q_,R_=perfil([P(k*.38,-.72,.30),P(k*.44,-1.05,.62),P(k*.22,-1.20,.86),P(k*.04,-1.16,.88)],[.16,.15,.10,.012],12);s.pieza('mand%d'%k,tubo(Q_,R_*s.U,9,plano=.65,arr=(0,0,1)),ne,s.rig(MAND),160)
    for x,y in((0,.80),(.13,.66),(-.13,.66)):s.luz(bola(P(x,y,.46),[.050*s.U]*3,8,6),HD,'#ff9040',.8)
    antena(s,HD,[P(.20,.42,.55),P(.45,1.25,.95),P(.95,1.70,1.45),P(1.35,1.45,1.95)],[.020,.017,.014,.008],ne,170);hs=np.linspace(-1.25,1.25,7);s.pieza('corona',une(*[tubo([P(.72*np.sin(h),.72*np.cos(h)+.10,-.10),P(1.05*np.sin(h),1.15*np.cos(h)+.18,-.20),P(1.25*np.sin(h),(1.65-.25*abs(h))*np.cos(h)+.22,-.34)],[.024,.018,.001],7,arr=(0,0,1)) for h in hs],tubo([P(.80*np.sin(h),.78*np.cos(h)+.12,-.10) for h in np.linspace(-1.35,1.35,26)],.017,8,arr=(0,0,1))),or_,s.rig(HD),330)
    patas(s,[(AR,EL,(.13,.88,.20),(.36,.84,.44),(.52,.02,.56)),(LE,KN,(.15,.88,.05),(.42,.84,.05),(.60,.02,.05)),(LE,KN,(.13,.88,-.08),(.40,.84,-.32),(.56,.02,-.56))],.036,ne,am2,puas=(ne,.018),arco=.05)
    me=T('goma','#c8a050','#8c6428','#4c2c10',esc=.3,rel=.2,rug=.2,mugre=0);nv=quit(s,'#4c2c10','#241406',rug=.3)
    for q,k in(('L',1),('R',-1)):
        W0=s.J['Wing_'+q]
        for j,(e1,l,w,yy) in enumerate((((.80,.42,-.40),1.18,.21,.0),((.72,.12,-.68),.80,.15,-.02))):
            d=np.array(e1)*[k,1,1];d/=np.linalg.norm(d);u=np.cross([k*.25,.9,.35],d);u/=np.linalg.norm(u);u*=np.sign(u[2])or 1;n_=np.cross(d,u);L=[];ts=np.linspace(0,1,22);an=lambda t:w*np.sin(np.clip(t,0,1)**.62*pi*.96+.05)**.8+.012
            for t in ts:L.append([W0+[0,yy,0]+d*l*t+u*an(t)*e*(1 if e<0 else .42)+n_*(.025*np.sin(t*pi)+.010*np.cos(e*7)) for e in np.linspace(-1,1,13)])
            g=anillos(L,False);g=g if np.cross(g[0][14]-g[0][1],g[0][2]-g[0][1])[1]>0 else gira(g);o=s.pieza('ala%s%d'%(q,j),g,me,s.rig('Wing_'+q),240);t=np.repeat(ts,13);e=np.tile(np.linspace(-1,1,13),22);bordea(o,((np.abs(np.sin(t*14))<.16)|(np.abs(e)>.92))*.8);G=[tubo([W0+[0,yy,0]+d*l*t+u*an(t)*e*(1 if e<0 else .42)+n_*(.025*np.sin(t*pi)+.010*np.cos(e*7)+.003) for t in np.linspace(0,.97,16)],np.linspace(.013,.003,16)*(1 if e>.9 else .6),5,arr=n_) for e in(.98,.35,-.30,-.70)];s.pieza('nerv%s%d'%(q,j),une(*G),nv,s.rig('Wing_'+q),260)
    s.tonos('#5c3c10','#f0c860',80,ralo=.45);s.manto(lambda V,N:(N[:,1]>-.4)&(np.abs(V[:,2]-.05)<.30),360,(.05,.09),None,.032,.7,'m',sobre=(Vt,Nt,TM));s.manto(lambda V,N:N[:,1]>-.9,170,(.07,.12),None,.035,.85,'m',fl=lambda p,n:np.array([n[0],n[1],.35]),sobre=(Vn,Nn,NK))
    s.fin()
# ------------------------------------------------------------------ ciempiés de caverna
def f_sthenos():
    s=bicho('sthenos',.19,.03,.10);T=s.T;q=quit(s,'#5c1c12','#2c0a08','#d8641c',esc=.12,rel=.4,rug=.22,borde2='#140605');q2=quit(s,'#d87a20','#8c420c','#3c1408',rug=.3);ne=quit(s,'#1c0e0a','#080403','#a04c20',rug=.15);P=s.P
    Q=corta([(0,.98,.84),(0,.92,.72),(0,.74,.56),(0,.52,.34),(0,.38,.08),(0,.33,-.20),(.02,.32,-.52),(.07,.30,-.86),(.22,.28,-1.14),(.42,.26,-1.40),(.70,.24,-1.58),(1.0,.22,-1.72)],200);d_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];n=22;S_=np.linspace(0,d_[-1],n+1);C=np.stack([np.interp(S_,d_,Q[:,i]) for i in range(3)],1);Pj={h:s.J[h] for h in(PV,TM,NK,TA,TB)}
    def hueso(p):
        if p[2]>.50:return NK
        if p[2]>-.02:return TM
        if p[2]>-.42:return PV
        return TA if p[2]>-1.22 else TB
    LG=[]
    for i in range(n):
        a,b=C[i],C[i+1];l=np.linalg.norm(b-a);d=(b-a)/l;x=np.cross([0,1,0],-d);x/=np.linalg.norm(x);u=np.cross(-d,x);m=(a+b)/2;h=hueso(m);t=i/(n-1);w=.205*(1-.42*t)*(.85+.15*min(1,i/2));k_=.125*(1-.35*t)
        L=[]
        for z,f in((-.62,.84),(-.40,1.0),(.35,1.05),(.60,1.0),(.66,.86)):L.append([m+d*l*z+x*w*f*np.sin(o)+u*k_*f*(np.cos(o) if np.cos(o)>0 else np.cos(o)*.62) for o in np.linspace(0,2*pi,26,endpoint=False)])
        g=anillos(L);nn=np.cross(g[0][26*2]-g[0][26],g[0][27]-g[0][26]);g=g if nn@(g[0][26]-m)>0 else gira(g);o=s.pieza('seg%d'%i,g,q,s.rig(h),150);v=g[0]-m;bordea(o,np.clip(1.4-np.abs(np.abs(v@x)/w-.62)/.12,0,1)*(v@u>0));bordea(o,(v@d>l*.55)*1.,'borde2')
        s.pieza('esp%d'%i,une(*[tubo([m+x*w*e*.92+u*k_*.25+d*l*.3,m+x*w*e*1.22+u*k_*.35+d*l*.75],[.018,.001],5,arr=u) for e in(1,-1)]),ne,s.rig(h),24)
        if i>=1:LG.append((i,m,d,x,u,w,k_,h))
    suelo=[]
    for i,m,d,x,u,w,k_,h in LG:
        for e,q_ in((1,'L'),(-1,'R')):
            e_=e if x[0]>0 else -e;a=m+x*w*e_*.86-u*k_*.25;z=m[2]
            if -.24<z<.30 and h in(TM,PV):hb=LE+q_
            elif .46<z<.90 and h==NK:hb=AR+q_
            else:hb=h
            l=.36*(1-.30*i/n);p1=a+x*e_*l*.62+u*.13+d*.02*np.sin(i*2.1);
            if m[1]<.42:f=np.array([*(a+x*e_*l*1.18+d*(.05+.05*np.sin(i*1.9)))]);f[1]=.0
            else:f=a+x*e_*l*1.02-u*l*.62+d*.04-np.array([0,.05,0])*(1.5-1.5*min(1,m[1]))+np.array([0,0,.10])
            s.pieza('pata%d%s'%(i,q_),une(tubo([a,(a+p1)/2+u*.015,p1],[.024,.027,.021],7,arr=d),tubo([p1,(p1+f)/2+u*.02+x*e_*.02,f],[.021,.017,.002],7,arr=d)),q2,s.rig(hb),84)
    b=C[-1];d=C[-1]-C[-2];d/=np.linalg.norm(d);x=np.cross([0,1,0],d);x/=np.linalg.norm(x);s.pieza('cerc',une(*[tubo([b-d*.03+x*e*.05,b+d*.20+x*e*.12+[0,.05,0],b+d*.42+x*e*.16+[0,-.03,0]],[.030,.024,.003],7) for e in(1,-1)]),q2,s.rig(TB),110)
    trozo(s,'cabeza',HD,[E_(tuple(P(0,.05,-.10)),tuple(np.array([.98,.46,.86])*s.U),.04),E_(tuple(P(0,.0,.55)),tuple(np.array([.62,.36,.42])*s.U),.05)],q,760,.0085,esc=1.4,pat=lambda V,N:np.clip(((V-s.O)[:,2]/s.U-.55)*4,0,1))
    for e in(1,-1):
        for xx,yy,zz,r in((.62,.26,.42,.115),(.76,.20,.20,.10),(.52,.36,.26,.085),(.68,.34,.05,.08)):s.luz(bola(P(xx*e,yy,zz),[r*s.U]*3,10,7),HD,'#ffd040',.85)
        Q_,R_=perfil([P(e*.82,-.22,-.30),P(e*1.28,-.34,.55),P(e*.92,-.40,1.45),P(e*.22,-.42,1.78)],[.24,.26,.17,.012],16);s.pieza('forc%d'%e,tubo(Q_,R_*s.U,10,plano=.7,arr=(0,1,0)),q2,s.rig(MAND),240);s.pieza('punt%d'%e,tubo(Q_[11:],R_[11:]*s.U*1.12,8,plano=.7,arr=(0,1,0)),ne,s.rig(MAND),80)
    antena(s,HD,[P(.36,.18,.80),P(.95,1.15,1.35),P(2.0,2.0,1.50),P(3.2,1.75,.90)],[.026,.022,.016,.005],q2,190)
    s.fin()
# ------------------------------------------------------------------ la Tejedora
def dama():
    q=[cz.E((0,.32,-.10),(.70,.76,.78),.2),cz.E((0,-.16,.26),(.48,.62,.48),.28),cz.C((0,.28,.66),(0,-.06,.86),.055,.085,.09),cz.E((.075,-.08,.82),(.07,.055,.07),.05,1),cz.E((.34,-.05,.48),(.20,.12,.22),.14,1),cz.E((0,-.62,.52),(.17,.13,.16),.12),cz.C((-.17,-.32,.70),(.17,-.32,.70),.035,.035,.03),cz.C((-.12,-.41,.70),(.12,-.41,.70),.045,.045,.03),cz.C((-.20,-.365,.76),(.20,-.365,.76),.016,.016,.02,resta=1),cz.E((.27,.15,.66),(.16,.09,.14),.07,1,1)]
    return q,None,[((.27,.145,.575),.115)]
cz.dama=dama
def f_arakhne():
    s=bicho('arakhne',.128,.05,.0);T=s.T;q=quit(s,'#4c1420','#1e080e','#a8485c',esc=.10,rel=.45,rug=.20,mugre=0,borde2='#0c0406');q2=quit(s,'#5c1c28','#280a12','#c06878',rug=.22,mugre=0);ne=quit(s,'#1c1016','#0a0508','#7c3448',rug=.16,mugre=0);hu=T('hueso','#dccfb8','#94846c',esc=.05);se=T('lino','#c8c0cc','#8c8498');P=s.P;U=s.U;A_=np.array;hx=s.O
    # cuerpo de araña
    trozo(s,'cefalo',TM,[E_((0,.84,.10),(.24,.125,.28),.06),E_((0,.90,.26),(.17,.12,.17),.06)],q,760,.0105,lambda P_:.004*np.sin(np.arctan2(P_[...,0],P_[...,2]-.05)*12));trozo(s,'cintura',PV,[C_((0,.84,-.12),(0,.86,-.30),.06,.055,.03)],ne,110,.010);rl=lambda V,N:np.clip(1.3-np.abs(np.abs(V[:,0])-.13*np.abs((V[:,2]+.72)/.22)-.006)/.030,0,1)*(np.abs(V[:,2]+.72)<.23)*(N[:,1]>.3);Va,Na=trozo(s,'abdomen',TA,[E_((0,.96,-.74),(.37,.345,.46),.06),E_((0,.90,-1.14),(.13,.13,.14),.10),C_((.05,.84,-1.22),(.07,.84,-1.32),.028,.010,.03,(1,1,1),1)],quit(s,'#2c0c16','#12060a','#c81c34',esc=.12,rel=.35,rug=.14,mugre=0,borde2='#6c2434'),1300,.012,pat=rl,pat2=lambda V,N:np.clip(ruido(V,1.6)-.2,0,1)*.7)
    patas(s,[(AR,EL,(.17,.83,.30),(.42,1.18,.62),(.72,.02,.80)),(LE,KN,(.21,.83,.14),(.56,1.18,.26),(.92,.02,.32)),(LE,KN,(.21,.83,.0),(.56,1.18,-.18),(.91,.02,-.30)),(LE,KN,(.17,.83,-.12),(.46,1.18,-.50),(.80,.02,-.81))],.040,q2,ne,puas=(ne,.022))
    # torso con traje de quitina cerrado hasta el cuello: placa lisa delante, costillas de armadura a los lados
    WN=s.rig(NK);tr=[C_((0,.94,.24),(0,1.14,.27),.150,.098,.08,(1.05,1,.95)),C_((0,1.14,.27),(0,1.40,.30),.098,.130,.07,(1.05,1,.82)),E_((0,1.46,.31),(.155,.13,.112),.06),C_((.03,1.60,.31),(.155,1.565,.305),.045,.048,.05,m=1),C_((0,1.58,.32),(0,1.80,.38),.050,.046,.04)];tv=q;V,N=trozo(s,'torso',NK,tr,tv,1300,.0085,lambda P_:-.006*np.clip(np.sin(P_[...,1]*62+np.abs(P_[...,0])*9)-.45,0,1)*1.8*(P_[...,1]<1.60)*(P_[...,1]>1.10),pat2=lambda V,N:(np.sin(V[:,1]*62+np.abs(V[:,0])*9)<-.55)*(V[:,1]<1.60)*(V[:,1]>1.10)*.9+np.clip((V[:,1]-1.62)*20,0,1),pat=lambda V,N:np.clip(1.4-np.abs(V[:,0])/.016,0,1)*(N[:,2]>.3)*(V[:,1]<1.60)*.7)
    s.pieza('gola',tubo([A_([0,1.655,.335])+A_([.092*np.sin(a),.012*np.cos(a),.085*np.cos(a)]) for a in np.linspace(0,2*pi,28,endpoint=False)],.020,8,True,arr=(0,1,0)),q2,WN,180)
    for k in(1,-1):
        s.pieza('hombro%d'%k,une(*[bola([k*(.185+.012*j),1.580-.030*j,.305],[.082-.010*j,.048,.080-.008*j],14,8) for j in range(3)],*[tubo([[k*.20,1.60,.305+e],[k*.27,1.70,.30+e*2.0]],[.020,.001],6,arr=(0,0,1)) for e in(-.045,0,.045)]),q2,WN,420)
    man={}
    for k,q_,E0,M0 in((1,'L',(.36,1.34,.38),(.26,1.24,.62)),(-1,'R',(-.38,1.36,.36),(-.36,1.46,.60))):
        S0=A_([k*.195,1.555,.305]);E0=A_(E0);M0=A_(M0);trozo(s,'brazo'+q_,NK,[C_(tuple(S0),tuple(E0),.043,.034,.02),E_(tuple(E0),(.036,.036,.036),.02),C_(tuple(E0),tuple(E0*.3+M0*.7),.036,.026,.02)],q,360,.007,lambda P_:-.0035*np.clip(np.sin((P_@A_([k*.4,-1,.6]))*75)-.4,0,1)*2);d=(M0-E0)/np.linalg.norm(M0-E0);G=[];H=[]
        trozo(s,'mano'+q_,NK,[C_(tuple(E0*.28+M0*.72),tuple(M0),.026,.030,.01),E_(tuple(M0+d*.02),(.030,.024,.032),.01)],ne,130,.006);x=np.cross(d,[0,1,0]);x/=np.linalg.norm(x)
        for j,e in enumerate((-1.1,-.4,.35,1.05)):a=M0+d*.035+x*e*.020;b=a+d*.050+x*e*.012+[0,.012,0];c=b+d*.040+[0,-.022,0];G.append(tubo([a,b,c],[.0115,.0105,.008],6,arr=x));H.append(tubo([c,c+d*.035+[0,-.012,0],c+d*.055+[0,-.040,0]],[.008,.006,.0008],5,arr=x))
        a=M0-[0,.012,0];G.append(tubo([a,a+d*.03-x*k*.03-[0,.02,0],a+d*.065-x*k*.03-[0,.03,0]],[.012,.011,.007],6));s.pieza('dedos'+q_,une(*G),ne,WN,190);s.pieza('unas'+q_,une(*H),hu,WN,70);man[k]=M0+d*.09
    # falda de placas de hueso y quitina en la unión
    G=[];Gh=[]
    for i,a in enumerate(np.linspace(0,2*pi,22,endpoint=False)):b=A_([.150*np.sin(a),1.015,.255+.140*np.cos(a)]);d=A_([np.sin(a)*.55,-1,np.cos(a)*.55]);(G if i%2 else Gh).append(hoja_(b,d,.22 if i%2 else .17,.030,[np.sin(a),.3,np.cos(a)],.25))
    s.pieza('faldon',une(*G),q2,WN,220);s.pieza('huesos',une(*Gh),hu,WN,200);s.pieza('cinto',tubo([[.145*np.sin(a),1.03,.255+.135*np.cos(a)] for a in np.linspace(0,2*pi,30,endpoint=False)],.017,7,True,arr=(0,1,0)),ne,WN,180);s.craneo([0,1.03,.405],.040,hu,WN,tris=190)
    # cabeza: rostro pálido, antifaz de quitina con ocho ojos y corona de patas
    c,j,o=dama();L=[(p[0],P(*p[1]),p[2]*U,p[3]*U,p[4],p[5]) if p[0]=='E' else ('C',(P(*p[1][0]),P(*p[1][1]),p[1][2]*U,p[1][3]*U,p[1][4]),None,p[3]*U,p[4],p[5]) for p in c]+[C_(tuple(P(0,-.2,-.25)),tuple(P(0,-1.5,-.45)),.40*U,.38*U,.25*U)];pl=T('hueso','#cfc0c4','#a08c98','#7c1c30',esc=.4,rel=.08,rug=.42,desgaste=0,mugre=0,hueco=.05);trozo(s,'rostro',HD,L,pl,1500,.0048,pat=lambda V,N:(lambda X:np.clip(1.5-np.hypot(X[:,0]/.155,(X[:,1]+.365)/.060),0,1)*3*(X[:,2]>.55))((V-s.O)/U),esc=2.2);s.ojos=o;s.mat_=pl;s.ojo('#ff3048',fuerza=1.,ab=.50,ira=.35,lid=ne)
    V,F=_malla_([E_(tuple(P(0,.36,-.08)),A_([.78,.82,.86])*U,.008),E_(tuple(P(0,.32,-.10)),A_([.69,.75,.79])*U,.004,0,1),C_(tuple(P(-1.2,-.62,.55)),tuple(P(1.2,-.62,.55)),.62*U,.62*U,.03,(1,1,1),0,1),C_(tuple(P(0,-1.2,-.1)),tuple(P(0,-.75,-.1)),1.*U,1.*U,.02,(1,1,1),0,1),E_(tuple(P(.27,.145,.62)),A_([.17,.11,.30])*U,.008,1,1)],.0050);s.pieza('antifaz',(V,F.tolist(),_caja_(V,F)),ne,s.rig(HD),620,1.5)
    for x,y,z,r in((.13,.56,.70,.060),(.33,.50,.62,.050),(.20,.78,.58,.045)):
        for k in(1,-1):s.luz(bola(P(k*x,y,z),[r*U]*3,9,6),HD,'#ff3048',.95)
    s.pieza('corona',une(*[tubo([P(k*.45,.85,.10-.25*j),P(k*(.80+.10*j),1.45-.12*j,.05-.35*j),P(k*(.72+.22*j),2.0-.22*j,.25-.55*j)],A_([.10,.075,.006])*U,7,arr=(0,0,1)) for k in(1,-1) for j in range(4)]),q2,s.rig(HD),440)
    s.tonos('#120a14','#4c3854',110,ralo=.35);w=s.rig(HD)(np.zeros((1,3)))[0];wn=WN(np.zeros((1,3)))[0]
    for i in range(170):
        a=s.rg.uniform(1.25,2*pi-1.25);b=P(.74*np.sin(a),.62-.55*s.rg.random(),-.10+.76*np.cos(a));l=s.rg.uniform(.42,.66);d=A_([np.sin(a)*.18,-1,-.16+.10*np.cos(a)]);e=b+d*l;Q=[b,b+A_([np.sin(a)*.03,-.06,np.cos(a)*.02]),b+d*l*.55+[0,0,-.05],e+[0,0,-.03]];s.ca.carta(A_(Q),A_([np.cos(a),0,-np.sin(a)])+s.rg.normal(0,.2,3),[.045,.06,.06,.035],s._m('m'),A_([w,w,w*.5+wn*.5,wn]),b+[0,-.1,.0]-A_([np.sin(a),0,np.cos(a)])*.12)
    # hilos de seda entre las manos
    a,b=man[1],man[-1];G=[tubo([a,(a+b)/2+[0,-.05-.035*j,.03*j],b],.0032,4) for j in range(4)]+[tubo([a*(1-t)+b*t+A_([0,-.05-.0*j,0])*4*t*(1-t),a*(1-t)+b*t+A_([0,-.155,.09])*4*t*(1-t)],.0025,4,arr=(1,0,0)) for j,t in enumerate(np.linspace(.15,.85,6))];s.pieza('hilos',une(*G),se,WN,240)
    s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
