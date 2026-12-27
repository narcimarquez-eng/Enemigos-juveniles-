# Demonios animales rehechos en Blender. Conservan los huesos sueltos H0…Hn y las animaciones del modelo anterior.
from fabulas import *
from criaturas import eslabones
from mathutils.kdtree import KDTree as KD_
def _m(q):x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def _q(m):
    from mathutils import Matrix
    q=Matrix(m.tolist()).to_quaternion();return np.array([q.x,q.y,q.z,q.w])
class Demonio(Fiera):
    """papel: hueso H -> nombre que usa el taller; J: dónde modela cada papel (no toca el reposo del esqueleto)."""
    def __init__(s,id,papel,J,cabeza='H4',quij=None):
        super().__init__('demonio_'+id);s.H_=dict(papel);s.nom0=list(s.N);s.cab=cabeza;s.qj=quij;s.Hj={n:s.B[n][:3,3].copy() for n in s.N}
        g=s.g;ms=[p for m in g.j['meshes'] if m['name'].endswith('_piel') for p in m['primitives']];X=[];W=[]
        for p in ms:
            a=p['attributes'];v=g.acc(a['POSITION']);j=g.acc(a['JOINTS_0']).astype(int);w=g.acc(a['WEIGHTS_0']);q=np.zeros((len(v),s.M));np.add.at(q,(np.arange(len(v))[:,None],j),w);X.append(v);W.append(q/np.maximum(q.sum(1,keepdims=True),1e-9))
        s.X0=np.concatenate(X);s.W0=np.concatenate(W);s.kd=KD_(len(s.X0));[s.kd.insert(Vector(x),i) for i,x in enumerate(s.X0)];s.kd.balance()
        for r,p in J.items():s.J[r]=np.array(p,float)
        s.lado=None;s.cuello_=(.35,.85)
    def hueso(s,h):
        n=s.H_.get(h,h);w=np.zeros(s.M);w[s.N.index(n)]=1;return w
    def rig(s,h):
        if callable(h):return h
        if h in(HD,s.cab):w=s.hueso(s.cab)
        elif h==MAND:w=s.hueso(s.qj or s.cab)
        elif h[:1]=='H' and h[1:].isdigit():w=s.hueso(h)
        else:return lambda V:s.pesa(V)
        return lambda V:np.tile(w,(len(V),1))
    def pesa(s,V,tau=.035,quita=()):
        """Pesos heredados de la piel anterior: los vecinos más cercanos del mismo lado."""
        V=np.asarray(V,float);W=np.zeros((len(V),s.M))
        for i,x in enumerate(V):
            for _,k,d in s.kd.find_n(Vector(x),10):W[i]+=s.W0[k]/(d*d+4e-4)*(.02 if x[0]*s.X0[k,0]<0 and abs(x[0])>.03 else 1)
        W/=W.sum(1,keepdims=True)
        if hasattr(s,'O'):
            a=s.J[NK];d=getattr(s,'orig',None);o=(d[0] if d else s.O);L=np.linalg.norm(o-a);t=((V-a)@((o-a)/L))/L;c0,c1=s.cuello_;f=np.clip((t-c0)/(c1-c0),0,1);f=(f*f*(3-2*f))[:,None];W=W*(1-f)+s.hueso(s.cab)*f
        W[W<.02]=0;return W/W.sum(1,keepdims=True)
    def muerde(s,pivote,**clips):
        """Abre la mandíbula: el hueso de la quijada sigue a la cabeza y gira sobre el pivote. clips: Nombre=[(t,grados)…]."""
        g=s.g;nod=g.j['nodes'];ix={n.get('name'):i for i,n in enumerate(nod)};viejo=g.acc;mod={}
        hB=s.B[s.cab];jB=s.B[s.qj];p=np.array(pivote,float)
        for a in g.j['animations']:
            K=clips.get(a['name'],clips.get('resto',[(0,0),(1,0)]));c={(x['target']['node'],x['target']['path']):a['samplers'][x['sampler']] for x in a['channels']};H,Q=ix[s.cab],ix[s.qj]
            if (Q,'rotation') not in c:print('sin canal',a['name']);continue
            sm=c[(Q,'rotation')];t=viejo(sm['input']).ravel();R=[];T_=[]
            def en(n,path,x,B):
                z=c.get((n,path))
                if z is None:return B[:3,3] if path=='translation' else _q(B[:3,:3])
                u=viejo(z['input']).ravel();v=viejo(z['output'])
                if path=='rotation':i=int(np.clip(np.searchsorted(u,x),0,len(u)-1));return v[i]
                return np.array([np.interp(x,u,v[:,k]) for k in range(3)])
            for x in t:
                M=np.eye(4);M[:3,:3]=_m(en(H,'rotation',x,hB));M[:3,3]=en(H,'translation',x,hB);g_=np.radians(np.interp(x/t[-1],[k[0] for k in K],[k[1] for k in K]));D=np.eye(4);D[:3,:3]=_m([np.sin(g_/2),0,0,np.cos(g_/2)]);D[:3,3]=p-D[:3,:3]@p;Z=M@np.linalg.inv(hB)@D@jB;R.append(_q(Z[:3,:3]));T_.append(Z[:3,3])
            R=np.array(R)
            for i in range(1,len(R)):
                if R[i]@R[i-1]<0:R[i]*=-1
            for path,v in(('rotation',R),('translation',np.array(T_))):
                z=c.get((Q,path))
                if z is None:continue
                n=len(g.j['accessors']);g.j['accessors'].append({});mod[n]=v;z['output']=n;z['input']=sm['input']
        g.acc=lambda i:mod[i].copy() if i in mod else viejo(i)
E,C=cz.E,cz.C
import pelos as _pe
def pluma(*a):
    h=_pe._hex;_pe._hex=lambda c:h('#54447c' if c=='#e6dcc4' else c)  # cañón oscuro
    try:return _pe.pluma(*a)
    finally:_pe._hex=h
