from vestidor import *;from pelos import _hex
BRUTO={'root':(1.2,1,1.2),'pelvis':(1.2,1,1.2),'spine05':(1.2,1,1.2),'spine04':(1.28,1.02,1.25),'spine03':(1.42,1.05,1.32),'spine02':(1.6,1.08,1.42),'spine01':(1.7,1.05,1.42),'breast':(1.6,1.1,1.42),'clavicle':(1.55,1.55),'shoulder01':(1.6,1.6),
 'upperarm':(1.12,1.85),'lowerarm':(1.2,1.75),'wrist':(1.55,1.55),'upperleg':(.74,1.38),'lowerleg':(.76,1.45),'foot':(1.4,1.4),'neck':(.55,1.6),'head':(1.05,1.05)}
P['ragnvald'].update(empuna={'L':[.12,.35,.93],'R':[-.12,.35,.93]},pintura='#22364a',alto=2.2,marca=.75,bruto=BRUTO,macro=macro('male','young',{'max':1.},{'average':.4,'max':.6},.5))
s=Taller('ragnvald');c=s.c;V=c.V;tb=c.t_brazo(V);J=c.J;br=np.isin(c.dom,[n_(x+q) for x in('Arm_Or_Foreleg_','Elbow_Joint_') for q in'LR']);y=V[:,1];pie=J('foot.L')[1];rod=J('lowerleg01.L')[1];pn=c.pi
cin=c.cintura-.02
M=s.mat
lino=M('lino','sarga','#6a5c48','#4c4234',.92,esc=.05,rel=.35);lana=M('lana','sarga','#2c4358','#1d2e40',.95,esc=.06,rel=.55,borde='#77602c');malla=M('malla','malla','#8e9298','#6a6c70',.42,.9,esc=.085,rel=1.);cuero=M('cuero','cuero','#4a2c18','#2e1a0e',.6,esc=.16,rel=.6);cuero2=M('cuero2','cuero','#2a1c12','#1a110a',.62,esc=.16,rel=.6);hierro=M('hierro','cuero','#9a9ea4','#74787e',.34,1,esc=.2,rel=.25,desgaste=.6);bron=M('bronce','cuero','#a87a34','#7c5620',.36,1,esc=.2,rel=.25,desgaste=.6);madera=M('madera','pelo','#5c3c22','#3a2413',.75,esc=.3,rel=.5);roja=M('roja','sarga','#5a1a16','#3c100e',.95,esc=.06,rel=.5,borde='#6e5426');suela=M('venda','sarga','#8a7a60','#5e5240',.95,esc=.05,rel=.5)
colisionador(c)
# pantalón con caída
sel=(pn|(c.dom==0))&(y>pie+.04)&(y<cin+.05)
q=c.concha(sel,.012,5);pan=obj('pantalon',q['V'],q['F'],lino,c.cil(q['V'],q['F']));subdiv(pan);v=verts(pan);simula(pan,np.where((v[:,1]>cin-.03)|(v[:,1]<rod-.08),1,0),24,.2,12,.3,-.05,grav=.25);subdiv(pan);s.pon(pan,c.pesa,420)
# vendas en las pantorrillas
for k in'LR':
    a,b=J('lowerleg01.'+k),J('foot.'+k);L=[];n=26;bv=BVHTree.FromPolygons([Vector(x) for x in V],[list(map(int,f)) for f in c.F if c.dom[f[0]]==n_('Knee_Hock_'+k)])
    for i in range(60):
        t=i/59;p=a+(b-a)*(.14+.78*t);th=np.linspace(0,2*np.pi,n,endpoint=False);R=np.array([2-(bv.ray_cast(Vector(p+2*np.array([np.sin(h),0,np.cos(h)])),Vector((-np.sin(h),0,-np.cos(h))),2.)[3] or 1.95) if abs(p[0]+2*np.sin(h))>0 else .06 for h in th]);R=np.clip(R,.03,.19)
        L.append(np.stack([p[0]+(R+.013+.006*((t*9+th/6.283)%1))*np.sin(th),p[1]+0*th,p[2]+(R+.013+.006*((t*9+th/6.283)%1))*np.cos(th)],1))
    s.pieza('vendas'+k,anillos(L),suela,s.rig('Knee_Hock_'+k),190)
    # botas
    bo,su=bota(c,k);s.pieza('bota'+k,bo,cuero2,s.rig('Knee_Hock_'+k),300);s.pieza('suela'+k,su,cuero,s.rig('Knee_Hock_'+k),90);sel=(c.dom==n_('Knee_Hock_'+k))&(y>pie-.03)&(y<pie+.15);s.pon(s.concha('canya'+k,sel,.014,cuero2,8),s.rig('Knee_Hock_'+k),150)
    g=cinturon(c,pie+.125,.04,.010,.012,bvh=BVHTree.FromPolygons([Vector(x-[J('foot.'+k)[0],0,J('foot.'+k)[2]]) for x in V],[list(map(int,f)) for f in c.F if c.dom[f[0]]==n_('Knee_Hock_'+k)]),n=40);g=(g[0]+[J('foot.'+k)[0],0,J('foot.'+k)[2]],g[1],g[2]);s.pieza('cana'+k,g,cuero,s.rig('Knee_Hock_'+k),110)
