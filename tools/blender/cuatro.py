# Doce cuadrúpedos: felinos, oso, hiena, sabueso infernal, rinoceronte, mamut, bisonte, hipopótamo, corcel y erizo.
from fiera import *
import fiera as fi
def base(id,nom,U,sube=.05,pasa=.04,gi=0.,**k):
    s=Fiera(id);s.cuadrupedo(**k);s.cara(nom,U,sube,pasa,gi);fi.YK[0]=s.J[EL+'L'][1]+.02;return s
def boca(s,abre=.0,ancho=.26,y=-.36,z0=.35,z1=1.15,lengua='#a03c40'):
    s.pieza('paladar',bola(s.P(0,y+.02,(z0+z1)/2),np.array([ancho,.10,(z1-z0)/2])*s.U,14,8),s.T('goma','#4c1418','#240609',rug=.3),s.rig(s.hd),70);s.pieza('lengua',tubo([s.P(0,y-.02,z0),s.P(0,y+.02,(z0+z1)/2),s.P(0,y-.04,z1)],np.array([.17,.17,.08])*s.U,9,plano=.35,arr=(0,0,1)),s.T('goma',lengua,'#64181c',rug=.25),s.rig(s.mb),70)
def nariz(s,p,r,col='#1c1414'):s.pieza('trufa',bola(s.P(*p),np.array(r)*s.U,16,10),s.T('goma',col,'#0c0808',rug=.28,mugre=0),s.rig(s.hd),110)
def fauces(s,di,sup,inf):
    dientes(s,sup,di,.17,.055,s.rig(HD),-1);dientes(s,inf,di,.17,.055,s.rig(MAND))
