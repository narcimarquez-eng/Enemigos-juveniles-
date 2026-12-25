from vestidor import *;from pelos import _hex
P['morgath'].update(empuna={'R':[0,.75,.66]},abierta='L',pintura='#1a2410')
s=Taller('morgath');c=s.c;V=c.V;tb=c.t_brazo(V);J=c.J;br=np.isin(c.dom,[n_(x+q) for x in('Arm_Or_Foreleg_','Elbow_Joint_') for q in'LR']);y=V[:,1];pie=J('foot.L')[1];rod=J('lowerleg01.L')[1];cin=c.cintura;M=s.mat;rg=s.rg;hx=c.brazo['L'][0][0]
negra=M('negra','sarga','#332c3a','#221d28',.95,esc=.06,rel=.6,borde='#3f3126',mugre=.3);mora=M('mora','sarga','#49284e','#2e1933',.93,esc=.055,rel=.55,borde='#2a1c26',mugre=.2);chal=M('chal','sarga','#4a4238','#332d27',.97,esc=.085,rel=.9,borde='#2a241e');fiel=M('fieltro','cuero','#201c24','#141117',.92,esc=.09,rel=.6,mugre=0);cuero=M('cuero','cuero','#4a2e1a','#2c1a0e',.65,esc=.16,rel=.7);oro=M('oro','cuero','#8a6a30','#5c431c',.45,1,esc=.2,rel=.3,desgaste=.5);madera=M('madera','pelo','#4c3826','#2e2015',.8,esc=.16,rel=1.);hueso=M('hueso','cuero','#c6b998','#94835f',.55,esc=.1,rel=.4,mugre=0)
colisionador(c);tr=(c.dom==1)|(c.dom==0)|(c.dom==2)
# vestido: cuerpo con arrugas y mangas hasta la muñeca
q=c.concha((tr&(y>cin-.12)&(y<c.cuello+.01))|(br&(tb<1.55)),.013,7);tu=obj('vestido',q['V'],q['F'],negra,c.cil(q['V'],q['F']));subdiv(tu);v=verts(tu);t=c.t_brazo(v);man=(np.abs(v[:,0])>hx*.95)&(t>0);simula(tu,np.where(man,np.clip(1-t*3,0,1)+np.clip((t-1.48)/.05,0,1),np.clip((v[:,1]-c.cuello+.12)/.05,0,1)+np.clip((cin+.02-v[:,1])/.03,0,1)),24,.25,8,.2,-.13);subdiv(tu);s.pon(tu,c.pesa,860)
# mangas acampanadas y rotas
for q_ in'LR':
    a,b=c.brazo[q_][1],c.brazo[q_][2];ax=(b-a)/np.linalg.norm(b-a);dn=np.array([0,-1.,-.25]);dn-=ax*(dn@ax);dn/=np.linalg.norm(dn);la=np.cross(ax,dn);L=[];m=18;hs=np.linspace(0,2*np.pi,56,endpoint=False);co=np.interp(hs,np.linspace(0,2*np.pi,24),np.r_[(lambda z:z)(rg.uniform(0,1,23)),0]);co[-1]=co[0]
    for t in np.linspace(0,1,m):
        r=.054+.062*t**1.6;L.append([a+ax*(np.linalg.norm(b-a)*(.12+.80*t-.16*co[i]*t**4))+dn*(.10*t**1.8*(.5+.5*np.cos(h)))+(r+.006*np.sin(7*h)*t)*(np.cos(h)*dn+np.sin(h)*la) for i,h in enumerate(hs)])
    g=gira(anillos(L));o=obj('manga'+q_,g[0],g[1],mora,g[2]);bordea(o,(np.arange(len(g[0]))//56>=m-2)*1.);subdiv(o);s.pon(o,s.rig('Elbow_Joint_'+q_),340)
# faldas rotas
choca(tu,.004);g=falda(c,cin+.02,.05,.26,13,.028,.020,128,34,seed=4,rasga=.16);f1=obj('falda1',g[0],g[1],negra,g[2]);v=verts(f1);simula(f1,np.clip((v[:,1]-(cin-.03))/.03,0,1),42,.3,12,.4,0);bordea(f1,(np.arange(len(v))//128>=31)*1.);subdiv(f1);s.pon(f1,lambda V:pesa_falda(c,V,cin,.95),860)
choca(f1,.005);g=falda(c,cin+.025,rod+.02,.24,11,.022,.030,128,24,seed=9,rasga=.30);f2=obj('falda2',g[0],g[1],mora,g[2]);v=verts(f2);simula(f2,np.clip((v[:,1]-(cin-.03))/.03,0,1),40,.3,12,.4,0);bordea(f2,(np.arange(len(v))//128>=22)*1.);subdiv(f2);s.pon(f2,lambda V:pesa_falda(c,V,cin,.4),720)
# cinto, bolsa, frasco y calaverita
s.pieza('cinto',cinturon(c,cin+.02,.05,.010,.032),cuero,s.rig('Pelvis_Chassis'),200);zf=c.radio(cin+.02,0)+.042;s.pieza('hebilla',tubo([[.032*np.cos(a),cin+.02+.036*np.sin(a),zf] for a in np.linspace(0,2*np.pi,16,endpoint=False)],.006,6,True,arr=(0,0,1)),oro,s.rig('Pelvis_Chassis'),110)
def cad(h,dy=0,e=.045):
    r=c.radio(cin+.0,h)+e;return np.array([r*np.sin(h),cin-.02+dy,r*np.cos(h)])
p=cad(-.75,-.07,.052);s.pieza('bolsa',une(bola(p,[.05,.056,.036],16,10),tubo([p+[0,.04,0],p+[0,.06,0],p+[0,.085,0]],[.02,.016,.026],10)),cuero,s.rig('Pelvis_Chassis'),220);p=cad(.62,-.07,.048);s.pieza('craneo',une(bola(p,[.028,.03,.032],14,9),bola(p+[0,-.026,.014],[.018,.016,.018],10,6)),hueso,s.rig('Pelvis_Chassis'),180);p=cad(1.0,-.06,.045)
s.pieza('cuerdas',une(tubo([p+[0,.055,0],p+[-.03,.04,.02],cad(.62,-.04,.048)],.004,5),tubo([cad(.62,.02,.05),cad(.62,-.045,.048)],.004,5)),cuero,s.rig('Pelvis_Chassis'),50)
# capa vieja y chal simulado
g=capa(c,c.hombro,.14,.58,5,.024,80,38,.05,5,.22);choca(f2,.006);ca=obj('capa',g[0],g[1],negra,g[2]);fila=np.arange(len(g[0]))//80;simula(ca,np.where(fila<=1,1,0),40,.3,14,.5,0);bordea(ca,(fila>=36)*1.);subdiv(ca)
def wc(V):
    o=np.zeros((len(V),13));t=np.clip((c.cintura-V[:,1])/.7,0,1)*.75;o[:,1]=1-t;o[:,0]=t;return o
s.pon(ca,wc,560)
s.poncho('chal',.36,chal,720,rasga=.30,seed=6,sobre=(ca,),r0=.075)
# botas puntiagudas
for q_ in'LR':
    hu='Knee_Hock_'+q_;bo,su=bota(c,q_,.010,.06);s.pieza('bota'+q_,bo,cuero,s.rig(hu),260);s.pieza('suela'+q_,su,fiel,s.rig(hu),80);s.pon(s.concha('canya'+q_,(c.dom==n_(hu))&(y>pie-.03)&(y<pie+.2),.012,cuero,8),s.rig(hu),170)
# sombrero: ala caída y copa doblada
cy=s.menton+.77*s.hh;ce=np.array([0,cy,(s.zf+s.zb)/2]);rx,rz=s.rx+.012,(s.zf-s.zb)/2+.012;hs=np.linspace(0,2*np.pi,56,endpoint=False);L=[]
def inc(p):p=np.array(p);d=p-ce;return ce+d+np.array([0,.13*d[2],0])
for t in np.linspace(1,0,12):  # ala por abajo
    k=.17*t;L.append([inc(ce+[(rx+k)*np.sin(h),.010*np.sin(2*h+.6)*t*2-.03*t*t+.014*np.sin(5*h+1)*t*t,(rz+k)*np.cos(h)]) for h in hs])
ala=list(L);L=[]
for t in np.linspace(0,1,34):
    r=(1-t)**.9*1.0+.02;cx=.02*np.sin(t*7)+.13*max(0,t-.55)**1.5*3.2;zz=-.10*t-.42*max(0,t-.5)**1.6;yy=.44*t-.55*max(0,t-.62)**1.7;ar=1+.055*np.sin(t*46)*(t>.12);L.append([inc(ce+[rx*r*ar*np.sin(h)+cx,yy+.012*np.sin(3*h+t*20)*(t>.1),rz*r*ar*np.cos(h)+zz]) for h in hs])
G1=anillos(ala);o=s.pieza('ala',G1,fiel,s.rig('Head_Helm_Assembly'),420);modif(o,'SOLIDIFY',thickness=.008,offset=0);aplica(o);s.pieza('copa',gira(anillos(L)),fiel,s.rig('Head_Helm_Assembly'),620)
s.pieza('cinta',gira(anillos([[inc(ce+[(rx*(1.03-.8*(t+.01))+.010+e)*np.sin(h),.44*t+.0,(rz*(1.03-.8*(t+.01))+.010+e)*np.cos(h)-.10*t]) for h in hs] for t,e in((.012,0),(.016,.004),(.10,.004),(.105,0))])),mora,s.rig('Head_Helm_Assembly'),220)
bq=ce+[0,.44*.055,rz*.99+.012];s.pieza('hebillon',tubo([inc(bq+[.030*np.sign(np.cos(a))*abs(np.cos(a))**.4,.026*np.sign(np.sin(a))*abs(np.sin(a))**.4,0]) for a in np.linspace(0,2*np.pi,20,endpoint=False)],.0055,6,True,arr=(0,0,1)),oro,s.rig('Head_Helm_Assembly'),130)
# bastón retorcido con garra y cristal
p=s.puno['R'];d=s.dir['R']([0,.75,.66]);d/=np.linalg.norm(d);f=np.cross(d,[1,0,0]);f/=np.linalg.norm(f);l=np.cross(d,f);Lb,Lt=-.62,.66;t=np.linspace(0,1,40);Pp=[p+d*(Lb+(Lt-Lb)*u)+(f*.020*np.sin(u*9)+l*.016*np.sin(u*13+1))*min(1,abs(u-.485)*7) for u in t]
s.pieza('baston',tubo(Pp,.016+.004*np.sin(t*31)+.006*t+.003*np.sin(t*77),10),madera,s.rig('Elbow_Joint_R'),420);tp=np.array(Pp[-1]);cr=tp+d*.10;G_=[]
for j in range(5):
    a=j*2*np.pi/5;u=np.cos(a)*f+np.sin(a)*l;G_.append(tubo([tp-d*.03,tp+d*.02+u*.035,tp+d*.075+u*.062,tp+d*.13+u*.052,tp+d*.175+u*.022],[.012,.013,.011,.008,.002],7,arr=u+d*.2))
s.pieza('garra',une(*G_),madera,s.rig('Elbow_Joint_R'),420);s.pieza('atado',tubo([p+d*(.42+.012*i)+0*f for i in range(6)],.026,10),cuero,s.rig('Elbow_Joint_R'),60)
# cristal y llama de la mano: luz propia
def luz(g,hueso,uvn):
    V_=[];N_=[];I=[]
    for q in g[1]:
        P_=g[0][q];nn=np.cross(P_[1]-P_[0],P_[2]-P_[0]);nn=nn/(np.linalg.norm(nn)+1e-12);b_=len(V_);V_+=list(P_);N_+=[nn]*len(q);I+=[[b_,b_+k,b_+k+1] for k in range(1,len(q)-1)]
    V_=np.array(V_);I=np.array(I);ar=np.linalg.norm(np.cross(V_[I[:,1]]-V_[I[:,0]],V_[I[:,2]]-V_[I[:,0]]),axis=1);I=I[ar>1e-9];ce_=V_.mean(0);k=np.einsum('ij,ij->i',np.array(N_)[I[:,0]],V_[I].mean(1)-ce_)<0;I[k]=I[k][:,[0,2,1]];N_=np.array(N_);N_[np.unique(I[k])]*=-1;w=np.zeros((len(V_),13));w[:,n_(hueso)]=1;j_,w_=cuatro(w);return dict(V=V_,N=N_,UV=np.zeros((len(V_),2)),J=j_,W=w_,I=I)
cv,cf,cu=bola([0,0,0],[1,1,1],6,4);cv=np.array([cr+f*a*.028+l*b_*.028+d*z*.055 for a,z,b_ in cv]);pl=s.puno['L']*1.;dl=np.array([0,1.,0]);nz_=s.puno['L']-J('wrist.L');nz_/=np.linalg.norm(nz_);G2=[]
ori=J('wrist.L')+nz_*.07;k_=s.h.H[s.h.b('finger3-2.L')];m_=(s.h.T[s.h.b('finger3-3.L')]-s.h.H[s.h.b('finger3-1.L')]);m_=m_-nz_*(m_@nz_);m_/=np.linalg.norm(m_);ori=J('wrist.L')+nz_*.09+m_*.055;G2.append(bola(ori,.026,10,7))
for j in range(7):
    a=j*2*np.pi/7;e=np.array([np.cos(a),0,np.sin(a)]);h_=.09+.05*(j%3);G2.append(tubo([ori+e*.014,ori+e*.030+dl*h_*.3,ori+e*.022+dl*h_*.65,ori+e*.034*np.sin(j)+dl*h_],[.011,.011,.006,.0008],5))
E_=lambda n:dict(name=n,pbrMetallicRoughness=dict(baseColorFactor=[.35,.75,.12,1],metallicFactor=0,roughnessFactor=.35),emissiveFactor=[.16,.5,.04])
ex=[(s.junta([luz((cv,cf,cu),'Elbow_Joint_R',0),luz(une(*G2),'Elbow_Joint_L',0)]),E_('morgath_brillo'))]
# cara, dientes, greñas
s.rostro('eyebrow008',('#5a564e','#b8b2a4'))
for i in range(6):s.at.pon('m%d'%i,mechon(128,384,_hex('#55524c'),_hex('#c9c5ba'),26,rg,.5,9),i*128,0)
for i in s.raices(lambda u,x,z,N:(.2<u<.95 and z<-.0 and (abs(x)>.5 or z<-.45)),180):x=V[i,0]/s.rx;s.tira(i,rg.uniform(.25,.5),[x*.35,-1,-.12],.05,'m%d'%rg.integers(6),7,.5,.35,onda=.10,cae=.03)
for i in s.raices(lambda u,x,z,N:(.52<u<.9 and -.1<z<.62 and abs(x)>.62),50):x=np.sign(V[i,0]);s.tira(i,rg.uniform(.22,.4),[x*.45,-1,.10],.035,'m%d'%rg.integers(6),7,.5,.4,onda=.10,cae=.03)
vis=np.zeros(19158,bool);vis[:13380]=s.cabV|((c.dom==2)&(y>c.cuello-.12))|((c.dom==1)&(y>c.cuello-.07)&(np.abs(V[:,0])<.12))|(br&(tb>1.4));vis[:13380]&=~(s.cabV&(y>cy+.05))
nz=[V[i] for i in np.where(s.cabV)[0][rg.permutation(s.cabV.sum())[:14]]]
def lun(Q):return np.clip(1-np.min([np.linalg.norm(Q-p_,axis=1) for p_ in nz],0)/.007,0,1)*.7
s.piel(vis,3300,srgb('#64763f'),.6,1.2,lun)
s.acaba();s.glb('n_morgath.glb',.45,ex)