# túnica: cuerpo y mangas
sel=(((c.dom==1)|(c.dom==0)|(c.dom==2))&(y>cin-.08)&(y<c.cuello+.02))|(br&(tb<.40))
q=c.concha(sel,.016,8);tu=obj('tunica',q['V'],q['F'],lana,c.cil(q['V'],q['F']));subdiv(tu);v=verts(tu);t=c.t_brazo(v);man=(np.abs(v[:,0])>c.brazo['L'][0][0]*.9)&(t>0);simula(tu,np.where(man,np.clip(1-t*4,0,1),1),30,.3,8,.2,-.10);v=verts(tu);t=c.t_brazo(v);bordea(tu,(man&(t>.34)).astype(float));subdiv(tu);s.pon(tu,c.pesa,700)
# cota de malla hasta la cadera, con manga corta
sel=(((c.dom==1)|(c.dom==0)|(c.dom==2))&(y>cin-.02)&(y<c.cuello-.0))|(br&(tb<.20));co=s.concha('cota',sel,.03,malla,10);s.pon(co,c.pesa,760,1.15)
bt=BVHTree.FromPolygons([Vector(x) for x in verts(co)],[list(p.vertices) for p in co.data.polygons])
# faldones: malla corta sobre lana larga
g=falda(c,cin+.02,rod+.09,.12,14,.014,.036,120,24,seed=3);choca(pan,.006);fa=obj('faldon',g[0],g[1],lana,g[2]);v=verts(fa);simula(fa,np.clip((v[:,1]-(cin-.03))/.03,0,1),42,.35,14,.6,0);v=verts(fa);bordea(fa,(np.arange(len(v))//120>=22)*1.);subdiv(fa);s.pon(fa,lambda V:pesa_falda(c,V,cin,.25),620)
g=falda(c,cin+.03,cin-.24,.055,11,.007,.036,120,14,seed=6);fm=obj('faldon_malla',g[0],g[1],malla,g[2]);subdiv(fm);s.pon(fm,lambda V:pesa_falda(c,V,cin),420,1.15)
# cinturón, hebilla y tahalí
g=cinturon(c,cin+.015,.062,.011,.036);s.pieza('cinto',g,cuero,s.rig('Pelvis_Chassis'),260)
zf=c.radio(cin+.015,0)+.05;a=np.linspace(0,2*np.pi,20,endpoint=False);s.pieza('hebilla',une(tubo([[.042*np.sign(np.cos(x))*abs(np.cos(x))**.5,cin+.015+.042*np.sign(np.sin(x))*abs(np.sin(x))**.5,zf+.004] for x in a],.0075,8,True,arr=(0,0,1)),tubo([[-.045,cin+.015,zf+.008],[0,cin+.015,zf+.013],[.045,cin+.015,zf+.008]],.006,6)),bron,s.rig('Pelvis_Chassis'),220)
for k in range(9):
    h=-1.1+k*.275
    if abs(h)>.2:r=c.radio(cin+.015,h)+.049;s.pieza('tach%d'%k,bola([r*np.sin(h),cin+.015,r*np.cos(h)],[.011,.011,.006],8,4),bron,s.rig('Pelvis_Chassis'),24)
# punta colgante del cinto
s.pieza('punta',tubo([[.05,cin,zf-.002],[.07,cin-.07,zf+.012],[.074,cin-.16,zf+.03],[.07,cin-.24,zf+.045]],.022,8,plano=.18,arr=(0,0,1)),cuero,s.rig('Pelvis_Chassis'),60)
# tahalí cruzado
L=[];n=60
for i in range(n):
    h=2*np.pi*i/n;yy=(cin+.30)+.20*np.sin(h-.12) ;r=bt.ray_cast(Vector((3*np.sin(h),yy,3*np.cos(h))),Vector((-np.sin(h),0,-np.cos(h))));p=np.array([np.sin(h),0,np.cos(h)])
    d=3-r[3] if r[0] is not None else .16
    if abs(p[0]*d)>c.brazo['L'][0][0]*.93:d=c.brazo['L'][0][0]*.93/abs(p[0])
    L.append(p*(d+.008)+[0,yy,0])
s.pieza('tahali',tubo(L,.026,8,True,plano=.22,arr=(0,1,0)),cuero,c.pesa,260)
# brazales
for k in'LR':
    a,b=c.brazo[k][1],c.brazo[k][2];ax=(b-a)/np.linalg.norm(b-a);sel=(c.dom==n_('Elbow_Joint_'+k))&(tb>1.36)&(tb<1.9);bz=s.concha('brazal'+k,sel,.006,cuero,4);s.pon(bz,s.rig('Elbow_Joint_'+k),220)
    e1=np.cross(ax,[0,0,1.]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1)
    for t in(.48,.86):
        p=a+(b-a)*t;h=np.linspace(0,2*np.pi,24,endpoint=False);R=[2-(c.b.ray_cast(Vector(p+2*(np.cos(x)*e1+np.sin(x)*e2)),Vector(-(np.cos(x)*e1+np.sin(x)*e2)),2.05)[3] or 1.96) for x in h];s.pieza('aro%s%d'%(k,t*10),tubo([p+(max(.025,min(r,.13))+.009)*(np.cos(x)*e1+np.sin(x)*e2) for x,r in zip(h,R)],.0065,6,True,arr=ax),bron,s.rig('Elbow_Joint_'+k),110)
# capa
g=capa(c,c.hombro,rod-.18,.95,6,.03,80,38,.045,2,.10);choca(co);choca(fa);ca=obj('capa',g[0],g[1],roja,g[2]);fila=np.arange(len(g[0]))//80;simula(ca,np.where(fila<=1,1,0),48,.3,14,.5,0);bordea(ca,(fila>=36)*1.);subdiv(ca)
def wc(V):
    o=np.zeros((len(V),13));t=np.clip((c.cintura-V[:,1])/.7,0,1)*.75;o[:,1]=1-t;o[:,0]=t;return o
s.pon(ca,wc,560)
# casco de gafas
cy=s.menton+.60*s.hh;ce=np.array([0,cy,(s.zf+s.zb)/2]);rx,rz=s.rx+.016,(s.zf-s.zb)/2+.018;hy=s.coro-cy+.024
def domo(f,h,k=1.):return ce+np.array([rx*k*np.cos(f)*np.sin(h),hy*k*np.sin(f)**.92 if f>0 else 0,rz*k*np.cos(f)*np.cos(h)])
hs=np.linspace(0,2*np.pi,48,endpoint=False);s.pieza('casco',anillos([[domo(f,h) for h in hs] for f in np.linspace(1.5,0,14)][::1]),hierro,s.rig('Head_Helm_Assembly'),520)
G_=[tubo([domo(f,h,1.012) for f in np.linspace(0,1.5,14)],.0105,8,plano=.5,arr=np.cross([np.sin(h),0,np.cos(h)],[0,1,0])) for h in(0,np.pi/2,np.pi,3*np.pi/2)]
G_.append(tubo([domo(0,h,1.02)+[0,.006,0] for h in hs],.0165,8,True,plano=.5,arr=(0,1,0)));G_.append(bola(domo(1.5,0,1.03),[.016,.03,.016],10,6))
oj=[J('eye.'+k) for k in'LR']
for k,o_ in zip((1,-1),oj):
    zz=ce[2]+rz*1.02;G_.append(tubo([[o_[0]+k*.003+.036*np.cos(x),o_[1]+.002+.026*np.sin(x),zz-.012-4.2*(o_[0]+.036*np.cos(x))**2] for x in np.linspace(0,2*np.pi,22,endpoint=False)],.0072,7,True,arr=(0,0,1)))
nz=V[s.cabV][:,2].max();G_.append(tubo([[0,cy+.01,ce[2]+rz*1.03],[0,cy-.03,ce[2]+rz*1.04],[0,oj[0][1]-.03,nz+.008],[0,oj[0][1]-.05,nz+.014]],[.011,.013,.014,.009],8,plano=.55,arr=(0,0,1)))
s.pieza('casco_b',une(*G_),bron,s.rig('Head_Helm_Assembly'),1150)
# cortina de malla en la nuca
L=[]
for t in np.linspace(0,1,8):
    L.append([[ (rx+.004+.035*t)*np.sin(h),cy-.0-.15*t,ce[2]+(rz+.004+.02*t)*np.cos(h)] for h in np.linspace(1.35,2*np.pi-1.35,40)])
s.pieza('almofar',anillos(L,False),malla,s.rig('Head_Helm_Assembly'),180)
# hachas
for k in'LR':
    d=s.dir[k]([.12 if k=='L' else -.12,.35,.93]);f=s.dir[k]([0,-.93,.35]);ma,ho=hacha(s.puno[k],d,f,.92,.31);s.pieza('mango'+k,ma,madera,s.rig('Elbow_Joint_'+k),120);s.pieza('hoja'+k,ho,hierro,s.rig('Elbow_Joint_'+k),260,liso=False);
    p=s.puno[k];s.pieza('cuerda'+k,tubo([p+d*(.42+.02*i) +0*f for i in range(5)],.021,8,arr=f),cuero,s.rig('Elbow_Joint_'+k),40)
# dientes y cara
s.rostro('eyebrow008',('#5a2410','#b05a24'),brillo=0)
# barba y melena pelirrojas
rz_,pu=_hex('#5a2208'),_hex('#c8702c')
for i in range(8):s.at.pon('m%d'%i,mechon(128,384,rz_,pu,46,s.rg),i*128,0)
for i in range(4):s.at.pon('p%d'%i,mechon(128,384,_hex('#33261a'),_hex('#94795a'),95,s.rg,.6,7,1.2),i*128,384)
s.at.pon('corto',mechon(128,256,rz_,pu,60,s.rg,.5),512,384)
ch=s.menton;H=s.hh;cen=s.cc-[0,.0,.02];cand=np.where(s.cabV)[0];rg=s.rg
def raices(f,n):
    q=[i for i in cand if f((V[i,1]-ch)/H,V[i,0]/s.rx,(V[i,2]-s.cc[2])/(s.zf-s.cc[2]),c.N[i])];rg.shuffle(q);return q[:n]
def tira(i,L,dirs,an,nom,seg=5,caida=.6,fuera=.35,w=None):
    p=V[i]-c.N[i]*.004;d=np.array(dirs,float)+c.N[i]*fuera;d/=np.linalg.norm(d);P_=[p];
    for k in range(seg-1):
        d=d+np.array([0,-1,0])*caida/seg*1.6;d/=np.linalg.norm(d);P_.append(P_[-1]+d*L/(seg-1))
    P_=np.array(P_);lado=np.cross(c.N[i],d);lado=lado if np.linalg.norm(lado)>.1 else np.array([1,0,0]);s.ca.carta(P_,lado,np.array([.8,1,1,.95,.8])[:seg]*an,nom,c.P[i] if w is None else w,cen)
mj=np.zeros(13);mj[n_('Articulated_Lower_Jaw')]=1
for i in raices(lambda u,x,z,N:(u<.30 and z>-.1 and (u<.2 or abs(x)>.42) and u>-.05),120):
    u=(V[i,1]-ch)/H;x=V[i,0]/s.rx;tira(i,rg.uniform(.17,.29)*(1.25-.7*abs(x)),[-x*.25,-1,.25],.055,'m%d'%rg.integers(8),w=mj,fuera=.5)
for i in raices(lambda u,x,z,N:(.215<u<.29 and abs(x)<.42 and z>.6),26):
    x=V[i,0]/s.rx;tira(i,.075,[np.sign(x)*1.1,-.6,.15],.03,'m%d'%rg.integers(8),4,.9,.35)
for i in raices(lambda u,x,z,N:(.28<u<.62 and z<-.05),90):
    x=V[i,0]/s.rx;tira(i,rg.uniform(.2,.3),[x*.2,-1,-.1],.05,'m%d'%rg.integers(8),5,.5,.3)
# manto de piel en los hombros
hx=c.brazo['L'][0][0]
S_=[i for i in range(len(V)) if (c.dom[i] in(1,2,5,7)) and y[i]>c.hombro-.13 and abs(V[i,0])<hx*1.32 and (c.N[i][1]>.05 or V[i,2]<.02) and y[i]<c.cuello+.02 and not(V[i,2]>.06 and abs(V[i,0])<.12)];rg.shuffle(S_)
sm=np.zeros(len(V),bool);sm[S_]=True
q=[i for i in S_][:640]
for i in q:
    p=V[i]+c.N[i]*.036;d=np.array([V[i,0]*2.2,-.55,(V[i,2])*2.])+c.N[i]*.55;d/=np.linalg.norm(d);L=rg.uniform(.11,.19);P_=np.array([p,p+d*L*.5,p+d*L*.92+[0,-.02,0]]);la=np.cross(d,c.N[i])+rg.normal(0,.35,3);s.ca.carta(P_,la,[.09,.10,.07],'p%d'%rg.integers(4),c.P[i],p-c.N[i]*.12)
# piel visible: cabeza, cuello y manos
vis=np.zeros(19158,bool);vis[:13380]=s.cabV|((c.dom==2)&(y>c.cuello-.12))|((c.dom==1)&(y>c.cuello-.07)&(np.abs(V[:,0])<.14))|(br&(tb>.22));vis[:13380]&=~(s.cabV&(y>cy+.06))
def pinta(Q):
    z=(Q[:,1]-oj[0][1]);tq=c.t_brazo(Q);tat=(np.abs(Q[:,0])>.3)&(tq>.2)&(tq<1.3)&(np.abs(((tq*2.6+np.sin(Q[:,2]*22)*.22)%1)-.5)<.17);return np.where(tat,0,((np.abs(z)<.03)&(Q[:,2]>s.cc[2]+.02)&(np.abs(Q[:,0])<.2))*.62*(np.abs(Q[:,0])>.012))
s.piel(vis,4300,(.93,.82,.75,1),0.,.75,pinta)
s.acaba();s.glb('n_ragnvald.glb',.12)