def bigotes(s,n=5,z=1.2,L=.55):s.pieza('bigotes',une(*[tubo([s.P(k*.30,-.18-.05*j,z-.05*j),s.P(k*(.30+L*.6),-.16-.08*j,z-.12),s.P(k*(.30+L),-.26-.10*j,z-.28)],[.0022,.0018,.0008],3) for j in range(n) for k in(1,-1)]),s.T('hueso','#d8d0c0'),s.rig(HD),60*n//5*2)
def collar_cuentas(s,mats,t=.35,n=22,r=.018,k=1.10):
    P_,c,ax=s.collar_(mats[0],t,.010,k,'cordon',150);W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN))
    for j,m in enumerate(mats[1:]):s.pieza('cuentas%d'%j,une(*[bola(P_[i],[r]*3,7,5) for i in range(j,40,len(mats)-1)]),m,W,26*40//(len(mats)-1))
    return P_,c,ax
def cuernos_(s,mat,pts,R,tris=260,an=0,n=12):par_tubo(s,'cuernos',pts,R,mat,s.rig(HD),tris,n,an)
vient=lambda s,k=9:lambda V,N:np.clip((s.yc-s.py*.35-V[:,1])*k,0,1)*np.clip((V[:,1]-s.J[KN+'L'][1]-.05)*8,0,1)*np.clip(-N[:,1]*1.6+.25,0,1)
pies=lambda s,y=.22:lambda V,N:np.clip((y-V[:,1])*7,0,1)
def hocico(s,z=.95,k=3.):
    def f(V,N):Q=(V-s.O)@s.RG/s.U;return np.clip((Q[:,2]-z)*k,0,1)*(Q[:,1]<.6)
    return f
suma=lambda *F:lambda V,N:np.clip(sum(f(V,N) for f in F),0,1)
def llama_lomo(s,zs,L,cols,sale=.0,n=3,r=.028):
    """Crin de fuego a lo largo del lomo o del cuello."""
    for c_,k,f in cols:
        G_=[[],[]]
        for y,z in zs:
            for u in range(n):
                p=np.array([s.rg.normal(0,.016),y-.03,z+s.rg.normal(0,.02)]);l=s.rg.uniform(*L)*k;a=s.rg.normal(0,.03,3);G_[u%2].append(tubo([p,p+[a[0],l*.32,-l*.08],p+[-a[0]*.6,l*.58,-l*.30],p+[-a[0],l*.80,-l*.62],p+[a[0]*.7,l,-l*.98]],np.array([.55,.72,.55,.28,.02])*r*k,4,arr=(1,0,0)))
        for u in(0,1):
            if G_[u]:
                if u:s.lig.add(len(s.luces))
                s.luz(une(*G_[u]),lambda V:s.pesa(V,.05,(AR,EL,LE,KN)),c_,f)
def cresta_(s,z0,z1,n):
    """Puntos (y,z) de la línea superior del cuerpo entre z0 y z1."""
    o=[]
    for z in np.linspace(z0,z1,n):
        m=(np.abs(s.V[:,0])<.04)&(np.abs(s.V[:,2]-z)<.03);o.append((s.V[m,1].max() if m.any() else s.yc,z))
    return o
def nuca(s,y=.55,z=-.1):p=s.P(0,y,z);return p
# ------------------------------------------------------------------ león
def f_kharzul():
    s=base('kharzul','felino',.186,.055,.03,pecho=(.205,.27),vientre=(.155,.19),grupa=(.17,.22),cruz=.04,cuello=(.21,.17),brazo=(.115,.078,.054),pierna=(.145,.085,.044),pata=(.074,.048,.100));T=s.T
    s.cola_([(0,.93,-.72),(0,.80,-.95),(0,.62,-1.10),(0,.55,-1.35),(0,.66,-1.56)],[.050,.034,.026,.022,.020])
    pl=T('pelaje','#b48c56','#946c3c','#dcc49c',esc=.13,rel=.5,borde2='#382010',mugre=.15,hueco=.45);s.modela(pl,pat=suma(vient(s),hocico(s,1.0,2.5)),pat2=suma(pies(s,.10),lambda V,N:np.clip((V[:,1]-s.yc-s.py*.72)*8,0,1)*.45*(s.lado(V)<0),lambda V,N:np.clip((s.lado(V)+.24)*9,0,1)*((((V-s.O)@s.RG/s.U)[:,2]<.10)|(((V-s.O)@s.RG/s.U)[:,1]<-.75)),lambda V,N:np.exp(-((((V-s.O)@s.RG/s.U)[:,1]+.36)/.05)**2)*(((V-s.O)@s.RG/s.U)[:,2]>.45)*.8));s.quijada(pl,pat=lambda V,N:np.ones(len(V))*.9)
    s.ojo('#e0a030');nariz(s,(0,.055,1.50),(.17,.085,.075),'#5c2c28');boca(s);di=T('hueso','#ece0c4','#b09868');fauces(s,di,[(.155,-.30,1.22,1.9),(.06,-.30,1.30,.6)],[(.13,-.42,1.14,1.5),(.05,-.42,1.18,.5)]);bigotes(s);s.garras(T('hueso','#2c2018'),.042,.010)
    mel=lambda V,N:(s.lado(V)>-.27)&((((V-s.O)@s.RG/s.U)[:,1]<.60)|(np.abs(V[:,0])<.06))&(((V-s.O)@s.RG/s.U)[:,2]<.18)&~((((V-s.O)@s.RG/s.U)[:,1]>-.4)&(((V-s.O)@s.RG/s.U)[:,2]>.0)&(np.abs(V[:,0])<.10))
    ra=lambda p,n:np.array([n[0]*.9,n[1]*.3-.75,-.75])
    s.tonos('#2c1a0e','#7c5028',70);s.tonos('#5c3818','#b8803c',70,'c',4);s.manto(mel,1050,(.16,.27),None,.075,.55,'m',fl=ra,cae=.35);s.manto(lambda V,N:mel(V,N)&(((V-s.O)@s.RG/s.U)[:,2]>-.35),260,(.12,.20),None,.060,.75,'c',fl=ra,cae=.3);s.manto(lambda V,N:(np.abs(V[:,0])<.11)&(N[:,1]<-.4)&(V[:,1]>.35)&(V[:,2]>-.3)&(V[:,2]<.5),160,(.08,.15),None,.05,.3,'m',fl=lambda p,n:np.array([0,-1,-.6]))
    p=s.Qc[-1];w=np.zeros(s.M);w[s.N.index(TB)]=1
    for i in range(34):d=np.array([0,.35,-1])+s.rg.normal(0,.35,3);d/=np.linalg.norm(d);l=s.rg.uniform(.10,.17);s.ca.carta(np.array([p-d*.03,p+d*l*.5,p+d*l]),np.cross(d,s.rg.normal(0,1,3)),[.035,.05,.03],s._m('m'),w,p-d*.1)
    # arnés de guerra con cráneo
    cu=T('cuero','#4c2c18','#28160c');br=T('hierro','#a07838','#5c4018');s.cincha('cincha',cu,.02,.050);s.cincha('cincha2',cu,-.30,.040);s.pieza('hebillas',une(*[bola(x+d*.024,[.024,.024,.024],10,6) for z in(.02,-.30) for a in(-1.0,1.0) for x,d in[s.anillo_(z,a)]]),br,lambda X:s.pesa(X,.06,(AR,EL,LE,KN,NK,HD)),180);s.manta('silla',T('lana','#7c2418','#4c120c','#b08a3c'),.05,-.36,.80,.020,360,ondas=.004)
    s.fin()
# ------------------------------------------------------------------ dientes de sable
def f_sabrak():
    s=base('sabrak','felino',.180,.05,.03,pecho=(.24,.30),vientre=(.18,.20),grupa=(.19,.22),cruz=.07,cuello=(.22,.185),brazo=(.140,.095,.066),pierna=(.155,.092,.050),pata=(.088,.055,.115));T=s.T
    s.cola_([(0,.90,-.70),(0,.80,-.82),(0,.74,-.94)],[.055,.040,.022],n=5)
    ra=lambda V,N:np.clip((np.abs(np.sin(V[:,2]*21+2.2*np.sin(V[:,1]*9)+np.abs(V[:,0])*8))**.5<.52)*1.,0,1)*np.clip((V[:,1]-s.yc+.10)*8,0,1)*(((V-s.O)@s.RG/s.U)[:,2]<.35)*.8
    pl=T('pelaje','#b88a54','#8c6236','#e0cca4',esc=.13,rel=.55,borde2='#4c2e18',mugre=.15,hueco=.45);s.modela(pl,pat=suma(vient(s),hocico(s,.95,2.5)),pat2=suma(ra,pies(s,.07)));s.quijada(pl,pat=lambda V,N:np.ones(len(V)))
    s.ojo('#d8c040');nariz(s,(0,.055,1.50),(.17,.085,.075),'#6c3430');boca(s);di=T('hueso','#f0e6cc','#b89c68',esc=.05);U=s.U
    s.pieza('sables',une(*[tubo([s.P(k*.19,-.22,1.18),s.P(k*.20,-.62,1.26),s.P(k*.19,-1.05,1.22),s.P(k*.17,-1.42,1.06)],np.array([.085,.080,.055,.003])*U,10,plano=.62,arr=(1,0,0)) for k in(1,-1)]),di,s.rig(HD),200);fauces(s,di,[(.06,-.30,1.30,.7)],[(.15,-.42,1.12,1.),(.05,-.42,1.18,.5)]);bigotes(s);s.garras(T('hueso','#33261c'),.058,.013)
    s.tonos('#4c3018','#b8884c',70);s.tonos('#6c4824','#e0c090',70,'c',4);Q=lambda V:(V-s.O)@s.RG/s.U
    s.manto(lambda V,N:(s.lado(V)>-.26)&(Q(V)[:,2]<.10)&(np.abs(V[:,0])>.06),420,(.09,.16),None,.055,.40,'c',fl=lambda p,n:np.array([n[0]*.4,-.75,-.8]),cae=.2);s.manto(lambda V,N:(N[:,1]>.55)&(V[:,1]>s.yc+.1)&(Q(V)[:,2]<-.2),260,(.07,.13),None,.05,.45,'m',cae=.1);s.manto(lambda V,N:(np.abs(V[:,0])<.12)&(N[:,2]>.2)&(V[:,1]<s.J[NK][1])&(V[:,1]>.45)&(V[:,2]>.3),140,(.10,.17),None,.055,.35,'c',fl=lambda p,n:np.array([0,-1,.0]))
    cu=T('cuero','#3c2414','#20120a');hu=T('hueso','#dccfac','#9c8a60');P_,c,ax=s.collar_(cu,.18,.022,1.08,'cuerda');W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN));s.pieza('colmillos_c',une(*[tubo([P_[i],P_[i]+[0,-.05,.01],P_[i]+[0,-.10,-.005]],[.013,.011,.001],7) for i in range(40) if P_[i][1]<c[1]-.02 and i%2==0]),hu,W,300)
    s.fin()
