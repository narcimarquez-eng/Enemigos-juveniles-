from vestidor import *;from pelos import _hex
BRUTO={'root':(1.12,1,1.1),'pelvis':(1.12,1,1.1),'spine05':(1.1,1,1.08),'spine04':(1.12,1,1.1),'spine03':(1.2,1,1.12),'spine02':(1.32,1.02,1.18),'spine01':(1.38,1,1.2),'breast':(1.25,1,1.1),'clavicle':(1.35,1.3),'shoulder01':(1.35,1.35),'upperarm':(1.08,1.5),'lowerarm':(1.12,1.45),'wrist':(1.35,1.35),'upperleg':(.86,1.22),'lowerleg':(.88,1.25),'foot':(1.2,1.2),'neck':(.75,1.3),'head':(1.,1.)}
P['brunhild'].update(alto=2.05,marca=.9,bruto=BRUTO,empuna={'L':[-.546,-.246,.805],'R':[0,.7,.72]},pintura='#1c4468')
s=Taller('brunhild');c=s.c;V=c.V;tb=c.t_brazo(V);J=c.J;br=np.isin(c.dom,[n_(x+q) for x in('Arm_Or_Foreleg_','Elbow_Joint_') for q in'LR']);y=V[:,1];pie=J('foot.L')[1];rod=J('lowerleg01.L')[1];cin=c.cintura;M=s.mat;rg=s.rg;hx=c.brazo['L'][0][0]
lino=M('lino','sarga','#cfc6b2','#b0a58e',.92,esc=.05,rel=.35,borde='#8a6c30');azul=M('azul','sarga','#33506f','#223a55',.93,esc=.055,rel=.5,borde='#8a733c');esca=M('escamas','escamas','#a9b0b8','#7d858e',.33,1,esc=.105,rel=1.,desgaste=.4);acero=M('acero','cuero','#a4abb4','#7e868f',.3,1,esc=.2,rel=.2,desgaste=.5);oro=M('oro','cuero','#b8893c','#8a6228',.32,1,esc=.2,rel=.2,desgaste=.5);cuero=M('cuero','cuero','#54331c','#35200f',.6,esc=.16,rel=.6);madera=M('madera','pelo','#6a482a','#46301a',.7,esc=.3,rel=.5);pint=M('pint','pelo','#33567a','#22405e',.6,esc=.35,rel=.45,desgaste=.35);rubio=M('rubio','pelo','#b98744','#946527',.55,esc=.07,rel=.9,desgaste=0,mugre=0);plumon=M('plumon','pelo','#e4e2dc','#c4c8d0',.9,esc=.12,rel=.9,mugre=0)
colisionador(c)
# túnica de lino con manga corta
tr=(c.dom==1)|(c.dom==0)|(c.dom==2)
q=c.concha((tr&(y>cin-.1)&(y<c.cuello-.0))|(br&(tb<.62)),.010,8);tu=obj('tunica',q['V'],q['F'],lino,c.cil(q['V'],q['F']));subdiv(tu);v=verts(tu);t=c.t_brazo(v);man=(np.abs(v[:,0])>hx*.95)&(t>.0);simula(tu,np.where(man,np.clip(1-t*3,0,1),1),24,.25,8,.2,-.12);v=verts(tu);bordea(tu,(man&(c.t_brazo(v)>.52))*1.);s.pon(tu,c.pesa,560)
# coselete de escamas
co=s.concha('coselete',tr&(y>cin-.03)&(y<c.cuello-.075)&(np.abs(V[:,0])<hx*.93),.022,esca,22,fin=5);s.pon(co,c.pesa,820,1.2);bt=BVHTree.FromPolygons([Vector(x) for x in verts(co)],[list(p.vertices) for p in co.data.polygons])
# tirantes, broches y joya
for k,q_ in((1,'L'),(-1,'R')):
    L=[]
    for u in np.linspace(-1,1,16):
        p=c.b.ray_cast(Vector((k*hx*.62,3,.02+u*.10)),Vector((0,-1,0)));L.append([k*hx*.62,(p[0][1] if p[0] is not None else c.cuello-.1)+.016,.02+u*.10])
    s.pieza('tirante'+q_,tubo(L,.028,8,plano=.22,arr=(0,0,1)) if 0 else tubo(L,.024,8,plano=.3,arr=(1,0,0)),cuero,c.pesa,90)