LADOS=(('L',1),('R',-1))
def fuego(s,p,h,n,L,r,cols,sep=(.02,.02)):
    for c,k,f in cols:FUEGO(s,np.array(p,float),max(2,int(n*k)),(L[0]*k,L[1]*k),r*(.6+.4*k),c,h,sep)
FR=(('#ff3a08',1.,.95),('#ff9a18',.68,1.),('#ffe070',.40,1.))
GR=(('#1f9c34',1.,.85),('#6cf060',.68,1.),('#e0ffb0',.40,1.))
# ------------------------------------------------------------------ Fenrok, lobo del averno
def f_lobo():
    s=Demonio('lobo',{},{PV:(0,1.02,-.62),TM:(0,1.0,-.10),NK:(0,1.10,.60),HD:(0,1.33,.98),AR+'L':(.17,.95,.47),EL+'L':(.19,.66,.41),LE+'L':(.17,.94,-.56),KN+'L':(.21,.60,-.50),TA:(0,1.15,-.9),TB:(0,1.17,-1.4)},'H4','H9')
    s.cuadrupedo(pecho=(.23,.34),vientre=(.13,.17),grupa=(.17,.20),cruz=.10,cuello=(.23,.18),brazo=(.135,.088,.060),pierna=(.150,.086,.048),pata=(.086,.055,.115),corvejon=.075);s.cara('can',.205,.03,.0,.10);fi.YK[0]=.68;T=s.T;Q=lambda V:Qh(s,V)
    s.cola_([(0,1.04,-.78),(0,1.14,-1.0),(0,1.17,-1.25),(0,1.17,-1.5),(0,1.17,-1.7)],[.055,.045,.036,.026,.012],n=9)
    # piel de carbón agrietada: la lava asoma en las patas, el costado y el hocico
    ve=lambda V:vetas(V,.135,.0085,5)
    lu=lambda V,N:np.clip(ve(V)*np.where(Q(V)[:,2]>-.2,.9*(Q(V)[:,1]>-.05)*(Q(V)[:,2]<1.6),np.clip((.86-V[:,1])*5+.35,0,1)),0,1)
    pl=T('hueso','#2a201e','#120d0d','#50302a',esc=.10,rel=.8,rug=.82,mugre=0,luz='#ff5a10',borde2='#7a1c0c');s.modela(pl,paso=.0105,pat=lambda V,N:np.clip(ruido(V,2.),0,1)*.6,pat2=lambda V,N:np.clip((-N[:,1]-.35)*1.5,0,1)*(V[:,1]>.55)*.7,luz=lu,rel=lambda P:.005*np.sin(P[...,0]*37+P[...,1]*29)*np.sin(P[...,2]*33),tris=(5600,3400));s.quijada(pl)
    s.ojo('#ffd050',fuerza=1.,ira=.75,ab=.30);nariz(s,(0,-.08,1.86),(.18,.13,.10),'#0c0808');boca(s,y=-.40,z1=1.35,lengua='#ff6a18');s.luz(bola(s.P(0,-.36,.50),np.array([.25,.10,.30])*s.U,12,7),HD,'#ff6a10',1.)
    di=T('hueso','#efe0c0','#a07c48',esc=.05);fauces(s,di,[(.15,-.40,1.68,2.6),(.06,-.40,1.78,.9),(.21,-.40,1.35,1.3),(.24,-.38,1.1,1.1),(.26,-.36,.9,.9)],[(.13,-.56,1.48,2.2),(.05,-.56,1.54,.8),(.19,-.54,1.2,1.2),(.22,-.52,1.,1.)]);s.garras(T('hueso','#1c1412','#0a0606'),.085,.017,.6)
    # cuernos de carnero en espiral, con brasa en los surcos
    cu=T('hueso','#4a3630','#1c1412','#8c6a50',esc=.09,rel=.8);G_=[]
    for k in(1,-1):
        E_t=[]
        for a in np.linspace(0,1,22):
            th=1.5+a*4.6;r=(.92-.45*a);E_t.append(s.P(k*(.66+.95*a**1.1),.32+r*np.sin(th),-.62+r*np.cos(th)*1.05))
        E_t=corta([s.P(k*.30,.52,-.30),s.P(k*.42,.95,-.42)]+E_t,34);t=np.linspace(0,1,34);G_.append(tubo(E_t,(np.interp(t,[0,.12,.6,1],[.25,.27,.19,.012])*(1+.10*np.abs(np.sin(t*46))))*s.U,12))
    s.pieza('cuernos',une(*G_),cu,s.rig(HD),1100,1.3)
    # melena negra de puntas encendidas y crin de fuego
    ra=lambda p,n:np.array([n[0]*.9,n[1]*.3-.55,-.9]);s.tonos('#120c0c','#4c1c10',80);s.tonos('#241210','#c8481a',80,'c',4)
    mel=lambda V,N:(V[:,2]>.18)&(V[:,1]>.62)&(Q(V)[:,2]<.10)&(N[:,1]>-.75)
    s.manto(mel,820,(.17,.30),None,.085,.42,'m',fl=ra,cae=.18);s.manto(mel,360,(.18,.30),None,.060,.60,'c',fl=ra,cae=.10);s.manto(lambda V,N:(V[:,2]<=.20)&(V[:,1]>.86)&(N[:,1]>-.1)&(V[:,2]>-.85),420,(.12,.22),None,.075,.35,'m',cae=.12);s.manto(lambda V,N:(V[:,1]<.62)&(V[:,1]>.28)&(N[:,2]<-.2),150,(.09,.16),None,.05,.35,'m',fl=lambda p,n:np.array([0,-.8,-.8]))
    llama_lomo(s,cresta_(s,.82,-.55,15),(.18,.36),FR,n=2,r=.046)
    for i,k in((2,.6),(3,.8),(4,.95),(5,1.05),(6,1.15),(7,1.25)):fuego(s,s.Qc[i]-[0,.02,0],TB,3,(.14*k,.30*k),.040*k,FR,(.02,.02))
    # grilletes partidos: ya rompió su cadena
    hi=T('hierro','#5c504a','#2a2220','#a04c20')
    for h in(EL,KN):
        for q,sg in LADOS:
            c=s.pies[h]*[sg,1,1];z=c[2]-s.dat[2]*.35;y=.205;r=.082;P_=[np.array([c[0]+r*np.sin(a),y,z+(.0 if h==EL else -.02)+r*1.1*np.cos(a)]) for a in np.linspace(0,2*pi,18,endpoint=False)];w=s.pesa(np.array(P_)).mean(0);W=lambda V,w=w:np.tile(w,(len(V),1));s.pieza('aro'+h+q,tubo(P_,.021,8,True),hi,W,130)
            if h==EL or q=='L':b=P_[3 if h==EL else 6];e_=np.array([[b[0]+sg*(.02+.012*i),y-.012-.034*i,b[2]+.004*i] for i in range(5)]);s.pieza('cad'+h+q,eslabones(e_,.017,.0050),hi,W,260)
    P_,c,ax=s.collar_(hi,.18,.030,1.16,'collar',300,hi,11,.11)
    s.muerde(s.P(0,-.40,.15),Idle=[(0,4),(.5,9),(1,4)],Walk=[(0,6),(.5,10),(1,6)],Run=[(0,14),(.5,22),(1,14)],Attack=[(0,6),(.3,40),(.5,44),(.62,4),(1,5)],Hit=[(0,5),(.3,26),(1,5)],Death=[(0,5),(.3,30),(1,20)],SpecialSkill=[(0,5),(.25,12),(.36,38),(.8,36),(1,5)]);s.fin()