# ------------------------------------------------------------------ pantera sombría
def f_umbra():
    s=base('umbra','felino',.155,.05,.03,pecho=(.175,.25),vientre=(.135,.17),grupa=(.155,.20),cruz=.03,cuello=(.165,.145),brazo=(.100,.068,.046),pierna=(.135,.078,.040),pata=(.066,.044,.092));T=s.T;z=s.J[PV][2];y=s.J[PV][1]
    s.cola_([(0,y+.0,z-.20),(0,y-.12,z-.45),(0,y-.24,z-.66),(0,y-.16,z-.92),(0,y+.06,z-1.05)],[.044,.030,.024,.021,.014]);Q=lambda V:(V-s.O)@s.RG/s.U
    # rosetas encendidas: anillos rotos repartidos por la piel
    def ros(V,N):
        rg=np.random.default_rng(4);K=[]
        for p in V[rg.permutation(len(V))[:5000]]:
            if p[1]>.22 and all((p-q)@(p-q)>.105**2 for q in K):K.append(p)
        K=np.array(K);t=KDTree(len(K));[t.insert(Vector(x),i) for i,x in enumerate(K)];t.balance();d=np.array([t.find(Vector(x))[2] for x in V]);a=np.sin(V[:,2]*90+V[:,1]*70);return np.clip(1.4-np.abs(d-.026)/.0065,0,1)*(a>-.55)*(Q(V)[:,2]<.55)
    pl=T('pelaje','#1c1822','#0c0a10','#2c2436',esc=.08,rel=.5,mugre=0,hueco=.4,luz='#a848ff',rug=.6);s.modela(pl,paso=.0095,pat=vient(s),luz=ros,tris=(5200,3200));s.quijada(pl)
    s.ojo('#e8a8ff','v',.95);nariz(s,(0,.055,1.50),(.17,.085,.075),'#100c14');boca(s,lengua='#6c3c8c');di=T('hueso','#e8e0f0','#8c7ca8');fauces(s,di,[(.155,-.30,1.22,1.9),(.06,-.30,1.30,.6)],[(.13,-.42,1.14,1.5),(.05,-.42,1.18,.5)]);s.garras(T('hueso','#c8b8e0','#6c5c8c'),.050,.010)
    llama_lomo(s,cresta_(s,s.J[NK][2]+.10,z-.05,20),(.12,.24),(('#7c28d8',1.,.8),('#d088ff',.62,1.)));p=s.Qc[-1];FUEGO(s,p-[0,.02,0],9,(.12,.26),.030,'#7c28d8',TB,(.03,.02));FUEGO(s,p-[0,.02,0],5,(.08,.16),.022,'#d088ff',TB,(.02,.015))
    # tentáculos de sombra en el lomo
    te=T('goma','#1c1428','#0c0814',rug=.3)
    for k in(1,-1):
        a=np.array([k*.10,s.yc+s.py*.80,.22]);C_t=corta([a,a+[k*.12,.22,-.10],a+[k*.24,.46,-.06],a+[k*.32,.60,.14],a+[k*.33,.56,.32]],22);s.pieza('tent%d'%k,une(tubo(C_t,np.interp(np.linspace(0,1,22),[0,.7,.85,1],[.042,.020,.036,.004]),9)),te,s.rig(TM),240);s.luz(une(*[bola(C_t[i]+[0,-.004,.022],[.010]*3,7,5) for i in(17,18,19,20)]),TM,'#d088ff',1.)
    hi=T('hierro','#5c5868','#2c2834');s.collar_(hi,.30,.016,1.10,'collar',240,hi,13,.055)
    s.fin()
# ------------------------------------------------------------------ oso espectral
def f_bjornheim():
    s=base('bjornheim','oso',.225,.06,.02,pecho=(.33,.38),vientre=(.30,.32),grupa=(.29,.32),cruz=.10,cuello=(.29,.24),brazo=(.185,.130,.100),pierna=(.200,.130,.090),pata=(.118,.066,.150),dedos=5,corvejon=.09);T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U
    z=s.J[PV][2];y=s.J[PV][1];s.cola_([(0,y,z-.26),(0,y-.05,z-.36),(0,y-.10,z-.42)],[.07,.06,.03],n=4)
    # runas y vetas heladas
    def ru(V,N):
        g=vetas(V,.24,.0085,8)*(np.sin(V[:,2]*7+V[:,1]*5)>-.2)*(V[:,1]>.12);q=Q(V);c=np.clip(1.3-np.abs(np.hypot(q[:,0],(q[:,1]-.62)*1.0)-.20)/.035,0,1)*(q[:,2]>.15);l=np.clip(1.3-np.abs(q[:,0])/.035,0,1)*(q[:,1]>.30)*(q[:,2]>.15);return np.clip(np.where((q[:,2]>-.1),0,g)+c+l,0,1)
    pl=T('pelaje','#4c5c6c','#2c3844','#9cb0bc',esc=.12,rel=.7,mugre=.1,luz='#5ce0ff');s.modela(pl,paso=.013,fino=.0075,pat=suma(hocico(s,.95,2.),lambda V,N:np.clip((N[:,1]-.55)*1.6,0,1)*np.clip((V[:,1]-s.yc)*4,0,1)*.7),luz=ru);s.quijada(pl,pat=lambda V,N:np.ones(len(V))*.7)
    s.ojo('#a8f4ff',fuerza=.95);nariz(s,(0,-.02,1.60),(.22,.14,.10),'#14181c');boca(s,ancho=.28,y=-.40,z1=1.25,lengua='#5c4c6c');di=T('hueso','#ece4d0','#a89a74');fauces(s,di,[(.16,-.34,1.36,1.8),(.06,-.34,1.44,.6)],[(.14,-.46,1.24,1.5),(.05,-.46,1.28,.5)]);s.garras(T('hueso','#d8e4ec','#7c94a4'),.095,.017,.45)
    s.tonos('#26323c','#7c94a4',70);s.tonos('#4c6474','#d8ecf4',70,'c',4);s.manto(lambda V,N:(V[:,1]>.32)&(Q(V)[:,2]<.05)&(N[:,1]>-.6),900,(.10,.18),None,.075,.32,'m',baja=.7,cae=.2);s.manto(lambda V,N:(N[:,1]>.35)&(V[:,1]>s.yc+.05)&(Q(V)[:,2]<-.1),380,(.10,.19),None,.070,.42,'c',baja=.4,cae=.15);s.manto(lambda V,N:(V[:,1]<s.yc-.22)&(N[:,1]<-.2)&(V[:,1]>.35),200,(.12,.20),None,.07,.2,'m',fl=lambda p,n:np.array([0,-1,-.4]))
    rg=s.rg;K=[];top=cresta_(s,.42,-.25,9)
    for i,(yy,zz) in enumerate(top):K+=[(np.array([rg.uniform(-.09,.09),yy-.06,zz]),[rg.normal(0,.35),1,-.35],rg.uniform(.18,.30)+.16*np.sin(pi*(i+.5)/9),rg.uniform(.034,.050)) for _ in range(2)]
    s.cristal(K,lambda V:s.pesa(V,.05,(AR,EL,LE,KN,HD)),'#a8ecff',.45)
    # hombreras de colmillos atadas con cuero
    cu=T('cuero','#3c3028','#1c1612');hu=T('hueso','#dcd6c4','#8c866c');s.cincha('cincha',cu,.12,.065,.018);s.cincha('cincha2',cu,-.32,.055,.018)
    for k in(1,-1):
        x,d=s.anillo_(.30,k*.95);G_=[]
        for j in(-1,0,1):b=x+d*.02+np.array([0,0,j*.085]);G_.append(tubo([b+[-k*.03,.05,0],b+[k*.10,.02,j*.02],b+[k*.17,-.12,j*.03],b+[k*.13,-.27,j*.02]],[.040,.042,.028,.002],9,arr=(0,0,1)))
        s.pieza('colm%d'%k,une(*G_),hu,s.rig(AR+('L' if k>0 else 'R')),300)
    s.fin()