zp=lambda yy:next((3-r[3] for r in[bt.ray_cast(Vector((0,yy,3)),Vector((0,0,-1)))] if r[0] is not None),.15)
yj=c.cuello-.13;s.pieza('joya',une(tubo([[.026*np.cos(a),yj+.026*np.sin(a),zp(yj)+.012] for a in np.linspace(0,2*np.pi,16,endpoint=False)],.007,6,True,arr=(0,0,1)),bola([0,yj,zp(yj)+.01],[.02,.02,.012],12,6)),oro,s.rig('Torso_Main'),120)
# faldas: lino largo, lana azul corta, tiras de cuero
choca(tu,.004);g=falda(c,cin+.02,pie+.20,.25,15,.026,.022,128,30,seed=2);f1=obj('falda1',g[0],g[1],lino,g[2]);v=verts(f1);simula(f1,np.clip((v[:,1]-(cin-.03))/.03,0,1),44,.3,14,.4,0);bordea(f1,(np.arange(len(v))//128>=28)*1.);subdiv(f1);s.pon(f1,lambda V:pesa_falda(c,V,cin,.95),760)
choca(f1,.005);g=falda(c,cin+.025,rod+.13,.23,12,.02,.034,128,22,seed=8,rasga=.0);f2=obj('falda2',g[0],g[1],azul,g[2]);v=verts(f2);simula(f2,np.clip((v[:,1]-(cin-.03))/.03,0,1),40,.35,14,.5,0);bordea(f2,(np.arange(len(v))//128>=19)*1.);subdiv(f2);s.pon(f2,lambda V:pesa_falda(c,V,cin,.3),620)
bf=BVHTree.FromPolygons([Vector(x) for x in verts(f2)],[list(p.vertices) for p in f2.data.polygons]);G1=[];G2=[]
for h in np.linspace(0,2*np.pi,18,endpoint=False)+.17:
    L=[]
    for yy in np.linspace(cin+.02,cin-.23,8):
        r=bf.ray_cast(Vector((2*np.sin(h),yy,2*np.cos(h))),Vector((-np.sin(h),0,-np.cos(h))));L.append(2-r[3] if r[0] is not None else .17)
    L=np.maximum.accumulate(np.array(L))+.011;Pp=[[a*np.sin(h),yy,a*np.cos(h)] for a,yy in zip(L,np.linspace(cin+.02,cin-.23,8))];G1.append(tubo(Pp,[.024]*7+[.012],8,plano=.18,arr=(np.sin(h),0,np.cos(h))));e=np.array(Pp[-1]);G2.append(bola(e+[0,.03,0],[.014,.014,.014],8,5));G2.append(bola(np.array(Pp[3])+np.array([np.sin(h),0,np.cos(h)])*.004,[.009,.009,.009],6,4))
s.pieza('tiras',une(*G1),cuero,lambda V:pesa_falda(c,V,cin),500);s.pieza('tachas',une(*G2),oro,lambda V:pesa_falda(c,V,cin),260,.7)
s.pieza('cinto',cinturon(c,cin+.02,.06,.011,.036),cuero,s.rig('Pelvis_Chassis'),220);zf=c.radio(cin+.02,0)+.047;s.pieza('placa',une(bola([0,cin+.02,zf],[.05,.05,.014],20,8),tubo([[.05*np.cos(a),cin+.02+.05*np.sin(a),zf] for a in np.linspace(0,2*np.pi,22,endpoint=False)],.0065,6,True,arr=(0,0,1))),oro,s.rig('Pelvis_Chassis'),240)
# hombreras de tres láminas
for k,q_ in((1,'L'),(-1,'R')):
    a,b=c.brazo[q_][0],c.brazo[q_][1];ax=(b-a)/np.linalg.norm(b-a);up=np.array([k*.55,.83,0]);up-=ax*(up@ax);up/=np.linalg.norm(up);la=np.cross(ax,up);gs=[];rb=[]
    for j in range(3):
        L=[]
        for u in np.linspace(0,1,8):
            ce=a+ax*(-.08+.08*j+.11*u);R=1.55*(.082-.005*j+.010*np.sin(u*np.pi*.6)+.007*u);L.append([ce+R*(np.cos(f)*up+np.sin(f)*la*.98) for f in np.linspace(-1.75,1.75,24)])
        gs.append(anillos(L,False));rb.append(tubo(L[-1],.0055,6,arr=ax))
    L=[];ce=a+ax*(-.075)
    for u in np.linspace(.05,1,7):L.append([ce-ax*.075*np.cos(u*1.57)+.128*np.sin(u*1.57)*(np.cos(f)*up+np.sin(f)*la*.98) for f in np.linspace(-1.75,1.75,24)])
    gs.append(anillos(L,False));s.pieza('hombrera'+q_,gira(une(*gs)),acero,s.rig('Arm_Or_Foreleg_'+q_),420);s.pieza('hombrera_o'+q_,une(*rb),oro,s.rig('Arm_Or_Foreleg_'+q_),200)
    # brazales y grebas
    a,b=c.brazo[q_][1],c.brazo[q_][2];sel=(c.dom==n_('Elbow_Joint_'+q_))&(tb>1.34)&(tb<1.9);s.pon(s.concha('brazal'+q_,sel,.007,acero,5),s.rig('Elbow_Joint_'+q_),220)
    def aro(bv,a,b,t,hu,nm,gr,rmin,rmax):
        ax=(b-a)/np.linalg.norm(b-a);e1=np.cross(ax,[0,0,1.]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);p=a+(b-a)*t;L=[]
        for x in np.linspace(0,2*np.pi,24,endpoint=False):
            d=np.cos(x)*e1+np.sin(x)*e2;r=bv.ray_cast(Vector(p+2*d),Vector(-d));R=2-r[3] if r[0] is not None else rmin;L.append(p+(np.clip(R,rmin,rmax)+gr)*d)
        s.pieza(nm,tubo(L,.0062,6,True,arr=ax),oro,s.rig(hu),110)
    bra=BVHTree.FromPolygons([Vector(x) for x in V],[list(map(int,f)) for f in c.F if c.dom[f[0]]==n_('Elbow_Joint_'+q_)])
    for t in(.40,.87):aro(bra,a,b,t,'Elbow_Joint_'+q_,'aro%s%d'%(q_,t*10),.01,.025,.10)
    hu='Knee_Hock_'+q_;sel=(c.dom==n_(hu))&(y>pie+.05)&(y<rod-.05);s.pon(s.concha('greba'+q_,sel,.012,acero,5),s.rig(hu),260);a,b=J('lowerleg01.'+q_),J('foot.'+q_);pr=BVHTree.FromPolygons([Vector(x) for x in V],[list(map(int,f)) for f in c.F if c.dom[f[0]]==n_(hu)])
    for t in(.18,.82):aro(pr,a,b,t,hu,'arop%s%d'%(q_,t*10),.016,.03,.13)
    bo,su=bota(c,q_);s.pieza('bota'+q_,bo,cuero,s.rig(hu),280);s.pieza('suela'+q_,su,cuero,s.rig(hu),80);s.pon(s.concha('canya'+q_,(c.dom==n_(hu))&(y>pie-.03)&(y<pie+.12),.010,cuero,8),s.rig(hu),120)
# yelmo alado
cy=s.menton+.71*s.hh;ce=np.array([0,cy,(s.zf+s.zb)/2]);rx,rz=s.rx+.013,(s.zf-s.zb)/2+.015;hy=s.coro-cy+.026
cy_=ce.copy()
def domo(f,h,k=1.):return cy_+np.array([rx*k*np.cos(f)*np.sin(h),hy*k*np.sin(f)**.95 if f>0 else 0,rz*k*np.cos(f)*np.cos(h)])+[0,.022*np.cos(f)*max(0,np.cos(h))**6,0]
hs=np.linspace(0,2*np.pi,48,endpoint=False);s.pieza('yelmo',anillos([[domo(f,h) for h in hs] for f in np.linspace(1.5,0,14)]),acero,s.rig('Head_Helm_Assembly'),460)
G_=[tubo([domo(0,h,1.02) for h in hs],.0125,8,True,plano=.6,arr=(0,1,0)),tubo([domo(f,0,1.012) for f in np.linspace(0,1.5,14)]+[domo(f,np.pi,1.012) for f in np.linspace(1.5,0,14)],.009,8,plano=.6,arr=(1,0,0)),bola(domo(0,0,1.04)+[0,.014,0],[.017,.02,.01],12,6)]
for k in(1,-1):
    G_.append(bola(domo(.18,k*1.45,1.02),[.012,.032,.032],14,8))
s.pieza('yelmo_o',une(*G_[:2]),oro,s.rig('Head_Helm_Assembly'),620);s.pieza('yelmo_d',une(*G_[2:]),oro,s.rig('Head_Helm_Assembly'),220)
# escudo y lanza
d=s.dir['L']([-.546,-.246,.805]);nr=s.dir['L']([.75,.34,.6]);nr-=d*(nr@d);nr/=np.linalg.norm(nr);fo=np.cross(nr,d);ce=s.puno['L']*.72+c.brazo['L'][1]*.28+nr*.075;R=.40;hs=np.linspace(0,2*np.pi,48,endpoint=False);cp=lambda r,h,z=0:ce+nr*(z+.045*(1-(r/R)**2))+r*(np.cos(h)*d+np.sin(h)*fo)
def disco(z,k=1):
    v,f,_=anillos([[cp(r*k,h,z) for h in hs] for r in np.linspace(.02,R,9)]);return v,f,[[[(v[i]-ce)@d,(v[i]-ce)@fo] for i in q] for q in f]
s.pieza('escudo',une(disco(0),disco(-.012)),pint,s.rig('Elbow_Joint_L'),520,1.1);G_=[tubo([cp(R,h,-.006) for h in hs],.0125,8,True,arr=nr),bola([0,0,0],[.07,.07,.07],20,10)];bv_,bf_,bu=G_[1];bq=np.array([cp(0,0,-.01)+a*d+b_*fo+max(0,z)*.85*nr for a,b_,z in bv_]);G_[1]=(bq,bf_,bu);G_.append(tubo([cp(.078,h,.002) for h in hs[::2]],.007,6,True,arr=nr));G_.append(tubo([cp(.235,h,.003) for h in hs],.0045,6,True,arr=nr))
for j in range(8):
    G_.append(tubo([cp(.085+.145*t,j*np.pi/4+.9*t,.003) for t in np.linspace(0,1,9)],np.linspace(.011,.004,9),6,plano=.45,arr=nr));G_.append(bola(cp(.285,j*np.pi/4+.2,.001),.0095,8,5))
s.pieza('escudo_o',une(*G_),oro,s.rig('Elbow_Joint_L'),860,.8);s.pieza('asa',tubo([s.puno['L']+d*t for t in np.linspace(-.09,.09,5)],.012,8),cuero,s.rig('Elbow_Joint_L'),40)
p=s.puno['R'];d=s.dir['R']([0,.7,.72]);d/=np.linalg.norm(d);f=np.cross(d,[1,0,0]);f/=np.linalg.norm(f);l=np.cross(d,f);s.pieza('asta',tubo([p+d*t for t in np.linspace(-.62,.86,14)],.018,8),madera,s.rig('Elbow_Joint_R'),130)
L=[]
for t,w in((0,.013),(.04,.02),(.075,.058),(.12,.052),(.2,.036),(.27,.018),(.31,.002)):L.append([p+d*(.86+t)+f*w*x*1.5+l*yv*(.013 if t>.05 else w) for x,yv in((1,0),(.5,.5),(0,1),(-.5,.5),(-1,0),(-.5,-.5),(0,-1),(.5,-.5))])
s.pieza('punta',gira(anillos(L)),acero,s.rig('Elbow_Joint_R'),120);s.pieza('regaton',une(tubo([p+d*(.80+t) for t in(0,.03,.06,.07)],[.018,.021,.018,.015],10),tubo([p+d*(-.62-t) for t in(-.05,0,.05,.09)],[.017,.017,.011,.002],10),tubo([p+d*(.775+.004*i) for i in range(4)],.0165,8)),oro,s.rig('Elbow_Joint_R'),200)
# cara, trenzas y pelo suelto
s.rostro('eyebrow003',('#6a4a22','#b48a4c'))
Ro,Pu=_hex('#7a5424'),_hex('#dcb670')
for i in range(5):s.at.pon('m%d'%i,mechon(128,384,Ro,Pu,64,rg,.3,3),i*128,0)
for i,(a,b,t) in enumerate((('#eceae4','#cfd6e0','#5a6c86'),('#f0eee8','#d6dbe2','#7888a0'),('#e8e6e0','#ccd2da',None),('#f2f0ea','#dcdfe2',None))):s.at.pon('p%d'%i,pluma(128,384,a,b,rg,t),i*128,384)
for k in(1,-1):
    P_=[[k*s.rx*.80,cy-.05,s.cc[2]-.035],[k*s.rx*1.0,s.menton+.01,s.cc[2]-.02],[k*.10,c.cuello-.02,.07]]
    for yy in np.linspace(c.cuello-.07,cin+.10,5):P_.append([k*.085,yy,(3-bt.ray_cast(Vector((k*.085,min(yy,c.cuello-.1),3)),Vector((0,0,-1)))[3])+.028])
    _,Q=s.trenza(P_,.0165,rubio,800,9,'trenza%d'%k);s.pieza('anilla%d'%k,une(tubo([Q[-3]+[0,-.006*i,0] for i in range(4)],.0165,8),tubo([Q[30]+[0,-.006*i,0] for i in range(3)],.026,10)),oro,s.rig('Torso_Main'),90);w=np.zeros(13);w[1]=1
    for j in range(4):s.ca.carta([Q[-1]+[rg.uniform(-.008,.008),.01-.022*i,.002*j] for i in range(4)],[1,0,j*.8-1.2],.035,'m%d'%j,w)
for i in s.raices(lambda u,x,z,N:(.2<u<.92 and z<-.02 and (abs(x)>.5 or z<-.45)),190):x=V[i,0]/s.rx;s.tira(i,rg.uniform(.28,.42),[x*.15,-1,-.12],.05,'m%d'%rg.integers(5),6,.5,.2,cae=.012)
for i in s.raices(lambda u,x,z,N:(.50<u<.84 and -.4<z<.50 and abs(x)>.70),70):s.tira(i,rg.uniform(.10,.2),[0,-.75,-.75],.04,'m%d'%rg.integers(5),5,.3,.15)
# alas: brazo de plumón, remeras y coberteras
for si,k in(('L',1),('R',-1)):
    W0=s.B['Wing_'+si][:3,3];w=np.zeros(15);w[13+(si=='R')]=1;E=lambda *a:W0+np.array([a[0]*k,a[1],a[2]]);A_=[E(-.02,-.02,.0),E(.20,.17,-.10),E(.42,.36,-.17),E(.62,.60,-.19),E(.85,.80,-.20),E(1.02,.86,-.21),E(1.18,.84,-.22)];t=np.linspace(0,1,24);A_=np.array(A_);LI=np.stack([np.interp(t,np.linspace(0,1,7),A_[:,q]) for q in range(3)],1)
    for _ in range(2):LI[1:-1]=(LI[:-2]+LI[1:-1]*2+LI[2:])/4
    o=s.pieza('ala'+si,tubo(LI,np.interp(t,[0,.4,1],[.052,.04,.018]),10,arr=(0,0,1)),plumon,(lambda w:lambda V:np.tile(w,(len(V),1)))(w),170)
    en=lambda q:np.array([np.interp(q,t,LI[:,j]) for j in range(3)])
    def pl(q,ang,L,an,nom,dz,seg=5,cu=.10):
        p=en(q)+[0,-.012,dz];d=np.array([np.sin(ang)*k,-np.cos(ang),0]);P_=[p+d*L*u+np.array([0,-1,0])*L*cu*u*u+[0,0,-.10*L*u*u] for u in np.linspace(0,1,seg)];P_=np.array(P_);la=np.array([d[1],-d[0],0])*k;s.ca.carta(P_,la,an,nom,w,Nf=np.array([0,.25,1.]),curva=.12)
    for j in range(11):u=j/10;pl(.72+.28*u,.55+1.35*u**1.1,.62+.16*np.sin(u*2.6),.105,'p%d'%(j%2),-.012-.004*j)
    for j in range(13):u=j/12;pl(.16+.56*u,-.02+.5*u,.40+.24*u,.11,'p%d'%(j%2),-.004-.003*j)
    for r,(L1,an,dz) in enumerate(((.33,.085,.012),(.21,.07,.024),(.12,.06,.034))):
        nn=20+r*5
        for j in range(nn):u=j/(nn-1);pl(.08+.92*u,-.05+.62*u+1.05*max(0,u-.7)/.3,L1*(.8+.4*u)*rg.uniform(.92,1.08),an,'p%d'%(2+j%2),dz+.002*(j%2),3)
    for j in range(24):  # espalda del ala
        u=j/23;pl(.08+.92*u,-.05+.62*u+1.05*max(0,u-.7)/.3,.30*(.8+.4*u),.09,'p%d'%(2+j%2),-.05-.002*(j%2),3)
    # alitas del yelmo
    b=domo(.18,k*1.45,1.06);w=np.zeros(15);w[3]=1
    for j in range(8):
        u=j/7;d=np.array([k*(.28+.10*u),1-.55*u,-.35-.75*u]);d/=np.linalg.norm(d);L=.21-.09*u;P_=np.array([b+[k*.004*j,-.01,-.004*j]+d*L*q+np.array([k*.03,0,0])*q*q for q in np.linspace(0,1,4)]);s.ca.carta(P_,np.cross(d,[k,0,0]),.046,'p%d'%(2+j%2),w,Nf=np.array([k,.3,.3]),curva=.12)
vis=np.zeros(19158,bool);vis[:13380]=s.cabV|((c.dom==2)&(y>c.cuello-.14))|((c.dom==1)&(y>c.cuello-.14))|(br&(tb>.35));vis[:13380]&=~(s.cabV&(y>cy+.05))
oj=J('eye.L');pin=lambda Q:((np.abs(Q[:,1]-oj[1]+.004)<.013)&(Q[:,2]>s.cc[2]+.03)&(np.abs(Q[:,0])>.012))*.55
s.piel(vis,3300,(.97,.86,.80,1),0.,.4,pin)
s.acaba();s.glb('n_brunhild.glb',.12)