# ------------------------------------------------------------------ Cernun, astado maldito
def craneo_():
    """Calavera de ciervo: caja estrecha, cuencas hundidas, morro largo y hueco nasal."""
    q=[E((0,.24,-.10),(.46,.46,.56),.2),C((0,.20,.25),(0,-.30,1.55),.40,.17,.22,(.86,.95,1)),C((.13,-.30,1.35),(.10,-.42,2.05),.10,.075,.12,m=1),C((.24,.44,.42),(.46,.24,.28),.09,.12,.09,m=1),C((.44,.02,.48),(.30,-.22,1.10),.10,.08,.09,m=1),C((.42,.10,.12),(.44,-.04,.50),.07,.09,.07,m=1),
       E((.40,.13,.40),(.19,.18,.20),.05,1,1),E((.0,-.20,1.82),(.10,.13,.34),.05,0,1),E((.36,-.16,.10),(.12,.16,.26),.06,1,1),E((.0,-.55,.9),(.13,.16,.75),.06,0,1)]
    return q,[C((.30,-.10,-.02),(.27,-.52,.08),.09,.10,.08,m=1),C((.27,-.52,.08),(.09,-.66,1.40),.10,.07,.08,m=1),C((.09,-.66,1.35),(.06,-.62,1.92),.085,.06,.08,m=1)],[((.33,.13,.42),.085)]