# ------------------------------------------------------------------ hiena carroñera
def f_zhirra():
    s=base('zhirra','hiena',.165,.06,.03,pecho=(.19,.27),vientre=(.15,.19),grupa=(.155,.19),cruz=.09,cuello=(.20,.16),brazo=(.110,.074,.050),pierna=(.125,.072,.040),pata=(.066,.044,.090));T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U
    z=s.J[PV][2];y=s.J[PV][1];s.cola_([(0,y,z-.20),(0,y-.12,z-.32),(0,y-.26,z-.42)],[.042,.030,.018],n=5)
    man=lambda V,N:(np.sin(V[:,2]*38+3*np.sin(V[:,1]*13))*np.sin(V[:,1]*34+2*np.sin(V[:,2]*17)+np.sign(V[:,0])*.9)>.50)*np.clip((V[:,1]-.20)*6,0,1)*(Q(V)[:,2]<.2)*.85
    pl=T('pelaje','#a08058','#745636','#cdb58c',esc=.13,rel=.6,borde2='#33221a',mugre=.3,hueco=.5);s.modela(pl,pat=vient(s),pat2=suma(man,pies(s,.13),hocico(s,.75,2.)));s.quijada(pl,pat2=lambda V,N:np.ones(len(V))*.75)
    s.ojo('#c89038');nariz(s,(0,.005,1.57),(.195,.14,.09));boca(s,y=-.38,z1=1.25);di=T('hueso','#e0d0a8','#9c8048');fauces(s,di,[(.16,-.32,1.38,1.6),(.06,-.32,1.48,.7),(.24,-.32,1.1,.9)],[(.14,-.46,1.28,1.5),(.05,-.46,1.32,.6),(.20,-.46,1.02,.9)]);s.garras(T('hueso','#241a14'),.040,.011)
    s.tonos('#20140e','#7c5c3c',60,ralo=.45);s.tonos('#5c4228','#b8966a',70,'c',4);s.manto(lambda V,N:(np.abs(V[:,0])<.055)&(N[:,1]>.3)&(V[:,1]>s.yc)&(Q(V)[:,2]<-.15)&(V[:,2]>-.35),300,(.13,.22),None,.055,.95,'m',atras=.6);s.manto(lambda V,N:(V[:,1]>s.yc-.1)&(Q(V)[:,2]<-.1)&(np.abs(V[:,0])>.05),420,(.06,.11),None,.045,.28,'c',baja=.6);p=s.Qc[-1];w=np.zeros(s.M);w[s.N.index(TB)]=1
    for i in range(26):d=np.array([0,-1,-.45])+s.rg.normal(0,.28,3);d/=np.linalg.norm(d);l=s.rg.uniform(.10,.18);s.ca.carta(np.array([p-d*.05,p+d*l*.5,p+d*l]),np.cross(d,s.rg.normal(0,1,3)),[.03,.045,.03],s._m('m'),w,p-d*.1)
    cu=T('cuero','#5c3820','#2c1a0e');hu=T('hueso','#dccfac','#9c8a60');P_,c,ax=s.collar_(cu,.12,.026,1.10,'collar',240,plano=.7);W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN));s.pieza('huesos_c',une(*[tubo([P_[i],P_[i]+[0,-.06,.012],P_[i]+[0,-.12,-.004]],[.013,.012,.001],7) for i in range(1,40,3) if P_[i][1]<c[1]+.03]),hu,W,260);s.cincha('cincha',cu,.0,.045);x,d=s.anillo_(.0,1.1);s.craneo(x+d*.035,.055,hu,s.rig(TM),fr=(1,.2,.2),tris=200)
    s.fin()
# ------------------------------------------------------------------ sabueso infernal
def can():
    q,j,o=cz.hrodulf();return q[:-1],j,o
cz.can=can
def f_cerbax():
    s=base('cerbax','can',.160,.05,.02,pecho=(.185,.27),vientre=(.13,.16),grupa=(.155,.19),cruz=.05,cuello=(.18,.15),brazo=(.110,.074,.050),pierna=(.135,.080,.042),pata=(.068,.046,.094));T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U
    s.cola_([(0,.86,-.62),(0,.76,-.84),(0,.70,-1.02),(0,.78,-1.22)],[.044,.034,.028,.018],n=7)
    ro=T('hueso','#2c2422','#141010','#4c3c38',esc=.12,rel=.8,rug=.8,mugre=0,luz='#ff6a10');gr=lambda V,N:vetas(V,.125,.0075,5)*(.35+.65*(np.sin(V[:,1]*9+V[:,2]*6)>-.5))*np.where(Q(V)[:,2]>.55,.0,1)
    s.modela(ro,paso=.0095,pat=lambda V,N:np.clip(ruido(V,2.),0,1)*.6,luz=gr,rel=lambda P:.005*np.sin(P[...,0]*37+P[...,1]*29)*np.sin(P[...,2]*33));s.quijada(ro);s.ojo('#ffc840',fuerza=1.);nariz(s,(0,-.08,1.86),(.17,.12,.10));boca(s,y=-.40,z1=1.35,lengua='#ff7a20');s.luz(bola(s.P(0,-.34,.55),np.array([.24,.10,.34])*s.U,12,7),MAND,'#ff6a10',1.);di=T('hueso','#e0c8a0','#8c6c40');fauces(s,di,[(.15,-.40,1.68,1.9),(.06,-.40,1.78,.7),(.21,-.40,1.35,1.),(.24,-.38,1.1,.9)],[(.13,-.56,1.48,1.7),(.05,-.56,1.54,.6),(.19,-.54,1.2,1.)]);s.garras(T('hueso','#1c1412'),.052,.012)
    cuernos_(s,T('hueso','#2c201c','#120c0a','#5c3c2c'),[(.30,.80,.10),(.46,1.25,.0),(.60,1.60,-.30),(.62,1.85,-.75)],[.17,.13,.09,.01],260,.10)
    llama_lomo(s,cresta_(s,s.J[NK][2]+.16,-.35,18),(.13,.26),(('#ff4a08',1.,.95),('#ffb020',.66,1.),('#fff080',.36,1.)),r=.034)
    for i,k in((3,.6),(4,.8),(5,1.),(6,1.2)):FUEGO(s,s.Qc[i]-[0,.02,0],4,(.10*k,.22*k),.028*k,'#ff4a08',TB,(.02,.012));FUEGO(s,s.Qc[i]-[0,.02,0],3,(.07*k,.14*k),.020*k,'#ffb020',TB,(.014,.01))
    for h in(EL,KN):
        for q,sg in(('L',1),('R',-1)):FUEGO(s,s.pies[h]*[sg,1,1]+[0,.10,-.075],3,(.07,.13),.018,'#ff5a10',h+q,(.012,.012))
    hi=T('hierro','#5c5450','#2c2624','#8c4c24');s.collar_(hi,.22,.024,1.10,'collar',260,hi,10,.075);s.cincha('cadena',hi,-.02,.030,.016);s.puas(lambda V,N:(N[:,1]>.6)&(np.abs(V[:,0])<.11)&(np.abs(V[:,0])>.03)&(V[:,2]<.3)&(V[:,2]>-.45),16,(.05,.10),.020,ro,.8,sep=.07)
    s.fin()
# ------------------------------------------------------------------ rinoceronte blindado
def f_tharrox():
    s=base('tharrox','rino',.190,.03,.06,.20,pecho=(.31,.36),vientre=(.31,.32),grupa=(.28,.32),cruz=.08,cuello=(.27,.21),brazo=(.155,.115,.092),pierna=(.185,.120,.088),pata=(.105,.05,.11),dedos='elefante',corvejon=.07);T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U
    z=s.J[PV][2];y=s.J[PV][1];s.cola_([(0,y,z-.26),(0,y-.14,z-.34),(0,y-.32,z-.38)],[.045,.026,.016],n=5)
    pi_=T('cuero','#847a70','#5c5248','#a0927f',esc=.22,rel=.7,rug=.8,desgaste=.04,borde2='#4c423a',hueco=.18);pl=lambda P:.006*np.sin(P[...,1]*42+3*np.sin(P[...,2]*7)+2*np.sin(P[...,0]*9))*np.sin(P[...,2]*11+1)-.016*np.exp(-((np.abs(P[...,2]-.22)-.0)/.018)**2)*(P[...,1]>.55)-.016*np.exp(-((P[...,2]+.30)/.018)**2)*(P[...,1]>.55)
    s.modela(pi_,rel=lambda P:-pl(P),relc=lambda P:.004*np.sin(P[...,1]*60+4*np.sin(P[...,2]*12)),pat=vient(s,5),pat2=suma(pies(s,.16),lambda V,N:np.clip(ruido(V,1.5)-.35,0,1)));s.quijada(pi_);s.ojo('#c88c30');di=T('hueso','#d8ccac','#8c7c54');cu_=T('hueso','#4c4238','#241e18','#a08c64',esc=.06,rel=.6);U=s.U;P=s.P
    s.pieza('cuerno1',tubo([P(0,.20,1.78),P(0,.95,2.00),P(0,1.75,1.95),P(0,2.65,1.55)],np.array([.33,.25,.16,.01])*U,14,arr=(1,0,0)),cu_,s.rig(HD),240);s.pieza('cuerno2',tubo([P(0,.42,.95),P(0,.85,1.05),P(0,1.35,.92)],np.array([.24,.15,.01])*U,12,arr=(1,0,0)),cu_,s.rig(HD),130);cuernos_(s,di,[(.34,-.72,1.55),(.66,-.80,1.82),(.92,-.52,2.10),(.95,-.12,2.25)],[.10,.095,.065,.006],200)
    for h in(EL,KN):
        for q,sg in(('L',1),('R',-1)):c=s.pies[h]*[sg,1,1];zz=c[2]-s.dat[2]*.35;s.pieza('unas'+h+q,une(*[bola([c[0]+.092*np.sin(a),.030,zz+.012+.105*np.cos(a)],[.026,.030,.020],8,6) for a in(-.7,0,.7)]),di,s.rig(h+q),110)
    # barda de placas de hierro remachadas
    hi=T('hierro','#6c6460','#38322e','#8c5c2c');br=T('hierro','#8c6430','#4c3414');cu=T('cuero','#3c281a','#1e130c');s.manta('forro',cu,.50,-.62,1.28,.018,420,ondas=.002);s.manta('barda',hi,.46,-.58,1.08,.034,1100,nz=60,ondas=0,lam=5,borde=.02,gros=.010)
    s.cincha('cincha',cu,.10,.05,.016);s.cincha('cincha2',cu,-.36,.05,.016);W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN,NK,HD));G_=[];R_=[]
    for i,zz in enumerate(np.linspace(.36,-.50,5)):
        for a in(-.75,-.38,0,.38,.75):x,d=s.anillo_(zz,a);G_.append(tubo([x+d*.03,x+d*(.10+.05*(a==0))+[0,0,-.03]],[.030,.001],7,arr=(0,0,1)))
        for a in(-1.0,-.57,-.19,.19,.57,1.0):x,d=s.anillo_(zz,a);R_.append(bola(x+d*.052,[.012]*3,7,5))
    s.pieza('pinchos',une(*G_),hi,W,360);s.pieza('remaches',une(*R_),br,W,500)
    s.fin()