cz.craneo_=craneo_
def f_ciervo():
    s=Demonio('ciervo',{},{PV:(0,1.78,-.80),TM:(0,1.70,-.10),NK:(0,1.86,.92),HD:(0,2.74,1.62),AR+'L':(.21,1.52,.72),EL+'L':(.225,1.10,.60),LE+'L':(.20,1.58,-.84),KN+'L':(.235,1.08,-.70),TA:(0,1.92,-1.28)},'H4','H9')
    s.cuadrupedo(pecho=(.25,.36),vientre=(.17,.21),grupa=(.22,.25),cruz=.13,cuello=(.25,.140),brazo=(.140,.078,.044),pierna=(.175,.088,.044),pata=(.07,.075,.075),dedos='casco',corvejon=.115);s.cara('craneo_',.265,.02,.0,.22);fi.YK[0]=1.12;T=s.T;Q=lambda V:Qh(s,V);yv=s.yc-.02
    s.mus(EL,E_((.215,.66,.625),(.062,.085,.066),.04,1));s.cola_([(0,1.76,-.90),(0,1.84,-1.08),(0,1.76,-1.26)],[.075,.055,.022],n=4)
    s.mus(TM,E_((.30,yv,-.02),(.205,.235,.30),.05,1,1))   # costados abiertos
    dentro=lambda V:np.exp(-((V[:,2]+.02)/.27)**4-((V[:,1]-yv)/.22)**4)*(np.abs(V[:,0])<.19)*(np.abs(V[:,0])>.03)
    hu=T('hueso','#d8ccac','#94835c','#4c4430',esc=.13,rel=.7,rug=.7,mugre=.2,borde2='#1a140e')
    pl=T('pelaje','#2c2418','#17130d','#4c4a28',esc=.12,rel=.7,mugre=.2,hueco=.45,luz='#46e83c',borde2='#0e1408');cab=lambda V:np.clip((s.lado(V))*9,0,1)
    s.modela(pl,paso=.0125,fino=.0062,corte=.90,pat=lambda V,N:np.clip(ruido(V,1.4),0,1)*.5+np.clip((V[:,1]-1.9)*2,0,1)*np.clip(N[:,1],0,1)*.6,pat2=lambda V,N:dentro(V),luz=lambda V,N:np.clip(dentro(V)*np.clip(1.15-np.abs(V[:,0])/.11,0,1)*.9+vetas(V,.20,.0075,6)*(np.sin(V[:,1]*7+V[:,2]*6)>-.1)*(V[:,1]<1.5)*(1-dentro(V)),0,1),tris=(6000,2800))
    # la cabeza lleva hueso: se cambia el material del trozo de la cabeza
    o=s.pr[-1][0];o.data.materials.clear();o.data.materials.append(hu);q=Q(s.V[s.ncab:]);V_=q;cu_=np.exp(-(((np.abs(V_[:,0])-.36)/.15)**2+((V_[:,1]-.13)/.15)**2+((V_[:,2]-.42)/.17)**2)**2)+np.exp(-((V_[:,0]/.10)**2+((V_[:,1]+.20)/.13)**2+((V_[:,2]-1.82)/.32)**2)**2);bordea(o,np.clip(cu_,0,1),'borde2');bordea(o,np.clip(np.sin(V_[:,2]*9+3*V_[:,0])*.4+(V_[:,1]<-.1)*.3,0,1))
    s.quijada(hu)
    for k in(1,-1):s.luz(bola(s.P(k*.29,.12,.36),[.021]*3,12,8),HD,'#a8ff70',1.)
    di=T('hueso','#e8dcb8','#9c8450',esc=.05);G_=[]
    for k in(1,-1):
        for i in range(6):z=.62+i*.125;b=s.P(k*(.265-.013*i),-.235-.045*i,z);G_.append(tubo([b,b+s.RG@np.array([0,-.10,0])*s.U],[.017,.013],6))
    s.pieza('muelas',une(*G_),di,s.rig(HD),260);s.pieza('incis',une(*[tubo([s.P(x*.055,-.60,1.90),s.P(x*.07,-.52,2.03)],[.010,.006],5) for x in(-1.5,-.5,.5,1.5)]),di,s.rig(MAND),70)
    # costillas y corazón verde
    G_=[]
    for z in np.linspace(-.27,.25,7):
        for k in(1,-1):
            ry=.265-.10*abs(z);rx=.215-.05*abs(z+.02);G_.append(tubo(corta([(k*rx*np.sin(a)*1.02,yv+ry*np.cos(a),z-.05*np.sin(a)) for a in np.linspace(.25,2.75,9)],12),np.interp(np.linspace(0,1,12),[0,.5,1],[.022,.019,.011]),8))
    s.pieza('costillas',une(*G_),hu,s.rig(TM),1300);s.luz(bola([0,yv-.02,-.02],[.115,.125,.15],14,10),lambda V:s.pesa(V),'#58ff48',1.)
    # astas enormes con musgo y puntas encendidas
    as_=T('hueso','#8c7a58','#463a26','#c8b88c',esc=.10,rel=.9,rug=.75);mu=T('pelaje','#4c6c24','#24380f','#8cae3c',esc=.06,rel=.9,mugre=0);G_=[];TP=[];MU=[];ENT=[]
    for k in(1,-1):
        o_=s.P(k*.24,.56,-.02);B_=corta([o_,o_+[k*.16,.16,-.12],[k*.46,3.28,1.12],[k*.80,3.68,1.10],[k*.92,4.10,1.30],[k*.74,4.42,1.52]],26);G_.append(tubo(B_,np.interp(np.linspace(0,1,26),[0,.1,.5,1],[.066,.050,.040,.006]),10));TP.append(B_[-1])
        for i,d,L in((2,(.15,.45,1.),.42),(7,(.05,.75,.75),.52),(12,(.35,1.,.35),.55),(15,(.75,.5,-.45),.42),(18,(.6,.9,.3),.38),(21,(-.6,.8,-.2),.30)):
            d=np.array([k*d[0],*d[1:]]);d/=np.linalg.norm(d);b=B_[i];C=corta([b,b+d*L*.45+[0,-.03,.02],b+d*L*.8+[0,.02,0],b+d*L+[0,.09,0]],9);G_.append(tubo(C,np.interp(np.linspace(0,1,9),[0,.5,1],[.036,.027,.004]),8));TP.append(C[-1])
        for i in range(3,21,2):MU.append(bola(B_[i]+[0,.018,0],[.050,.030,.055],8,5))
        for i in(8,11,14,17):ENT.append((B_[i],s.rg.uniform(.35,.7)))
    s.pieza('astas',une(*G_),as_,s.rig(HD),2300,1.2);s.pieza('musgo_a',une(*MU),mu,s.rig(HD),360)
    for p in TP:fuego(s,p-[0,.035,0],HD,4,(.09,.19),.024,GR,(.008,.008))
    s.pieza('lianas_a',une(*[tubo(corta([b,b+[s.rg.normal(0,.03),-L*.5,s.rg.normal(0,.03)],b+[s.rg.normal(0,.05),-L,s.rg.normal(0,.04)]],8),np.linspace(.009,.003,8),4) for b,L in ENT]),mu,s.rig(HD),260)
    # crin de liquen, musgo en el lomo y cascos rotos
    s.tonos('#1c1a10','#4c4424',80);s.tonos('#26380f','#86a83c',80,'g',4,ralo=.5);nk=lambda V,N:(V[:,2]>.55)&(V[:,1]>1.45)&(Q(V)[:,2]<np.where(Q(V)[:,1]<-.1,.02,-.38))
    s.manto(nk,820,(.16,.30),None,.080,.30,'m',fl=lambda p,n:np.array([n[0]*.5,-1,-.4]),cae=.3);s.manto(lambda V,N:nk(V,N)&(N[:,1]>-.2),220,(.16,.34),None,.055,.42,'g',fl=lambda p,n:np.array([n[0]*.5,-1,-.3]),cae=.35);s.manto(lambda V,N:(N[:,1]>.35)&(V[:,1]>1.6)&(V[:,2]<.6),330,(.12,.26),None,.070,.30,'g',fl=lambda p,n:np.array([n[0]*1.4,-.6,-.6]),cae=.35);s.manto(lambda V,N:(V[:,1]<1.42)&(V[:,1]>1.05)&(V[:,2]>.35)&(N[:,1]<.2),170,(.14,.28),None,.055,.2,'g',fl=lambda p,n:np.array([0,-1,-.1]),cae=.2);s.manto(lambda V,N:(V[:,1]<.34)&(V[:,1]>.16),150,(.08,.13),None,.045,.4,'m',fl=lambda p,n:np.array([n[0],-1.,n[2]]))
    s.cascos(T('hueso','#3c3022','#171109','#6c5c3c',esc=.08),.074,.120);s.setas_=[]
    G_=[];S_=[]
    for z,x in((.42,.10),(.30,-.13),(-.48,.12),(-.62,-.10),(-.36,-.15),(.12,.14),(-.75,.03)):
        a=np.arctan2(x,.2);p,d=s.anillo_(z,a);h=s.rg.uniform(.06,.11);G_.append(tubo([p-d*.02,p+d*h*.6+[0,.01,0],p+[0,h,0]+d*.02],[.014,.011,.010],6));S_.append(bola(p+[0,h,0]+d*.02,[h*.62,h*.34,h*.62],10,6))
    s.pieza('tallos',une(*G_),hu,s.rig(TM),200);s.luz(une(*S_),lambda V:s.pesa(V),'#74e858',.75)
    s.muerde(s.P(0,-.12,.02),Idle=[(0,5),(.5,8),(1,5)],Walk=[(0,5),(1,5)],Run=[(0,10),(.5,15),(1,10)],Attack=[(0,5),(.35,26),(.6,22),(1,5)],Hit=[(0,5),(.3,24),(1,5)],Death=[(0,5),(.4,28),(1,18)],SpecialSkill=[(0,5),(.3,30),(.8,28),(1,5)]);s.fin()