# ------------------------------------------------------------------ mamut de guerra
def f_mammorak():
    s=base('mammorak','mamut',.215,.10,.05,pecho=(.33,.38),vientre=(.32,.34),grupa=(.27,.31),cruz=.12,cuello=(.27,.23),brazo=(.155,.120,.100),pierna=(.180,.120,.095),pata=(.115,.05,.12),dedos='elefante',corvejon=.05);T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U
    z=s.J[PV][2];y=s.J[PV][1];s.cola_([(0,y,z-.25),(0,y-.16,z-.33),(0,y-.36,z-.36)],[.042,.026,.016],n=5)
    pl=T('pelaje','#6c4024','#442614','#8c6448',esc=.13,rel=.9,mugre=.2,borde2='#5c4c40');tr=lambda V,N:np.clip((-.55-Q(V)[:,1])*3,0,1)*(Q(V)[:,2]>.85);s.modela(pl,pat2=suma(tr,pies(s,.10)),relc=lambda P:.0028*np.sin(((P-s.O)@s.RG/s.U)[...,1]*16)*(((P-s.O)@s.RG/s.U)[...,2]>.95),tris=(4400,3600));s.quijada(pl);s.ojo('#c87820');di=T('hueso','#e8dcbc','#a08c5c',esc=.12);or_=T('hierro','#c89434','#7c561c');P=s.P;U=s.U
    pts=[(.42,-.78,1.0),(.72,-1.75,1.55),(1.05,-2.35,2.35),(1.05,-2.15,3.15),(.72,-1.55,3.60)];cuernos_(s,di,pts,[.19,.175,.145,.10,.008],420)
    for k in(1,-1):
        QQ=corta([P(k*a,b,c) for a,b,c in pts],40);[anillo(QQ[i],QQ[i+1]-QQ[i],r*U,.016,or_,s,s.rig(HD),'aro%d_%d'%(k,i),110) for i,r in((9,.185),(12,.18),(22,.15))]
    for h in(EL,KN):
        for q,sg in(('L',1),('R',-1)):c=s.pies[h]*[sg,1,1];zz=c[2]-s.dat[2]*.35;s.pieza('unas'+h+q,une(*[bola([c[0]+.100*np.sin(a),.030,zz+.012+.112*np.cos(a)],[.027,.028,.018],8,6) for a in(-.7,0,.7)]),di,s.rig(h+q),110)
    s.tonos('#2c160a','#7c4a28',80,ralo=.45);s.tonos('#4c2a16','#a86c3c',80,'c',4,ralo=.45);aba=lambda p,n:np.array([n[0]*.15,-1,-.12]);s.manto(lambda V,N:(V[:,1]>.40)&(V[:,1]<s.yc+.12)&(Q(V)[:,2]<-.35)&(np.abs(N[:,0])>.3),620,(.22,.38),None,.10,.14,'m',fl=aba,cae=.1);s.manto(lambda V,N:(V[:,1]<.62)&(N[:,1]<-.1)&(V[:,1]>.36)&(np.abs(V[:,2])<.6),260,(.18,.30),None,.10,.08,'m',fl=aba);s.manto(lambda V,N:(Q(V)[:,1]>.35)&(Q(V)[:,2]<.62),340,(.13,.24),None,.075,.42,'c',fl=lambda p,n:np.array([n[0]*.7,-.45,-.35+.5*n[2]]),cae=.4);s.manto(lambda V,N:(s.lado(V)<.0)&(V[:,2]>.35)&(V[:,1]>.5)&(N[:,1]>-.4),300,(.18,.32),None,.09,.22,'c',fl=aba,cae=.2);s.manto(lambda V,N:(V[:,1]>.12)&(V[:,1]<.40),220,(.10,.18),None,.07,.15,'m',fl=aba)
    # manta de guerra, silla y testera
    ro=T('lana','#9c1c18','#5c0c0c','#d0a040');cu=T('cuero','#4c2c18','#26160c');s.manta('manta',ro,.26,-.46,1.42,.040,760,ondas=.008,vuelo=.10,borde=.07);s.manta('silla',cu,.12,-.30,.55,.062,300,ondas=0,gros=.03);s.cincha('cincha',cu,.18,.05,.062);s.cincha('cincha2',cu,-.40,.05,.062);W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN,NK,HD))
    s.pieza('borlas',une(*[tubo([x+d*.075+[0,.02,0],x+d*.085+[0,-.05,0],x+d*.085+[0,-.12,0]],[.010,.022,.016],7,arr=(0,0,1)) for a in(-1.42,1.42) for zz in np.linspace(.20,-.40,6) for x,d in[s.anillo_(zz,a)]]),or_,W,460)
    G_=[[P(x*(1-.35*max(0,(t-.4))),1.42-1.55*t,.38+.62*np.sin(min(t*1.6,1)*pi/2)-.16*x*x+.05) for x in np.linspace(-.42,.42,13)] for t in np.linspace(0,1,12)];g=anillos(G_,False);nn=np.cross(g[0][13*6]-g[0][13*5],g[0][13*5+1]-g[0][13*5]);o=s.pieza('testera',g if nn[2]>0 else gira(g),ro,s.rig(HD),260);t=np.repeat(np.linspace(0,1,12),13);u=np.abs(np.tile(np.linspace(-1,1,13),12));bordea(o,((u>.82)|(t>.9)|(t<.06))*1.);modif(o,'SOLIDIFY',thickness=.010,offset=0);aplica(o);s.pieza('medallon',bola(P(0,.55,1.12),np.array([.17,.17,.06])*U,16,8),or_,s.rig(HD),110)
    s.fin()
# ------------------------------------------------------------------ bisonte del trueno
def f_tatankar():
    s=base('tatankar','bisonte',.195,.02,.05,.28,pecho=(.27,.36),vientre=(.22,.25),grupa=(.20,.25),cruz=.17,cuello=(.27,.21),brazo=(.140,.090,.058),pierna=(.150,.088,.050),pata=(.07,.05,.09),dedos='casco');T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U
    z=s.J[PV][2];y=s.J[PV][1];s.cola_([(0,y+.02,z-.22),(0,y-.14,z-.32),(0,y-.36,z-.38)],[.035,.022,.014],n=5)
    pl=T('pelaje','#5c3820','#3c2212','#2c1a10',esc=.10,rel=.75,mugre=.2,luz='#ffd860');lz=lambda V,N:vetas(V,.26,.0065,9)*(V[:,2]<-.12)*(V[:,1]>.32)*(np.sin(V[:,2]*9+V[:,1]*12)>-.1)
    s.modela(pl,pat=lambda V,N:np.clip((s.lado(V)+.25)*4,0,1),luz=lz);s.quijada(pl,pat=lambda V,N:np.ones(len(V)));s.ojo('#ffe890',fuerza=.9);nariz(s,(0,-.60,1.68),(.34,.20,.12));cn=T('hueso','#d8c8a0','#3c2c1c',esc=.2);s.cascos(T('hueso','#241a14','#120c08'),.066,.09)
    cuernos_(s,cn,[(.98,.48,-.10),(1.65,.40,.0),(2.15,.78,.12),(2.22,1.42,.10),(1.95,1.85,.02)],[.23,.20,.15,.09,.008],360,.05)
    s.tonos('#160c06','#4c2c18',80,ralo=.45);s.tonos('#3c2210','#8c5c34',80,'c',4,ralo=.45);aba=lambda p,n:np.array([n[0]*.4,-1,-.15]);s.manto(lambda V,N:(s.lado(V)>-.42)&(Q(V)[:,2]<.25)&(V[:,1]>.45),760,(.12,.22),None,.075,.40,'m',fl=lambda p,n:np.array([n[0]*.4,-.8,-.5]),cae=.25);s.manto(lambda V,N:(Q(V)[:,1]<-.35)&(Q(V)[:,2]<1.15)&(N[:,1]<.1)&(s.lado(V)>-.1),240,(.18,.34),None,.07,.15,'m',fl=lambda p,n:np.array([0,-1,.1]));s.manto(lambda V,N:(Q(V)[:,1]>.45)&(Q(V)[:,2]>-.3)&(Q(V)[:,2]<.75),200,(.09,.15),None,.06,.55,'c',fl=lambda p,n:np.array([n[0],-.3,.6]));s.manto(lambda V,N:(V[:,2]<.1)&(V[:,1]>.5)&(s.lado(V)<-.3),260,(.05,.09),None,.05,.25,'c',baja=.6);WJ=s.rig(MAND)
    w=np.zeros(s.M);w[s.N.index(MAND)]=1
    for i in range(46):b=s.P(s.rg.uniform(-.28,.28),-.98,s.rg.uniform(.35,1.35));l=s.rg.uniform(.14,.28);s.ca.carta(np.array([b,b+[0,-l*.5,.01],b+[0,-l,-.02]]),np.array([s.rg.normal(),0,s.rg.normal()]),[.045,.06,.035],s._m('m'),w,b+[0,.1,-.1])
    ro=T('lana','#a02818','#5c100c','#e0c070');cu=T('cuero','#4c2e1a','#26160c');s.manta('manta',ro,.02,-.46,1.30,.026,560,ondas=.007,vuelo=.10,borde=.08,fl=lambda t,u:((t<.07)|(t>.93)|(u>.92)|((np.abs(u-.62)<.05)&((t*8%1)<.6)))*1.);s.cincha('cincha',cu,-.14,.05,.046);tu=T('laca','#2c9c9c','#145c5c',rug=.3);hu=T('hueso','#e0d4b4','#a08c64');collar_cuentas(s,(cu,hu,tu),.05,r=.022,k=1.16)
    pl2=(T('cuero','#e0d8c4','#8c8474',esc=.04),T('cuero','#33241a','#1a120c',esc=.04))
    for k in(1,-1):
        b=s.P(k*1.35,.36,-.05)
        for j in range(3):s.pieza('pluma%d_%d'%(k,j),hoja_(b+[0,-.03,(j-1)*.03],[k*.12,-1,(j-1)*.25],.19,.024,[0,0,1],.10),pl2[j%2],s.rig(HD),24)
    s.fin()
# ------------------------------------------------------------------ hipopótamo de guerra
def f_hapur():
    s=base('hapur','hipo',.205,.06,.02,.10,pecho=(.34,.35),vientre=(.37,.36),grupa=(.31,.32),cruz=.02,cuello=(.30,.25),brazo=(.150,.118,.092),pierna=(.170,.118,.088),pata=(.102,.05,.12),dedos='elefante',corvejon=.05);T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U
    z=s.J[PV][2];y=s.J[PV][1];s.cola_([(0,y,z-.26),(0,y-.10,z-.34),(0,y-.22,z-.37)],[.05,.034,.022],n=4)
    pi_=T('goma','#7c6468','#54444a','#b88884',esc=.14,rel=.35,rug=.36,mugre=.35,borde2='#4c3c42');s.modela(pi_,rel=lambda P:.0045*np.sin(P[...,1]*36+3*np.sin(P[...,2]*6))*np.clip(np.sin(P[...,2]*9+1),0,1),relc=lambda P:.0035*np.sin(P[...,2]*48+3*np.sin(P[...,1]*13)),pat=suma(vient(s,5),hocico(s,1.2,1.5)),pat2=lambda V,N:np.clip(N[:,1]*1.2-.3,0,1)*np.clip(ruido(V,1.2)+.5,0,1)*.8);s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.9);s.ojo('#b87830');di=T('hueso','#e8dcb8','#a8905c')
    boca(s,ancho=.52,y=-.62,z0=.3,z1=1.95,lengua='#b0605c');P=s.P;U=s.U;s.pieza('colmillos_h',une(*[tubo([P(k*a,-.82,b),P(k*a*1.12,-.45,b+.10),P(k*a*1.08,-.10+c,b+.04)],np.array([.12,.11,.02])*U,10,arr=(0,0,1)) for k in(1,-1) for a,b,c in((.56,1.78,.12),)]+[tubo([P(k*.20,-.84,2.0),P(k*.22,-.60,2.18)],np.array([.075,.03])*U,8,arr=(1,0,0)) for k in(1,-1)]),di,s.rig(MAND),260);dientes(s,[(.46,-.52,1.92,1.6),(.18,-.55,2.05,1.1)],di,.17,.075,s.rig(HD),-1)
    for h in(EL,KN):
        for q,sg in(('L',1),('R',-1)):c=s.pies[h]*[sg,1,1];zz=c[2]-s.dat[2]*.35;s.pieza('unas'+h+q,une(*[bola([c[0]+.090*np.sin(a),.028,zz+.012+.104*np.cos(a)],[.024,.026,.018],8,6) for a in(-.9,-.3,.3,.9)]),di,s.rig(h+q),130)
    cu=T('cuero','#4c2e1c','#26160c');hi=T('hierro','#8c6c3c','#4c381c');s.manta('coraza',T('cuero','#5c3820','#301c10','#a07838'),.42,-.56,1.12,.026,760,nz=48,ondas=0,lam=4,borde=.03,gros=.012);s.cincha('cincha',cu,.30,.055,.022);s.cincha('cincha2',cu,-.10,.055,.022);s.cincha('cincha3',cu,-.46,.055,.022);W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN,NK,HD));s.pieza('pinchos',une(*[tubo([x+d*.03,x+d*.12],[.026,.001],8,arr=(0,0,1)) for zz in np.linspace(.34,-.48,5) for a in(-.55,0,.55) for x,d in[s.anillo_(zz,a)]]),hi,W,320);s.collar_(hi,.05,.022,1.05,'collar',280)
    s.fin()