# ------------------------------------------------------------------ Corvax, cuervo de las dos lenguas
def f_cuervo():
    s=Demonio('cuervo',{},{PV:(0,.62,-.30),TM:(0,.68,.0),NK:(0,.82,.25),HD:(.0,1.04,.50),AR+'L':(.18,.84,.10),EL+'L':(.64,.86,.10),LE+'L':(.10,.45,-.12),KN+'L':(.10,.30,-.14),TA:(0,.6,-.5)},'H1');s.hx=.2;s.yc=.68;s.py=.24;T=s.T;s.dat=(.05,.03,.1,3);fi.YK[0]=.36
    s.cuello_=(.30,.9)
    s.mus(TM,E_((0,.70,.10),(.215,.235,.34),.12),C_((0,.70,.10),(0,.60,-.45),.20,.085,.12,(1.05,1,1)),E_((0,.74,.28),(.17,.18,.20),.10))
    s.mus(AR,C_((.10,.80,.12),(.42,.90,.16),.080,.050,.06,(1,1,1),1),C_((.42,.90,.16),(.80,.89,.10),.048,.040,.03,(1,1,1),1),C_((.80,.89,.10),(1.22,.88,.13),.040,.028,.03,(1,1,1),1),C_((1.22,.88,.13),(1.60,.87,.02),.028,.012,.03,(1,1,1),1))
    s.mus(LE,C_((.11,.52,-.06),(.10,.33,-.14),.088,.050,.05,(1,1,1.15),1));s.mus(KN,C_((.10,.34,-.14),(.10,.17,-.15),.032,.022,.02,(1,1,1),1),C_((.10,.17,-.15),(.10,.045,-.03),.022,.020,.02,(1,1,1),1))
    for a in(-.55,0,.55):s.mus(KN,C_((.10,.035,-.02),(.10+.16*np.sin(a),.022,-.02+.16*np.cos(a)),.020,.014,.015,(1,1,1),1))
    s.mus(KN,C_((.10,.035,-.03),(.10,.022,-.14),.018,.013,.015,(1,1,1),1))
    A=np.array;cab=((A([.185,1.09,.47]),.30,.178,1),(A([-.195,.98,.56]),-.36,.165,-1))
    for O,gy,U,k in cab:s.mus(NK,C_((k*.03,.80,.24),tuple((A([0,.82,.26])+O)/2+[k*.05,.01,-.02]),.135,.110,.06),C_(tuple((A([0,.82,.26])+O)/2+[k*.05,.01,-.02]),tuple(O-[0,.02,.03]),.110,.095,.05))
    # sin cabeza central: las dos salen del cuello partido
    cz.nada=lambda:([E((0,-1.2,-1.2),(.5,.5,.5),.3)],None,[]);s.cara('nada',.15,0,0)
    pl=T('goma','#15111c','#08060c','#2c2440',esc=.05,rel=.5,rug=.7,mugre=0,luz='#a040ff');zc=T('escamas','#3c3644','#1a1620','#645c74',esc=.03,rel=.9,metal=0,mugre=0)
    s.modela(pl,paso=.0085,fino=.008,corte=.72,luz=lambda V,N:vetas(V,.10,.0055,4)*(V[:,1]<.36)*.9*(V[:,1]>.03),tris=(3600,900))
    bl=[('#0c0a12','#2c2640'),('#100c18','#3a3054'),('#0a080e','#221c34'),('#14101e','#4a3c6c')];pr=[('#0a080e','#241c38'),('#0c0a14','#5c34a0'),('#08060c','#1c1630'),('#0e0a18','#7c48d0')]
    s.at.pon('r0',pluma(128,384,*pr[0],s.rg),0,128) if 0 else None
    s.U=50. # sin zona de ojos en el cuerpo: las dos cabezas van aparte
    for i,(a,b) in enumerate(bl):s.at.pon('e%d'%i,pluma(128,384,a,b,s.rg),i*128,512)
    s.nk['e']=4;plumas(s,lambda V,N:(V[:,1]>.44)&(np.abs(V[:,0])<.26)&(V[:,2]<.70),1000,(.12,.20),bl,'e',.075,.16,lambda p,n:A([n[0]*.25,-.35,-1]),512,.03)
    plumas(s,lambda V,N:(V[:,1]>.36)&(V[:,1]<=.50)&(np.abs(V[:,0])<.26),130,(.08,.14),None,'e',.055,.25,lambda p,n:A([n[0]*.4,-1,-.2]),512,.04)
    pn=T('hueso','#2a2430','#0c0a10','#5c5468',esc=.10,rel=.5,rug=.35,mugre=0);hu=T('hueso','#d8d0c4','#8c8070','#4c4254',esc=.12,rel=.7,rug=.6,mugre=.1);ng=T('hueso','#241c16','#0c0a08')
    cr=T('goma','#15111c','#08060c','#a59a88',esc=.05,rel=.8,rug=.75,mugre=0,borde2='#060408',luz='#a040ff');Q3=lambda V:(V-s.O)@s.RG/s.U
    for n,(O,gy,U,k) in enumerate(cab):
        s.otra('karasu',HD,U,O,cr,.10 if n==0 else .02,gy,None,None,1500,paso=.0062,pat=lambda V,N:np.clip((Q3(V)[:,2]-.34+.45*np.clip(Q3(V)[:,1]-.2,0,1))*9+ruido(V,6.)*.8,0,1)*(Q3(V)[:,1]>-.40),pat2=lambda V,N:np.clip(2.4-np.sqrt(((np.abs(Q3(V)[:,0])-.47)/.20)**2+((Q3(V)[:,1]-.17)/.20)**2+((Q3(V)[:,2]-.50)/.26)**2)*1.5,0,1),luz=lambda V,N:vetas(V,.075,.0035,8)*(Q3(V)[:,1]>.22)*(Q3(V)[:,2]>.0)*(np.sin(V[:,0]*60+V[:,1]*50)>-.2));P=s.P;V2,N2=s.V2,s.N2
        # máscara de calavera sobre el pico y la frente
        S_=[(.30,.30,.48,.42),(.62,.22,.40,.40),(.90,.14,.29,.30),(1.25,.10,.21,.235),(1.65,.02,.15,.185),(2.05,-.13,.09,.12),(2.32,-.34,.03,.05),(2.38,-.44,.006,.012)]
        an=lambda sg:[[P(w*np.sin(h),y+hh*np.cos(h)*(1 if np.cos(h)>0 else .35),z) for h in np.linspace(0,2*pi,24,endpoint=False)] for z,y,w,hh in sg];s.pieza('pico%d'%n,anillos(an(S_)[::-1]),hu,s.rig(HD),420,1.4)
        ab=.30 if n==0 else .12;b_=[(z*np.cos(ab*.7),-.24-z*np.sin(ab*.7),w,h) for z,w,h in((.35,.30,.16),(.80,.23,.14),(1.3,.15,.10),(1.75,.08,.06),(1.98,.01,.01))];s.pieza('picob%d'%n,anillos(an(b_)[::-1]),pn,s.rig(HD),240,1.3)
        L_=[P(0,-.16,.5),P(0,-.20-.25*ab,1.1),P(0,-.18-.6*ab,1.6)];L2=[[L_[2],P(j*.10,-.16-.7*ab,1.95),P(j*.22,-.02-.7*ab,2.25)] for j in(1,-1)];s.pieza('lengua%d'%n,une(tubo(L_,[.018,.014,.010],7),*[tubo(corta(x,6),np.linspace(.009,.002,6),5) for x in L2]),T('goma','#8c34c8','#4c1478',rug=.25,mugre=0),s.rig(HD),150)
        for j in(1,-1):
            for x,y,z,r in((.46,.20,.42,.105),(.34,.46,.52,.060)):s.luz(bola(P(j*x,y,z),[r*U]*3,12,8),HD,'#e08cff',1.);s.pieza('ceja%d%d%d'%(n,j,r*1e3),tubo([P(j*(x-.16),y+r*.55,z+.16),P(j*(x-.02),y+r*1.35,z+.06),P(j*(x+.10),y+r*1.1,z-.14)],A([.05,.075,.02])*U,7),hu,s.rig(HD),60)
        s.manto(lambda V,N:((((V-s.O)@s.RG/s.U)[:,2]<.25)|(((V-s.O)@s.RG/s.U)[:,1]<-.45))&(((V-s.O)@s.RG/s.U)[:,2]<.40)&((((V-s.O)@s.RG/s.U)[:,2]<.05)|(((V-s.O)@s.RG/s.U)[:,1]<-.4)),300,(.075,.14),None,.052,.24,'e',fl=lambda p,n_:s.RG@A([0,-.25,-1.]),sobre=(V2,N2,HD),cae=.03)
        s.manto(lambda V,N:(((V-s.O)@s.RG/s.U)[:,1]>.55)&(((V-s.O)@s.RG/s.U)[:,2]<.45),34,(.13,.22),None,.045,.75,'e',fl=lambda p,n_:s.RG@A([n_[0]*.5,.45,-1.]),sobre=(V2,N2,HD))
        cu=[[P(j*.24,.90,.10),P(j*.42,1.35,.02),P(j*.60,1.75,-.30),P(j*.58,2.05,-.72)] for j in(1,-1)];s.pieza('cuer%d'%n,une(*[tubo(corta(c,14),np.interp(np.linspace(0,1,14),[0,.5,1],[.15,.10,.01])*U,9) for c in cu]),ng,s.rig(HD),260)
    s.vuelve()
    # alas: tres filas de plumas por cada cara; las primarias acaban en jirones violeta
    for i,(a,b) in enumerate(pr):s.at.pon('r%d'%i,pluma(128,384,a,b,s.rg),i*128,128)
    s.nk['r']=4;Wn=lambda x:s.pesa(x[None])[0]
    for k in(1,-1):
        B=corta([(k*.20,.86,.12),(k*.42,.90,.14),(k*.80,.89,.08),(k*1.22,.88,.11),(k*1.60,.87,.02)],40)
        for pre,n,L0,L1,an,dy in(('r',26,.62,.88,.135,.0),('e',30,.34,.46,.105,.016),('e',28,.18,.26,.085,.030),('e',30,.12,.17,.070,.046)):
            for i,t in enumerate(np.linspace(0,1,n)):
                an_=np.interp(t,[0,.45,.75,1],[-1.75,-1.52,-1.05,-.32]);d=A([k*np.cos(an_),0,np.sin(an_)]);l=(L0+(L1-L0)*np.sin(t*pi*.75))*s.rg.uniform(.93,1.06);b=B[int(t*39)]
                for c in((1,-1) if dy else (1,)):p=b-d*(.03 if dy<.04 else .065)+[0,c*dy+.003*(i%2),0];s.ca.carta(np.array([p,p+d*l*.35,p+d*l*.7-[0,.015,0],p+d*l-[0,.05,0]]),np.cross(d,[0,1,0]),[an*.55,an,an,an*.85],s._m(pre),Wn(b+d*.05),p-A([0,.2*c,0]))
    s.garrasalas=[s.pieza('uña%d'%k,tubo([(k*1.22,.89,.13),(k*1.25,.92,.22),(k*1.27,.89,.31)],[.020,.015,.001],8),ng,s.rig(AR),60) for k in(1,-1)]
    w=Wn(A([0,.56,-.75]))
    for f,(n,L,y,sp) in enumerate(((9,.62,.585,.62),(8,.50,.605,.50),(7,.34,.625,.42))):
        for i,x in enumerate(np.linspace(-1,1,n)):p=A([x*.055,y,-.42]);d=A([x*sp,-.10,-1]);d/=np.linalg.norm(d);l=L*(1-.18*abs(x));s.ca.carta(np.array([p,p+d*l*.5,p+d*l]),np.cross(d,[0,1,0]),[.07,.115,.10],s._m('r' if f<2 else 'e'),w,p-[0,.2,0])
    for h,q,sg in((KN,'L',1),(KN,'R',-1)):s.pieza('gar'+q,une(*[tubo([(sg*.10+.155*np.sin(a),.024,-.02+.155*np.cos(a)),(sg*.10+.19*np.sin(a),.040,-.02+.19*np.cos(a)),(sg*.10+.235*np.sin(a),.004,-.02+.235*np.cos(a))],[.014,.012,.001],7) for a in(-.55,0,.55,pi)]),ng,s.rig(h),200)
    # humo de sombra en el lomo y colgante con un ojo robado
    llama_lomo(s,cresta_(s,.18,-.38,10),(.07,.15),(('#5a1cb0',1.,.75),('#b060ff',.6,1.)),r=.020)
    or_=T('hierro','#b08c3c','#5c4418','#e8cc7c');R=[A([.150*np.sin(a),.80-.10*np.cos(a),.33+.15*np.cos(a)]) for a in np.linspace(0,2*pi,30,endpoint=False)];s.pieza('collar',tubo([A([.0,.80,.24])+A([.215*np.sin(a),-.10*np.cos(a)-.02,.255*np.cos(a)]) for a in np.linspace(0,2*pi,34,endpoint=False)],.010,6,True),or_,s.rig('H0'),200);s.pieza('engaste',bola([0,.655,.500],[.052,.056,.020],14,8),or_,s.rig('H0'),120);s.luz(bola([0,.655,.513],[.032,.038,.016],12,8),'H0','#d070ff',1.);s.fin()