# ------------------------------------------------------------------ corcel de pesadilla
def f_nocturna():
    s=base('nocturna','caballo',.175,.03,.04,.42,pecho=(.20,.30),vientre=(.18,.22),grupa=(.20,.25),cruz=.05,cuello=(.21,.135),brazo=(.120,.070,.046),pierna=(.165,.084,.046),pata=(.06,.06,.07),dedos='casco',corvejon=.10);T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U;z=s.J[PV][2];y=s.J[PV][1]
    s.cola_([(0,y+.02,z-.24),(0,y-.06,z-.36),(0,y-.22,z-.44)],[.045,.035,.02],n=4)
    pi_=T('cuero','#20222c','#0e0f16','#343848',esc=.2,rel=.25,rug=.42,mugre=0,luz='#3c98ff');s.modela(pi_,paso=.0105,pat=lambda V,N:np.clip(ruido(V,1.3),0,1)*.5,luz=lambda V,N:vetas(V,.19,.0065,6)*(np.sin(V[:,1]*8+V[:,2]*7)>-.45)*np.where(Q(V)[:,2]>.8,.0,1));s.quijada(pi_);s.ojo('#bfe4ff',fuerza=1.);s.cascos(T('hueso','#3c4458','#14161e'),.064,.095)
    di=T('hueso','#d8dce8','#8088a0');dientes(s,[(.06,-.74,2.02,.5),(.15,-.72,1.96,.8)],di,.15,.05,s.rig(HD),-1);cuernos_(s,T('hueso','#4c5468','#1c202c','#8ca0c8'),[(.20,.68,.25),(.34,1.35,.10),(.52,2.10,-.25),(.50,2.95,-.15)],[.12,.10,.07,.006],300,.10)
    llama_lomo(s,cresta_(s,s.O[2]-.02,.18,16),(.16,.32),(('#1c5cff',1.,.9),('#5cb8ff',.68,1.),('#d8f0ff',.38,1.)),r=.036)
    for i,k in((1,1.),(2,1.3),(3,1.5)):
        for co,f,r in(('#1c5cff',1.,.034),('#5cb8ff',.7,.024)):
            p=s.Qc[i];G_=[]
            for _ in range(5):l=s.rg.uniform(.22,.40)*k*f;a=s.rg.normal(0,.05,3);G_.append(tubo([p,p+[a[0],-l*.15,-l*.35],p+[-a[0],-l*.5,-l*.55],p+[a[1],-l,-l*.70]],[r*.8,r,r*.7,.001],6,arr=(1,0,0)))
            s.luz(une(*G_),TB,co,f)
    for h in(EL,KN):
        for q,sg in(('L',1),('R',-1)):
            b=s.pies[h]*[sg,1,1]+[0,.10,-.055];FUEGO(s,b,5,(.10,.20),.022,'#1c5cff',h+q,(.02,.03));FUEGO(s,b,3,(.07,.13),.016,'#8cd0ff',h+q,(.015,.02))
    # barda de acero oscuro y silla
    hi=T('hierro','#4c5060','#20222c','#8c98b8');cu=T('cuero','#1c1a24','#0c0b10');az=T('lino','#1c2c5c','#0e1634','#8c98b8');s.manta('gualdrapa',az,.24,-.52,1.32,.022,620,ondas=.008,vuelo=.12,borde=.05,rasga=.10);s.manta('silla',cu,.06,-.26,.62,.044,260,ondas=0,gros=.026);s.cincha('cincha',cu,.0,.045,.040);P=s.P;U=s.U
    G_=[[P(x*(1-.35*t),.92-1.25*t+.05*(1-x*x*4),.16+1.45*t+.18-.55*x*x) for x in np.linspace(-.40,.40,13)] for t in np.linspace(0,1,12)];g=anillos(G_,False);nn=np.cross(g[0][13*6]-g[0][13*5],g[0][13*5+1]-g[0][13*5]);o=s.pieza('testera',g if nn@(s.RG@np.array([0,.6,.8]))>0 else gira(g),hi,s.rig(HD),240);u=np.abs(np.tile(np.linspace(-1,1,13),12));bordea(o,(u>.84)*1.);modif(o,'SOLIDIFY',thickness=.010,offset=0);aplica(o)
    for i,t in enumerate((.0,.16,.32)):s.collar_(hi,.18+t,.030,1.06,'gola%d'%i,220,plano=.45)
    s.fin()
# ------------------------------------------------------------------ erizo de mil púas
def f_grumm():
    s=base('grumm','erizo',.200,.02,.06,pecho=(.30,.32),vientre=(.35,.34),grupa=(.31,.31),cruz=.06,cuello=(.25,.20),brazo=(.125,.088,.066),pierna=(.140,.088,.060),pata=(.086,.05,.115),dedos=5,corvejon=.08);T=s.T;Q=lambda V:(V-s.O)@s.RG/s.U;z=s.J[PV][2];y=s.J[PV][1]
    s.cola_([(0,y-.05,z-.28),(0,y-.14,z-.38),(0,y-.22,z-.46)],[.06,.045,.02],n=4)
    pl=T('pelaje','#8c6848','#5c402a','#c8a880',esc=.08,rel=.7,borde2='#33241a',mugre=.2);lom=lambda V:np.clip((V[:,1]-s.yc+.06+.35*np.abs(V[:,0]))*6,0,1)*(Q(V)[:,2]<.0);s.modela(pl,pat=suma(vient(s,5),hocico(s,.7,1.6)),pat2=lambda V,N:np.maximum(lom(V)*.9,pies(s,.09)(V,N)));s.quijada(pl,pat=lambda V,N:np.ones(len(V))*.8);s.ojo('#c88828');nariz(s,(0,-.10,1.53),(.19,.13,.10));boca(s,y=-.38,z1=1.1,ancho=.22);di=T('hueso','#e8d8a0','#b08c40');fauces(s,di,[(.05,-.36,1.32,1.7),(.15,-.34,1.18,1.)],[(.045,-.46,1.16,1.6),(.13,-.46,1.06,.9)]);s.garras(T('hueso','#d8c8a4','#8c7850'),.070,.013);bigotes(s,4,1.25,.45)
    P1=T('hueso','#e8dcc0','#4c3422',esc=.30);P2=T('hueso','#33221a','#1a100c');sel=lambda V,N:(V[:,1]>s.yc-.04-.20*np.clip(-V[:,2],0,1)+.25*np.clip(V[:,2]-.45,0,1))&(Q(V)[:,2]<-.05)&(N[:,1]>-.15);bd=lambda p:.55+.65*np.clip((p[1]-s.yc)/.30,0,1)*np.clip(1.2-abs(p[2]+.15)*1.0,.45,1)
    s.puas(sel,260,(.22,.36),.0095,P1,.75,(0,.25,-1),1900,4,'puas1',.035,bd);s.puas(sel,300,(.15,.26),.0085,P2,.70,(0,.15,-1),2000,4,'puas2',.030,bd);s.puas(lambda V,N:(Q(V)[:,1]>.35)&(Q(V)[:,2]<.35)&(Q(V)[:,2]>-.4),60,(.08,.14),.0065,P1,.55,(0,.2,-1),420,4,'puas3',.025)
    s.tonos('#4c3422','#b8946c',70);s.manto(lambda V,N:(V[:,1]<s.yc-.02)&(V[:,1]>.28)&(Q(V)[:,2]<-.1),420,(.08,.14),None,.055,.25,'m',baja=.9,cae=.1)
    cu=T('cuero','#4c3020','#26170e');so=T('burda','#8c7848');P_,c_,ax=s.collar_(so,.10,.022,1.12,'soga',220);b=P_[np.argmin(P_[:,1])];hu=T('hueso','#dccfac','#9c8a60');s.craneo(b+[0,-.03,.03],.050,hu,s.rig(NK),tris=180)
    s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