# ------------------------------------------------------------------ Aspidra, víbora de tres cabezas
def f_vibora():
    s=Demonio('vibora',{},{PV:(0,.30,-1.5),TM:(0,.30,.8),NK:(0,.30,3.05),HD:(0,.40,3.93)},'H51','H52');s.hx=.3;s.yc=.30;s.py=.28;T=s.T;A=np.array;fi.YK[0]=-9
    zj=A([s.Hj['H%d'%i][2] for i in range(49)])
    def pesa(V,tau=0,quita=()):
        V=np.asarray(V,float);z=np.clip(V[:,2],zj[0],zj[-1]);i=np.clip(np.searchsorted(zj,z)-1,0,47);f=(z-zj[i])/(zj[i+1]-zj[i]);W=np.zeros((len(V),s.M));r=np.arange(len(V));id_=A([s.N.index('H%d'%k) for k in range(49)]);W[r,id_[i]]=1-f;W[r,id_[i+1]]+=f;c=np.clip((V[:,2]-3.42)/.34,0,1);c=(c*c*(3-2*c))[:,None];return W*(1-c)+s.hueso('H51')*c
    s.pesa=pesa
    z_=[-4.20,-3.7,-3.0,-2.0,-.8,.6,1.8,2.7];r_=[.018,.07,.14,.215,.285,.315,.285,.235];Z=np.linspace(-4.2,2.7,30);R=np.interp(Z,z_,r_)
    for a,b,r0,r1 in zip(Z[:-1],Z[1:],R[:-1],R[1:]):s.mus(TM,C_((0,r0*.92,a),(0,r1*.92,b),r0,r1,.02,(1.06,.94,1)))
    lat=lambda k:corta([(k*.05,.22,2.45),(k*.20,.23,2.85),(k*.50,.24,3.22),(k*.70,.30,3.55),(k*.72,.38,3.84)],12)
    for k in(1,-1):
        Q=lat(k);r=np.interp(np.linspace(0,1,12),[0,.3,1],[.20,.165,.105])
        for i in range(11):s.mus(NK,C_(tuple(Q[i]),tuple(Q[i+1]),r[i],r[i+1],.03))
        s.mus(NK,E_((k*.70,.29,3.52),(.245,.045,.27),.07))
    s.mus(NK,C_((0,.22,2.6),(0,.27,3.35),.235,.150,.05),C_((0,.27,3.35),(0,.39,3.86),.150,.125,.05),E_((0,.31,3.44),(.36,.052,.36),.08))
    s.mus(AR,E_((.08,.30,0),(.05,.05,.05),.02,1));s.cara('serpiente',.255,.03,.02,.06);es=T('escamas','#33451c','#141e0c','#8c8048',esc=.085,rel=1.,rug=.34,metal=0,mugre=.12,borde2='#12160a',luz='#b8ff28')
    bajo=lambda V,N:np.clip((-N[:,1]-.25)*2.2,0,1)
    rombo=lambda V,N:np.clip(1.3-np.abs(np.abs((V[:,2]*1.7)%1-.5)*2+np.abs(V[:,0])*3.2-.92)*5,0,1)*(N[:,1]>.0)
    def marca(V,N):
        o=np.zeros(len(V))
        for cx,cz_,m in((0,3.44,1.),(.70,3.52,.70),(-.70,3.52,.70)):
            for j in(1,-1):d=np.hypot(V[:,0]-cx-j*.16*m,(V[:,2]-cz_)*.8);o=np.maximum(o,np.clip(1.5-np.abs(d-.075*m)/(.018*m),0,1));o=np.maximum(o,(d<.026*m)*1.)
        return o*(V[:,2]>3.2)*(np.abs(N[:,1])>.35)
    s.modela(es,paso=.0135,fino=.0085,corte=.02,pat=bajo,pat2=lambda V,N:rombo(V,N)+np.clip(N[:,1]-.8,0,1)*.6+np.clip((np.sin(V[:,2]*52)-.72)*4,0,1)*np.clip(-N[:,1]*2-.3,0,1)*.9,luz=lambda V,N:np.clip(marca(V,N)+vetas(V,.27,.0085,5)*(np.sin(V[:,2]*4)>.1)*(N[:,1]<.45)*(V[:,2]<2.9)*.9,0,1),rel=lambda P:.014*np.abs(np.sin(P[...,2]*26+.8))*(P[...,1]<.16),tris=(7600,4600))
    me=lambda V,N:np.ones(len(V))*.8;di=T('hueso','#f0e6c4','#b09c60',esc=.05);cn=T('hueso','#3c3420','#161208','#8c7c4c',esc=.10,rel=.8)
    def remate(n,mb):
        P=s.P;U=s.U;s.ojo('#eaff50','v',1.,ira=.62,ab=.55)
        s.pieza('colmillos%d'%n,une(*[tubo([P(k*.24,-.16,1.02),P(k*.25,-.48,1.12),P(k*.24,-.84,1.02)],A([.070,.055,.003])*U,8) for k in(1,-1)],*[tubo([P(k*.20,-.32,.98),P(k*.20,-.10,1.0)],A([.036,.002])*U,6) for k in(1,-1)]) if 0 else une(*[tubo([P(k*.22,-.14,1.00),P(k*.23,-.50,1.12),P(k*.22,-.88,1.00)],A([.075,.058,.003])*U,8) for k in(1,-1)]),di,s.rig(HD),130)
        s.pieza('dbajo%d'%n,une(*[tubo([P(k*x,-.34,z),P(k*x*.98,-.12,z+.02)],A([.038,.002])*U,6) for k in(1,-1) for x,z in((.20,.92),(.26,.70),(.30,.48))]),di,s.rig(mb),110)
        s.pieza('gota%d'%n,bola(P(0,-.22,.45),A([.30,.10,.52])*U,14,8),T('goma','#8c2450','#3c0c24',rug=.2,mugre=0),s.rig(HD),90);s.pieza('garg%d'%n,bola(P(0,-.30,.42),A([.28,.08,.52])*U,14,8),T('goma','#8c2450','#3c0c24',rug=.2,mugre=0),s.rig(mb),90)
        t0=[P(0,-.24,.6),P(0,-.26,1.2),P(0,-.22,1.65)];s.pieza('lengua%d'%n,une(tubo(t0,A([.05,.045,.035])*U,6),*[tubo([t0[2],P(j*.10,-.18,1.90),P(j*.24,-.06,2.12)],A([.034,.022,.004])*U,5) for j in(1,-1)]),T('goma','#141014','#080608',rug=.3),s.rig(mb),90)
        G_=[tubo(corta([P(k*x,y,z),P(k*(x+.10),y+a*.5,z-.35),P(k*(x+.12),y+a,z-l)],10),np.interp(np.linspace(0,1,10),[0,.5,1],[r,r*.7,.02])*U,8) for k in(1,-1) for x,y,z,a,l,r in((.26,.36,.28,.75,1.10,.13),(.48,.18,.02,.30,.85,.09),(.52,-.06,-.05,.05,.65,.07))];s.pieza('cuernos%d'%n,une(*G_),cn,s.rig(HD),620)
        s.pieza('nariz%d'%n,tubo([P(0,.18,1.12),P(0,.34,1.24),P(0,.54,1.20)],A([.10,.07,.004])*U,7),cn,s.rig(HD),50)
    s.quijada(es,pat=me);remate(0,MAND)
    for n,k in((1,1),(2,-1)):
        s.otra('serpiente',HD,.205,(k*.72,.405,3.90),es,.06,k*.16,None,None,1700,pat2=lambda V,N:np.clip(N[:,1]-.5,0,1)*.8,paso=.0075);o=s.pr[-1];s.pr[-1]=(o[0],s.rig(MAND),*o[2:]);bordea(o[0],np.ones(len(o[0].data.vertices))*.8);remate(n,MAND)
    s.vuelve()
    # quilla de escudos y espinas
    s.escudos(lambda V,N:(N[:,1]>.35)&(V[:,2]<3.3)&(V[:,2]>-3.7),T('escamas','#4c6020','#1c280e','#b8c060',esc=.05,rel=.6,rug=.35,metal=0,mugre=.1),lambda p:.05+.10*min(1,(p[2]+4.2)/2.5),lambda p:.022+.050*min(1,(p[2]+4.2)/2.5),.105,.18,.25,n=460,tris=6)
    G_=[]
    for z in np.linspace(-3.9,2.9,34):r=np.interp(z,z_+[3.0],r_+[.23]);y=r*1.78 if z<2.6 else .43;h=.05+.13*np.interp(z,[-4,-1,1.5,3],[.2,1,1,.7]);G_.append(tubo([(0,y-.03,z),(0,y+h*.6,z-h*.35),(0,y+h,z-h*1.0)],[.026+.02*h/.2,.018,.001],7,plano=.6,arr=(1,0,0)))
    s.pieza('espinas',une(*G_),cn,s.rig(TM),900)
    s.pieza('cascabel',une(*[bola([0,.045,-4.18-.045*i],[.046-.004*i,.044-.004*i,.030],10,6) for i in range(6)]),di,s.rig(TM),260)
    s.muerde((0,.32,3.94),Idle=[(0,10),(.25,6),(.5,18),(.75,8),(1,10)],Walk=[(0,10),(.5,14),(1,10)],Run=[(0,16),(.5,20),(1,16)],Attack=[(0,10),(.3,52),(.5,55),(.62,6),(1,10)],Hit=[(0,10),(.3,34),(1,10)],Death=[(0,10),(.3,40),(1,24)],SpecialSkill=[(0,10),(.3,46),(.85,44),(1,10)]);s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
