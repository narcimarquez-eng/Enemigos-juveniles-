# Monstruos con cabeza de animal o de otro mundo: cabezas de cabezas.py sobre la misma sastrería.
from monstruos import *
import cabezas as cz
_fin=Sastre.fin
def _fin2(s,*a,**k):
    if not s.ca.W:  # el GLB siempre lleva material de pelo: un mechón mínimo dentro de la cabeza
        s.tonos('#201810','#403020',12);p=s.cc;w=np.zeros(13);w[n_(s.H)]=1;s.ca.carta(np.array([p,p+[0,.004,0],p+[0,.008,0]]),np.array([1.,0,0]),[.004]*3,s._m('m'),w,p-[0,0,.1])
    return _fin(s,*a,**k)
Sastre.fin=_fin2
def _rota(s,V,a=-.8,b=-1.7):
    """Pesos de cuello: cabeza arriba, tronco abajo. a,b en unidades de cabeza."""
    U=s.U;t=np.clip((V[:,1]-(s.oj[1]+b*U))/((a-b)*U),0,1);o=np.zeros((len(V),13));o[:,n_(s.H)]=t;o[:,n_('Torso_Main')]=1-t;return o
def _uv(V,F):
    c=V[:,:2].mean(0);a=np.arctan2(V[:,0]-c[0],V[:,1]-c[1])*.12;U=np.stack([a,V[:,2]+V[:,1]*.5],1)[F];p=2*np.pi*.12;d=U[:,:,0]-U[:,:1,0];U[:,:,0]-=p*np.round(d/p);return list(U)
def _iris(c,r,d,a,b):
    """Pupila: casquete pegado al globo del ojo, de medio ancho a y medio alto b."""
    x=np.cross([0,1.,0],d);x/=np.linalg.norm(x);y=np.cross(d,x);n=16;V=[d*1.035]
    for f in(.55,1.):
        for h in np.linspace(0,2*pi,n,endpoint=False):q=d+f*(a*np.cos(h)*x+b*np.sin(h)*y);V.append(q/np.linalg.norm(q)*(1.035-.02*(f==1)))
    V=c+r*np.array(V);F=[]
    for i in range(n):j=(i+1)%n;F+=[[0,1+i,1+j],[1+i,1+n+i,1+n+j],[1+i,1+n+j,1+j]]
    return V,F,[V[f][:,:2] for f in F]
def cabeza(s,id,mat,k=1.25,patron=None,ojo='#ffc040',pupila=True,tris=2600,mj=None,dz=0.,fuerza=.5):
    s.U=U=s.hh*.5*k;s.O=np.array([0,s.oj[1],s.cc[2]+dz]);s.P=lambda x,y,z:s.O+np.array([x,y,z],float)*U
    c,j,o=getattr(cz,id)()
    def pon(nom,L,m,W,t,paso=.035,rel=None,pat=None):
        V,F=cz.malla(L,paso,rel=rel);q=s.pieza(nom,(s.O+V*U,F.tolist(),_uv(V*U,F)),m,W,t,1.5)
        if pat:bordea(q,np.clip(pat(V),0,1))
        return q
    s.sdf=pon;pon('cabeza',c,mat,lambda V:_rota(s,V),tris,rel=cz.RELIEVE.get(id),pat=patron)
    if j:pon('mandibula',j,mj or mat,s.rig(MAND),tris//5,pat=patron)
    for p,r in o:
        for k_ in(1,-1):
            q=np.array([p[0]*k_,p[1],p[2]]);s.luz(bola(s.P(*q),r*U,18,12),s.H,ojo,fuerza)
            if pupila:d=np.array([k_*.75,.05,.66]) if pupila in(True,'r') else np.array([k_*pupila,.05,1.]);d/=np.linalg.norm(d);s.pieza('pupila%d'%k_,_iris(s.P(*q),r*U,d,*((.46,.46) if pupila=='r' else (.20,.62))),s.T('laca','#0a0808',rug=.15),s.rig(s.H),60)
def dientes(s,pts,mat,h,r,rig,sube=1,par=True,dz=0.,n=16):
    U=s.U;s.pieza('dientes%d'%len(s.pr),une(*[tubo([s.P(k*x,y,z),s.P(k*x*(.98),y+sube*h*f,z+dz*h)],[r*U*min(1,f+.2),.001],6,arr=(0,0,1)) for x,y,z,*q in pts for f in[q[0] if q else 1.] for k in((1,-1) if par and x>.02 else (1,))]),mat,rig,n*len(pts))
def nemes(s,mat,or_=None,ab=.62,k=1.0,baja=-1.75,tris=640):
    """Tocado egipcio de tela rayada."""
    P=s.P;L=[];n=61;hs=np.linspace(ab,2*pi-ab,n)
    for t in np.linspace(0,1,22):
        if t<.45:f=(1-t/.45)*1.45;y=.30+.85*np.sin(f);rx=.90*np.cos(f)+.02;rz=.98*np.cos(f)+.02
        else:u=(t-.45)/.55;y=.30+(baja-.30)*u;rx=.92+.55*np.sin(min(u*1.5,1)*pi/2);rz=.98-.05*u
        L.append([P(rx*k*np.sin(h)*(1+.02*np.cos(h*22)*(t>.45)),y,-.08+rz*k*np.cos(h)) for h in hs])
    g=anillos(L,False);v=g[0];n_v=np.cross(v[n*12]-v[n*11],v[n*11+1]-v[n*11])@(v[n*11]-s.P(0,.3,0));o=s.pieza('nemes',g if n_v>0 else gira(g),mat,lambda V:_rota(s,V,-.6,-2.),tris);modif(o,'SUBSURF',levels=1,render_levels=1);aplica(o);v=verts(o);bordea(o,(((v[:,1]-s.O[1])/s.U*3.2)%1<.42)*1.);modif(o,'SOLIDIFY',thickness=.010,offset=-1);aplica(o)
    if or_:s.pieza('diadema',tubo([P(.94*k*np.sin(h),.34,-.08+1.02*k*np.cos(h)) for h in np.linspace(-pi,pi,40,endpoint=False)],.012,8,True),or_,s.rig(s.H),200)
def collar(s,mats,bt,a0=.105,paso=.036):
    c=s.c;z0=c.J('neck01')[2]-.01
    for j,m in enumerate(mats):
        L=[]
        for a in(a0+paso*j,a0+paso*(j+.5),a0+paso*(j+1)):
            R_=[]
            for h in np.linspace(0,2*pi,72,endpoint=False):x,z=a*1.25*np.sin(h),z0+a*np.cos(h);r=bt.ray_cast(Vector((x,s.menton+.05,z)),Vector((0,-1,0)));R_.append([x,min(r[0][1] if r[0] is not None else c.cuello-.05,c.cuello+.04)+.020+.006*(a==a0+paso*(j+.5)),z])
            R_=np.array(R_)
            for _ in range(3):R_[:,1]=np.maximum(R_[:,1],.5*R_[:,1]+.25*(np.roll(R_[:,1],1)+np.roll(R_[:,1],-1)))
            L.append(list(R_))
        g=anillos(L);v=g[0];n=np.cross(v[72]-v[0],v[1]-v[0]);o=s.pieza('collar%d'%j,g if n[1]>0 else gira(g),m,s.c.pesa,300);bordea(o,(np.sin(np.arctan2(verts(o)[:,0],verts(o)[:,2]-z0)*36)>.3)*1.);modif(o,'SOLIDIFY',thickness=.010,offset=-1);aplica(o)
def cuello_alto(s,mat,forro,or_,alto=.27,ab=.85):
    y0=s.c.cuello-.045;z0=s.c.J('neck01')[2]-.02;L=[[np.array([(.13+.12*t)*np.sin(x),y0+alto*t*(.72+.28*abs(np.sin(x))),z0+(.12+.10*t)*np.cos(x)]) for x in np.linspace(ab,2*pi-ab,46)] for t in np.linspace(0,1,9)]
    g=anillos(L,False);v=g[0];n=np.cross(v[46]-v[0],v[1]-v[0])@(v[0]-[0,y0,z0]);g=g if n>0 else gira(g);W=s.rig('Torso_Main');s.pieza('cuello',g,mat,W,200);s.pieza('forro',gira((g[0]-(g[0]-[0,0,z0])*[1,0,1]*.035,g[1],g[2])),forro,W,200);s.pieza('cuello_o',tubo(L[-1],.007,6),or_,W,130)
def jopesh(s,q,mat,puno):
    p,d,f,l=s.eje(q);t=np.linspace(0,1,24);y=.10+.80*t;x=np.where(t<.35,0,.17*np.sin((t-.35)/.65*pi*.80)**1.1);s.pieza('jopesh'+q,tubo([p+d*b-f*a for a,b in zip(x,y)],np.interp(t,[0,.3,.42,.85,1],[.024,.026,.046,.044,.006]),8,plano=.16,arr=l),mat,s.el(q),260);s.pieza('mango'+q,tubo([p-d*.14,p-d*.12,p+d*.09,p+d*.11],[.026,.017,.017,.030],8,arr=f),puno,s.el(q),70)
def lanza(s,mat,met,L0=-.95,L1=1.0,hoja=.40,an=.06,r=.018):
    s.asta('R',mat,L0,L1,r);s.loft('R',[(L1-.05,.026,.026),(L1+.03,.028,.028),(L1+.06,.018,.016),(L1+.06+hoja*.3,an,.013),(L1+.06+hoja*.75,an*.6,.011),(L1+.06+hoja,.001,.001)],met,170)
def tridente(s,mat,met):
    s.asta('R',mat,-.95,.95,.018);p,d,f,l=s.eje('R');G=[tubo([p+d*.9,p+d*1.05,p+d*1.42],[.024,.018,.002],7,arr=l)]
    for k in(1,-1):G.append(tubo([p+d*.98,p+d*1.0+f*k*.07,p+d*1.08+f*k*.13,p+d*1.36+f*k*.14],[.018,.018,.017,.002],7,arr=l));G.append(tubo([p+d*1.27+f*k*.14,p+d*1.20+f*k*.18],[.012,.001],5,arr=l))
    G+=[tubo([p+d*1.30,p+d*1.23+f*k*.045],[.012,.001],5,arr=l) for k in(1,-1)];s.pieza('tridente',une(*G),met,s.el('R'),380);s.loft('R',[(.86,.030,.030),(.94,.030,.030)],met,40)
def baculo(s,mat,met,color,L0=-.95,L1=.86,garras=5):
    s.asta('R',mat,L0,L1,.017);p,d,f,l=s.eje('R');c=p+d*(L1+.02);s.pieza('garra',une(*[tubo([c-d*.05+n*.012,c+d*.03+n*.075,c+d*.13+n*.080,c+d*.23+n*.02],[.013,.014,.011,.002],6,arr=d) for a in np.linspace(0,2*pi,garras,endpoint=False) for n in[np.cos(a)*f+np.sin(a)*l]]),met,s.el('R'),300);s.cristal([(c+d*.01,d,.19,.036)],'Elbow_Joint_R',color,.7);s.loft('R',[(L1-.12,.026,.026),(L1-.02,.030,.030)],met,50)
def picos(s,mat,lados='LR',k=1.2,n=3,L=.20):
    for q in lados:
        sg=1 if q=='L' else -1;a,b=s.c.brazo[q][:2];ax=(b-a)/np.linalg.norm(b-a);up=np.array([sg*.45,.88,0.]);R=(s.RB[q]+.03)*k;s.pieza('pico'+q,une(*[tubo([a+ax*(-.03+.055*j)+up*R*.85,a+ax*(-.03+.055*j)+up*(R+L*.5)+[sg*.01,0,0],a+ax*(-.03+.055*j)+up*(R+L-.03*j)+[-sg*.02,0,0]],[.024,.016,.001],7,arr=(0,0,1)) for j in range(n)]),mat,s.rig('Arm_Or_Foreleg_'+q),44*n)
def garras_pie(s,mat):
    for q in'LR':
        f=lambda b:(s.h.H[s.h.b(b+'.'+q)],s.h.T[s.h.b(b+'.'+q)]);s.pieza('garrapie'+q,une(*[tubo([b-(b-a)*.3+[0,.008,0],b+(b-a)*.6+[0,.006,0],b+(b-a)*1.6-[0,.012,0]],[.013,.011,.001],6) for a,b in[f('toe%d-%d'%(i,2 if i==1 else 3)) for i in range(1,6)]]),mat,s.rig('Knee_Hock_'+q),110)
def pata_ave(s,mat,garra):
    for q,k in(('L',1),('R',-1)):
        a=s.c.pierna[q][2];hu='Knee_Hock_'+q;G=[tubo([s.c.pierna[q][1]+[0,.02,0],s.c.pierna[q][1]*.45+a*.55,a+[0,.05,0],a+[0,-.02,.01]],[.062,.050,.038,.044],10,arr=(0,0,1))];H_=[]
        for an,L in((-.45,.22),(0,.26),(.45,.22),(pi,.13)):
            d=np.array([np.sin(an),0,np.cos(an)]);b=np.array([a[0],.0,a[2]]);P=[a+[0,-.03,.0],b+d*L*.35+[0,.058,0],b+d*L*.65+[0,.036,0],b+d*L+[0,.026,0]];G.append(tubo(P,[.034,.030,.024,.020],8));H_.append(tubo([P[-1]-d*.01,P[-1]+d*.04+[0,.012,0],P[-1]+d*.085-[0,.022,0]],[.016,.012,.001],6))
        s.pieza('pata'+q,une(*G),mat,s.rig(hu),420);s.pieza('garrap'+q,une(*H_),garra,s.rig(hu),110)
def alas_pluma(s,mats,esc=1.,hueso=None):
    rg=s.rg
    for q,k in(('L',1),('R',-1)):
        W0=s.B['Wing_'+q][:3,3];w=np.zeros(getattr(s,'M',15));w[s.N.index('Wing_'+q) if hasattr(s,'M') else 13+(q=='R')]=1;W=lambda V,w=w:np.tile(w,(len(V),1));E_=lambda x,y,z:W0+np.array([x*k,y,z])*esc;A_=np.array([E_(0,0,0),E_(.22,.30,-.10),E_(.45,.50,-.16),E_(.75,.58,-.20),E_(1.02,.55,-.24)]);T_=np.linspace(0,1,40);Q=np.stack([np.interp(T_,np.linspace(0,1,5),A_[:,i]) for i in range(3)],1)
        s.pieza('ala'+q,tubo(Q,np.interp(T_,[0,.5,1],[.055,.042,.016])*esc,8,arr=(0,0,1)),mats[0],W,160);G={0:[],1:[],2:[]}
        for capa,(n,L0,L1,an) in enumerate(((17,.42,.80,.062),(15,.28,.42,.055),(13,.15,.20,.045))):
            for i,t in enumerate(np.linspace(.03,1,n)):
                p=Q[int(t*39)]+np.array([0,0,.012*(capa+1)-.004*(i%2)]);a=np.interp(t,[0,.5,1],[-1.62,-1.15,.12]);d=np.array([k*np.cos(a),np.sin(a),-.10]);G[capa].append(hoja_(p-d*.02,d,(L0+(L1-L0)*t**1.3)*esc*rg.uniform(.95,1.05),an*esc,[0,0,1],.10))
        for c_ in G:s.pieza('pl%s%d'%(q,c_),une(*G[c_]),mats[c_%len(mats)],W,26*len(G[c_]))
def huesos(s,mat):
    """Brazos y manos de esqueleto."""
    h=s.h;J=lambda b:h.H[h.b(b)];Z=lambda b:h.T[h.b(b)]
    def hu(a,b,r,ca=1.7,cb=1.5,n=9):t=np.array([0,.05,.14,.3,.5,.7,.86,.95,1]);return tubo([a+(b-a)*x for x in t],r*np.array([ca*.55,ca,ca*.72,.9,.8,.88,cb*.72,cb,cb*.5]),n,arr=(0,0,1))
    for q in'LR':
        a,b,c=s.c.brazo[q];s.pieza('humero'+q,hu(a,b,.024,1.9,1.7),mat,s.rig('Arm_Or_Foreleg_'+q),150);_,e1,e2=s._marco(b,c);G=[hu(b+e1*.014,c+e1*.016,.0165),hu(b-e1*.016,c-e1*.014,.0145)]
        for d in range(1,6):
            f=lambda j:(J('finger%d-%d.%s'%(d,j,q)),Z('finger%d-%d.%s'%(d,j,q)))
            if d>1:G.append(hu(c+(f(1)[0]-c)*.15,f(1)[0],.0085,1.3,1.5,7))
            for j in(1,2,3):G.append(hu(*f(j),[.0098,.0085,.0072][j-1],1.35,1.3 if j<3 else .5,7))
        s.pieza('mano'+q,une(*G,*[bola(c+(s.puno[q]-c)*.12+e1*x,[.016]*3,7,5) for x in(-.018,0,.018)]),mat,s.el(q),1300)
def manga_ancha(s,mat,t0=.0,R1=.17,rasga=0.):
    for q in'LR':
        a,b,c=s.c.brazo[q]
        for nom,(p,r),R,hu in(('mangaA'+q,(a,b),(s.RB[q]+.035,s.RB[q]+.045),'Arm_Or_Foreleg_'+q),('mangaB'+q,(b-(c-b)*.15,b+(c-b)*.88),(s.RB[q]+.04,R1),'Elbow_Joint_'+q)):
            ax,e1,e2=s._marco(p,r);L=[]
            for t in np.linspace(0,1,12):L.append([p+(r-p)*t+(ax*rasga*(t**6)*np.sin(x*7+3*np.sin(x*3)))+(R[0]+(R[1]-R[0])*t**1.4)*(1+.05*np.sin(x*8)*t)*(np.cos(x)*e1+np.sin(x)*e2)+(np.array([0,-.05*t*t,0]) if 'B' in nom else 0) for x in np.linspace(0,2*pi,40,endpoint=False)])
            g=anillos(L);v=g[0];n=np.cross(v[40]-v[0],v[1]-v[0])@(v[0]-np.mean(L[0],0));o=s.pieza(nom,g if n>0 else gira(g),mat,s.rig(hu),190);modif(o,'SOLIDIFY',thickness=.008,offset=-1);aplica(o)
def mechones(s,sel,mat_tono,n,L,pre,an=.05,off=.02,baja=.8):s.pelambre(sel,n,L,mat_tono,off,baja,pre,an)
ESC=lambda f=95,k=.45:(lambda Q:np.clip(np.abs(np.sin(Q[:,1]*f+np.pi*.5*np.sign(np.sin(Q[:,0]*f))))*-1+.55,0,1)*k)
EG=lambda s:(s.T('hierro','#c89a3c','#80601f'),s.T('laca','#1c4f9c','#102f60'),s.T('laca','#a82a1c','#6a160e'),s.T('laca','#1c8a7c','#0f5850'),s.T('lino','#d8ceb4','#9c927a','#b08a3c'))
def egipcio(s,panel):
    or_,az,ro,tur,li=EG(s);s.pantalon(li,hasta=s.c.cadera-.14,tris=150);s.faldon(li,s.rod+.08,.10,22,.010,.028,sobre=(s.pan,),tris=620,angs=(.25,2*pi-.25),n=110);o=s.faldon(panel,s.rod-.06,.07,1,.004,.046,angs=(-.27,.27),tris=170,n=40);v=verts(o);bordea(o,(((v[:,1])*11)%1<.5)*1.);s.cinto(or_,None,.085,.044)
# ------------------------------------------------------------------ chacal
def f_anhur():
    ficha('anhur',ATLETA,MACHO,2.18,'middleage_caucasian_male','brown',{**TORSO},marca=.7,emp={'L':ESCUDO,'R':[-.12,.35,.93]},luzpiel=0.13)
    s=Sastre('anhur');or_,az,ro,tur,li=EG(s);T=s.T;egipcio(s,T('lana','#1c4f9c','#102f60','#c89a3c'));bt=tronco(s)
    cabeza(s,'anhur',T('cuero','#2a2730','#121116',esc=.16,rel=.35,rug=.5,desgaste=.03),1.28,ojo='#ffb830');dientes(s,[(.17,-.36,1.45,1.5),(.20,-.36,1.2),(.23,-.36,.95),(.10,-.36,1.62,.7)],T('hueso','#d8cca8'),.16,.05,s.rig(MAND))
    s.pieza('kohl',une(*[tubo([s.P(k*x,y,z) for x,y,z in((.40,.10,.76),(.56,.07,.62),(.70,.0,.40),(.74,-.18,.30))],np.array([.018,.026,.022,.004])*s.U,6) for k in(1,-1)]),or_,s.rig(s.H),90)
    nemes(s,T('lana','#1c3f80','#102448','#c89a3c'),or_,.80);collar(s,(tur,or_,az,or_,ro),bt);s.brazales(or_,az,1.4,1.9,.016);s.grebas(or_,az,.022);s.botas(T('cuero','#6a4424'),None,.0,.0)
    for q in'LR':s.aro(*s.c.brazo[q][:2],.62,'Arm_Or_Foreleg_'+q,'ar'+q,or_,.014,.013,160)
    lanza(s,T('madera','#2c1e16'),or_,-.9,1.0,.42,.055);s.redondo(T('hierro','#c08a2c','#7c5618','#15458c'),az,.38,lambda x,y:((np.abs(np.hypot(x,y)-.70)<.07)|((np.hypot(x,y)<.55)&(np.abs(np.sin(6*np.arctan2(y,x)))<.25)))*1.);s.umbo(or_,.09)
    s.rostro(None,pest=False,dientes=False);s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.c.cadera));s.fin(srgb('#17161c'),.90,1.2,tris=4200,brillo=.5,tapado=True)
# ------------------------------------------------------------------ halcón
def f_horakh():
    ficha('horakh',ATLETA,MACHO,2.18,'middleage_caucasian_male','brown',{**TORSO},marca=.7,emp={'L':ESCUDO,'R':[-.12,.35,.93]})
    s=Sastre('horakh');or_,az,ro,tur,li=EG(s);T=s.T;egipcio(s,T('lana','#8a1c14','#5a100c','#c89a3c'));bt=tronco(s);pl=T('pelaje','#a07a4c','#6c4c2a','#e0d2b0',esc=.10,rel=.6)
    cabeza(s,'horakh',pl,1.30,lambda V:((V[:,1]<-.02)&(V[:,2]>.05))*1.,'#ffb020');A_,B_=cz.pico_halcon();pc=T('laca','#c8922c','#3c2a14',rug=.3);s.sdf('pico',A_,pc,s.rig(s.H),420);s.sdf('pico_b',B_,pc,s.rig(MAND),160)
    s.pieza('marca',une(*[tubo([s.P(k*x,y,z) for x,y,z in((.62,.0,.60),(.62,-.25,.62),(.56,-.52,.58))],np.array([.09,.08,.01])*s.U,6,plano=.5,arr=(k,0,.6)) for k in(1,-1)]),T('laca','#2a1c14',rug=.7),s.rig(s.H),70)
    nemes(s,T('lana','#c0b490','#8c805c','#1c4f9c'),or_,.95);collar(s,(az,or_,ro,or_,tur),bt)
    c=s.P(0,1.95,-.05);R=.62*s.U;s.pieza('sol',bola(c,[R,R,R*.28],28,14),T('hierro','#d8741c','#9c3c10',metal=.6),s.rig(s.H),200);s.pieza('aro_sol',tubo([c+R*1.06*np.array([np.sin(a),np.cos(a),0]) for a in np.linspace(0,2*pi,36,endpoint=False)],.012,7,True,arr=(0,0,1)),or_,s.rig(s.H),260);s.pieza('ureo',tubo([s.P(0,.45,.98),s.P(0,.80,1.10),s.P(0,1.05,1.0),s.P(0,1.22,1.16)],np.array([.06,.15,.09,.03])*s.U,8,arr=(0,0,1)),or_,s.rig(s.H),80)
    s.brazales(or_,ro,1.4,1.9,.016);s.grebas(or_,ro,.022);s.botas(T('cuero','#6a4424'),None,.0,.0)
    # alas ceñidas a los brazos
    pm=[T('lana','#2a78a8','#184a6c'),T('lana','#c0a468','#8a7040'),T('lana','#1c4f9c','#102f60')]
    for q,k in(('L',1),('R',-1)):
        a,b=s.c.brazo[q][:2];ax=(b-a)/np.linalg.norm(b-a)
        for j in range(3):s.pieza('plb%s%d'%(q,j),une(*[hoja_(a+ax*(.02+.09*j)+(s.RB[q]+.016)*n_v,ax+n_v*.12,.24,.042,n_v,.10) for h in np.linspace(-1.5,1.5,8) for n_v in[np.cos(h)*np.array([k*.80,.60,0])+np.sin(h)*np.array([0,0,1.])]]),pm[j],s.rig('Arm_Or_Foreleg_'+q),170)
    jopesh(s,'R',or_,T('cuero','#3c1c14'));s.redondo(T('laca','#1c4f9c','#102f60','#c89a3c'),or_,.38,lambda x,y:((np.abs(np.hypot(x,y)-.62)<.05)|((np.hypot(x,y)<.55)&(np.abs(np.sin(4*np.arctan2(y,x)))<.18)))*1.);s.umbo(or_,.10)
    s.rostro(None,pest=False,dientes=False);s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.c.cadera));s.fin((.72,.52,.38,1),arr=.9,tris=4200,tapado=True)
# ------------------------------------------------------------------ tengu
def f_karasu():
    ficha('karasu',{**FUERTE,'upperleg':(.95,1.2)},HOMBRE,2.02,'middleage_caucasian_male','brown',{**TORSO},marca=.4,luzpiel=0.16)
    s=Sastre('karasu');T=s.T;pl=T('pelaje','#26222e','#100e16',esc=.10,rel=.7);ro=T('lana','#8a1a16','#54100c','#c09440');ne=T('lana','#1e1a22','#0f0d12','#c09440');pj=T('burda','#b89a58','#84683a');or_=T('hierro','#b48c3a','#74561e');am=T('escamas','#c89030','#8a5c1c',esc=.07);na=T('lana','#c85a1c','#8a3810')
    s.bombacho(ne,s.rod-.14,.075,600);pata_ave(s,am,T('hueso','#241c18'));s.tunica(ro,1.15,.020,tris=760,arruga=-.12,escote=.12);s.faldon(ro,s.rod+.12,.12,7,.016,.03,rasga=.16,tris=460);s.cinto(ne,None,.10,.040)
    cabeza(s,'karasu',pl,1.25,ojo='#ffb020');A_,B_=cz.pico_cuervo();pc=T('laca','#2c2822','#14110e',rug=.35);s.sdf('pico',A_,pc,s.rig(s.H),360);s.sdf('pico_b',B_,pc,s.rig(MAND),160)
    q=s.hombros(.14)|(np.isin(s.c.dom,[1,2])&(s.y>s.c.cuello-.10)&(s.y<s.c.cuello+.06));pelliza(s,pl,q=q,sep=.030);s.pelambre(q,480,(.10,.18),('#0c0a12','#4a4460'),.036,.7)
    # sombrero de paja
    c=s.P(0,.62,-.05);n=48;L=[[c+np.array([r*np.sin(a),y,r*np.cos(a)]) for a in np.linspace(0,2*pi,n,endpoint=False)] for r,y in((.004,.150),(.10,.115),(.20,.065),(.30,.010),(.335,-.018),(.325,-.024),(.20,.040),(.10,.085))];g=anillos(L);s.pieza('kasa',gira(g) if np.cross(g[0][n]-g[0][0],g[0][1]-g[0][0])[1]<0 else g,pj,s.rig(s.H),520);s.pieza('kasa_o',une(*[tubo([c+np.array([r*np.sin(a),y+.004,r*np.cos(a)]) for a in np.linspace(0,2*pi,40,endpoint=False)],.0055,5,True) for r,y in((.10,.115),(.20,.065),(.335,-.016))]),T('burda','#7c5c2c'),s.rig(s.H),420)
    bt=s.sup();[s.tahali(ne,k,.018,bt) for k in(1,-1)]
    for i,(x,y) in enumerate(((.10,.13),(-.10,.13),(.07,.27),(-.07,.27))):
        r=bt.ray_cast(Vector((x*1.3,s.c.cuello-y,3)),Vector((0,0,-1)))
        if r[0] is not None:s.pieza('borla%d'%i,bola(np.array(r[0])+[0,0,.022],[.034]*3,12,8),na,s.rig('Torso_Main'),70)
    alas_pluma(s,[T('lana',a,b,desgaste=.0,mugre=0,rel=.3) for a,b in(('#1c1826','#0e0c14'),('#2c2440','#181226'),('#3c3058','#201a32'))],1.05)
    s.brazales(ne,or_,1.25,1.88,.014);dedos_garra(s,T('hueso','#1c1614'),.8);s.asta('R',T('madera','#3c2418'),-.95,.92,.016);p,d,f,l=s.eje('R');an=lambda c_,r,a_,b_:tubo([c_+r*(np.cos(x)*a_+np.sin(x)*b_) for x in np.linspace(0,2*pi,24,endpoint=False)],.008,6,True,arr=np.cross(a_,b_));s.pieza('shakujo',une(an(p+d*1.04,.095,d,f),*[an(p+d*(1.0+.05*j)+f*k*.115,.032,d,l) for k in(1,-1) for j in(0,1)],tubo([p+d*.90,p+d*1.24],[.016,.002],7,arr=l)),or_,s.el('R'),620);s.cristal([(p+d*.97,d,.13,.026)],'Elbow_Joint_R','#ff4a30',.6)
    s.rostro(None,pest=False,dientes=False);s.ve(False,True,(0,2.4));s.fin(srgb('#1c1a22'),.90,1.2,tris=2400,brillo=.4,tapado=True)
# ------------------------------------------------------------------ momia
def f_nekhemet():
    ficha('nekhemet',{**FUERTE,'head':(1.08,1.08)},SECO,2.16,'old_caucasian_male','ice',{**VIEJO,**ENJUTO,'cheek/*-cheek-inner-decr':1.,'cheek/*-cheek-volume-decr':1.,'mouth/mouth-lowerlip-volume-decr':1.,'mouth/mouth-upperlip-volume-decr':1.,'x:mouth-open':.45,'nose/nose-scale-horiz-decr':.8,'eyes/*-eye-bag-incr':1.},marca=.5,esculpe=lambda b:b.mueve((1.,.1,.3),(.8,.6,.8),(0,0,-.28)).mueve((1.35,-1.6,.2),(.7,.9,1.),(-.30,0,-.15)).mueve((0,-1.3,1.),(.6,.6,.7),(0,.1,-.28)),luzpiel=0.5)
    s=Sastre('nekhemet');or_,az,ro,tur,li=EG(s);T=s.T;ve=T('burda','#b8a884','#94845e',esc=.12,hueco=.15);ve2=T('burda','#a08e68','#7c6c4a',esc=.10,hueco=.15);s.U=s.hh*.5;s.O=np.array([0,s.oj[1],s.cc[2]]);s.P=lambda x,y,z:s.O+np.array([x,y,z],float)*s.U
    s.pantalon(ve,None,.014,560);s.botas(ve,ve2,.10,.0);s.tunica(ve,1.85,.014,tris=900,arruga=-.05)
    for hu,n in(('Knee_Hock_',8),('Leg_',6),('Arm_Or_Foreleg_',6),('Elbow_Joint_',7)):s.vendas(ve2,hu,.06,.96,n,230)
    # vendas cruzadas en el torso
    bt=tronco(s);G_=[];rg=s.rg
    for i in range(11):
        y=s.cin+.02+(s.c.cuello-.14-s.cin)*i/10;m=(-1)**i*rg.uniform(.06,.16);L=[];N=[]
        for h in np.linspace(0,2*pi,56,endpoint=False):
            d=Vector((np.sin(h),0,np.cos(h)));yy=y+m*np.sin(h);r=bt.ray_cast(Vector((0,yy,0))+d*2,-d);rr=min(2-(r[3] or 1.8),.36);L.append([d.x*(rr+.030),yy,d.z*(rr+.030)]);N.append(list(d))
        L=np.array(L)
        for _ in range(3):L[:,[0,2]]=np.maximum(np.abs(L[:,[0,2]]),np.abs((np.roll(L,1,0)+np.roll(L,-1,0))[:,[0,2]]/2))*np.sign(L[:,[0,2]])
        G_.append(correa(L,N,.021,.006))
    s.pieza('vendas_t',une(*G_),ve2,s.c.pesa,2100);H_=[]
    for y,m,an in((.62,.05,.16),(.42,-.10,.13),(-.62,.10,.10),(-.86,-.06,.13),(-.10,.62,.10)):  # la cabeza, a medio desvendar
        L=[];N=[]
        for h in np.linspace(0,2*pi,56,endpoint=False):
            d=Vector((np.sin(h),0,np.cos(h)));o=s.P(0,y+m*np.sin(h+.4),-.05);q=s.c.b.ray_cast(Vector(o)+d*.6,-d);rr=min(.6-(q[3] or .5),.16);L.append(o+np.array(d)*(rr+.006));N.append(list(d))
        L=np.array(L)
        for _ in range(3):L=.5*L+.25*(np.roll(L,1,0)+np.roll(L,-1,0))
        H_.append(correa(L+np.array(N)*.004,N,an*s.U,.004))
    s.pieza('vendas_c',une(*H_),ve2,s.rig(s.H),800)
    # cabos sueltos
    G_=[]
    for q in'LR':
        c=s.c.brazo[q][2]+(s.c.brazo[q][1]-s.c.brazo[q][2])*.25
        for j in(0,1):P_=[c+np.array([.02*j,-.03-.09*i,.05*np.sin(i*1.3+j)-.04*j]) for i in range(5)];s.pieza('cabo%s%d'%(q,j),correa(P_,[[1 if q=='L' else -1,0,.4]]*5,.018,.003,False),ve2,s.el(q),44)
    s.faldon(li,s.rod+.10,.10,9,.014,.036,rasga=.14,sobre=(s.pan,),tris=480);o=s.faldon(T('lana','#1c6a7c','#0f3f4a','#c89a3c'),s.rod-.08,.08,2,.006,.052,angs=(-.30,.30),rasga=.08,tris=170,n=40);bordea(o,((verts(o)[:,1]*11)%1<.4)*1.);s.cinto(or_,None,.085,.048);s.luz(bola(s.cuelga(0,.015,.10),[.036,.036,.014],12,7),'Pelvis_Chassis','#50e0d0',.5)
    collar(s,(or_,tur,or_,az),s.sup(),.100,.027);nemes(s,T('lana','#b48c3a','#7c5c20','#1c3f80'),or_,.80,.93,-1.7);s.pieza('ureo',tubo([s.P(0,.32,.90),s.P(0,.62,1.02),s.P(0,.88,.94),s.P(0,1.02,1.06)],np.array([.06,.15,.09,.03])*s.U,8,arr=(0,0,1)),or_,s.rig(s.H),80)
    s.pieza('barba',tubo([s.P(0,-1.02,.72),s.P(0,-1.35,.80),s.P(0,-1.75,.92),s.P(0,-1.95,1.06)],np.array([.13,.12,.10,.05])*s.U,9,arr=(0,0,1)),or_,s.rig(MAND),90)
    s.brazales(or_,az,1.45,1.9,.026);baculo(s,or_,or_,'#60e8e0')
    s.rostro(None,ojos='#a0fff0',pest=False);u=ec(s)
    for k in(1,-1):p=cf(s,k*1.0,0.,.02);s.luz(bola(p-[0,0,.35*u],[.36*u]*3,10,7),s.H,'#70f0e0',.8)
    s.pinturas=[(manchas(41,37,.5,.6),'#1c120a')];s.ve(True,False,(1.9,2.4));s.fin(srgb('#5c4630'),.75,1.6,tris=3000)
# ------------------------------------------------------------------ azotamentes
def f_xul_thaar():
    ficha('xul_thaar',{**FLACO,'spine02':(1.22,1.05,1.12),'spine01':(1.28,1.04,1.15),'clavicle':(1.3,1.1),'upperarm':(1.2,1.1),'lowerarm':(1.3,1.05),'wrist':(1.6,1.5)},HOMBRE,2.02,'middleage_caucasian_male','ice',{},abierta='L',luzpiel=0.85)
    s=Sastre('xul_thaar');T=s.T;mo=T('lana','#3a1c5c','#200e36','#b48c3a');ne=T('lana','#1a1424','#0d0a12','#b48c3a');or_=T('hierro','#b48c3a','#74561e');pi_=T('cuero','#7c4c94','#4a2a64',esc=.22,rel=.25,rug=.32,desgaste=.03);cl=T('cuero','#b484c0','#80548c',esc=.22,rel=.25,rug=.32)
    s.pantalon(ne,None,.012,300);s.botas(ne,None,.10);o=s.tunica(ne,1.7,.018,tris=560);s.coraza(mo,.030,ancho=.9,tris=520,escote=.10,y0=s.cin-.05);fv=s.faldon(mo,s.pie+.03,.17,13,.024,.024,rod=.6,angs=(.30,2*pi-.30),rasga=.05,tris=820,n=120);s.faldon(ne,s.pie+.08,.12,4,.010,.016,rod=.6,angs=(-.38,.38),tris=220,n=40);s.cinto(or_,or_,.075,.042)
    cabeza(s,'xul_thaar',pi_,1.18,lambda V:manchas(5,5,.55,.0)(V)*0+np.clip(np.sin(V[:,0]*7+V[:,2]*4)*np.sin(V[:,1]*6)*2-1.1,0,1)*.0,'#f0d8ff',False,2400,fuerza=.9);cuello_alto(s,mo,ne,or_,.30,.95)
    # tentáculos
    rg=s.rg;G1=[];G2=[];V_=[]
    for i,(x,z,L,r) in enumerate(((.0,.88,2.5,.17),(.20,.86,2.9,.16),(-.20,.86,2.8,.16),(.38,.70,2.5,.15),(-.38,.70,2.6,.15),(.50,.45,2.0,.13),(-.50,.45,2.0,.13),(.10,.72,2.1,.14),(-.10,.72,2.0,.14))):
        t=np.linspace(0,1,22);f=rg.uniform(0,6);P_=np.array([s.P(x*(1+.9*a)+.16*np.sin(a*6+f)*a,-.35-L*a+(.28*max(0,a-.75)*4),z+.28*np.sin(a*pi*.8)+.75*max(0,a-.45)**1.0+.12*np.cos(a*5+f)*a) for a in t]);R=np.interp(t,[0,.2,.7,1],[r*1.05,r,r*.55,.02])*s.U;V_.append((P_,R));G1.append(tubo(P_,R,9,arr=(1,0,0)))
        for j in range(3,20,2):
            tg=P_[j+1]-P_[j-1];n=np.cross(tg,[1,0,0]);n/=np.linalg.norm(n);n=n if n[2]<0 else -n;lat=np.array([1. if j%4==1 else -1.,0,0]);q=n*.55+lat*.85;q/=np.linalg.norm(q);G2.append(bola(P_[j]+q*R[j]*.92,R[j]*.42,7,5))
    def wt(V):
        t=np.clip((s.P(0,-.4,0)[1]-V[:,1])/(1.4*s.U),0,1);o=np.zeros((len(V),13));o[:,n_(MAND)]=.55*(1-t)+.35*t;o[:,n_(s.H)]=.45*(1-t)+.25*t;o[:,n_('Torso_Main')]=.40*t;return o
    s.pieza('tentaculos',une(*G1),pi_,wt,2300);s.pieza('ventosas',une(*G2),cl,wt,1000)
    s.hombreras(or_,mo,3,k=1.25,tris=460);picos(s,T('hueso','#c8b88c','#6c5a3c'),k=1.3);s.capa(ne,s.pie+.03,s.hx*3.0,.12,off=.05,sobre=(fv,),tris=620);s.brazales(ne,or_,1.5,1.9,.022)
    dedos_garra(s,T('hueso','#2a1c30'),.9);baculo(s,T('madera','#241a28'),T('hierro','#3c3444'),'#e090ff');q=s.puno['L']+[.03,.02,.10];s.luz(bola(q,[.050]*3,12,8),'Elbow_Joint_L','#e8a0ff',.9);s.pieza('orbita',une(*[tubo([q+.085*(np.cos(a)*u+np.sin(a)*v) for a in np.linspace(0,2*pi,28,endpoint=False)],.004,5,True,arr=w) for u,v,w in((np.array([1.,0,0]),np.array([0,.5,.87]),(0,.87,-.5)),(np.array([0,1.,0]),np.array([.7,0,.7]),(.7,0,-.7)))]),or_,s.el('L'),420)
    s.rostro(None,pest=False,dientes=False);s.ve(False,True,(1.6,2.5));s.fin(srgb('#5c3470'),.85,1.1,tris=2600,brillo=.6,tapado=True)
# ------------------------------------------------------------------ elefante
def f_airavan():
    ficha('airavan',GORDO,PANZA,2.16,'old_caucasian_male','brown',{**TORSO},marca=.2,luzpiel=0.75)
    s=Sastre('airavan');T=s.T;or_=T('hierro','#c0943c','#7a5820');ro=T('lana','#94241a','#5c140e','#c89a3c');gr=T('cuero','#77706a','#4c4642',esc=.13,rel=.75,rug=.8,desgaste=.05);ma=T('hueso','#d8ccaa','#a08c60');cu=T('cuero','#4a2818');tur=T('laca','#1c7a8c','#0f4a56')
    s.pantalon(T('lino','#6a2018'),None,.018,360);bt=tronco(s);fa=s.faldon(ro,s.rod-.18,.13,15,.018,.03,sobre=(s.pan,),tris=760);o=s.faldon(T('lana','#c08a2c','#80581c','#94241a'),s.rod-.10,.10,2,.006,.05,angs=(-.36,.36),tris=190,n=40);bordea(o,((verts(o)[:,1]*10)%1<.35)*1.);s.cinto(or_,or_,.10,.056)
    cabeza(s,'airavan',gr,1.36,lambda V:0*V[:,0],'#d89848',.35,4200,dz=-.02);P=s.P
    s.pieza('colmillos',une(*[tubo([P(k*x,y,z) for x,y,z in((.42,-.62,.85),(.50,-1.0,1.35),(.62,-1.15,1.95),(.70,-.95,2.45))],np.array([.17,.155,.11,.02])*s.U,10,arr=(0,1,0)) for k in(1,-1)]),ma,s.rig(s.H),260);s.pieza('anillos_c',une(*[tubo([P(k*.51,-1.02,1.40),P(k*.54,-1.06,1.55)],.175*s.U,12,arr=(0,1,0)) for k in(1,-1)]),or_,s.rig(s.H),90)
    for k in(1,-1):
        L=[];vs=np.linspace(0,1,22)
        for u in np.linspace(0,1,12):L.append([P(k*(.80+u*(1.55+.35*np.sin(v*pi))*(np.sin(min(1,v*1.25+.18)*pi*.62)**.6 if v<.85 else .95-.9*(v-.85)/.15*.8)),1.05-2.35*v+.55*u*(1-v)-.30*u*v,-.10-.35*u+.16*np.sin(u*5+v*4)*u) for v in vs])
        g=anillos(L,False);v=g[0];n=np.cross(v[22+5]-v[5],v[6]-v[5]);o=s.pieza('oreja%d'%k,g if n[2]>0 else gira(g),gr,s.rig(s.H),420);modif(o,'SUBSURF',levels=1,render_levels=1);aplica(o);modif(o,'SOLIDIFY',thickness=.022,offset=-1);aplica(o);s.pieza('pend%d'%k,tubo([P(k*1.5,-1.18,-.22)+.035*np.array([np.cos(a)*.3,np.sin(a)-.8,np.cos(a)]) for a in np.linspace(0,2*pi,18,endpoint=False)],.007,6,True,arr=(1,0,0)),or_,s.rig(s.H),90)
    s.pieza('tiara',une(tubo([P(1.02*np.sin(h),.92+.12*np.cos(h),-.12+1.02*np.cos(h)*.95) for h in np.linspace(-1.5,1.5,30)],.018,8),bola(P(0,.82,.92),[.050,.060,.022],14,8),*[bola(P(k*.36,.86,.82),[.030,.034,.018],10,6) for k in(1,-1)]),or_,s.rig(s.H),330);s.luz(bola(P(0,.82,1.0),[.024,.030,.016],10,6),s.H,'#ff5030',.5)
    collar(s,(or_,tur,or_,ro,or_),bt,.150,.040);s.hombreras(or_,ro,4,k=1.16,tris=560);s.brazales(or_,ro,1.2,1.9,.016);s.grebas(or_,ro,.024);garras_pie(s,T('hueso','#8c8068'))
    p,d,f,l=s.eje('R');s.asta('R',cu,-.22,.72,.024);c=p+d*.84;s.pieza('maza',bola(c,[.115]*3,18,12),or_,s.el('R'),300);rs=np.array([[x,y,z] for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) if (x,y,z)!=(0,0,0) and abs(x)+abs(y)+abs(z)!=2],float);s.pieza('pinchos',une(*[tubo([c+n*.10,c+n*.215],[.030,.001],7,arr=np.cross(n,[.3,.5,.8])) for n in rs/np.linalg.norm(rs,axis=1)[:,None]]),or_,s.el('R'),200)
    s.rostro(None,pest=False,dientes=False);s.pinturas=[(manchas(31,37,.6,.45),'#2c2622')];s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.rod+.1));s.fin(srgb('#55504c'),.90,2.,tris=4200,tapado=True)
# ------------------------------------------------------------------ tiburón
def f_varn():
    ficha('varn',BESTIA,MACHO,2.10,'middleage_caucasian_male','brown',{**TORSO},marca=.4,luzpiel=0.8)
    s=Sastre('varn');T=s.T;pi_=T('cuero','#66808f','#445a6a','#c4c8c0',esc=.24,rel=.2,rug=.38,desgaste=.03);cu=T('cuero','#4a2c1a');or_=T('hierro','#b48c3a','#74561e');az=T('lana','#1c2c44','#0f1826','#8c7440');ro=T('lana','#8a1c18','#54100e');di=T('hueso','#e4dcc4','#b0a47c');enc=T('goma','#8c3c40','#5a2024')
    s.pantalon(T('burda','#54483a'),s.rod-.12,.020,460);bt=tronco(s);s.faldon(az,s.rod+.02,.12,8,.018,.03,rasga=.22,sobre=(s.pan,),tris=520);s.pieza('fajin',cinturon(s.c,s.cin+.02,.12,.040,.05),ro,s.rig('Pelvis_Chassis'),260);s.faldon(ro,s.rod+.05,.13,3,.014,.055,angs=(.75,1.35),rasga=.1,tris=130,n=30);s.cinto(cu,or_,.055,.060);s.tahali(cu,1,.036,bt)
    vi=lambda V:np.clip((-.13-V[:,1]+.10*V[:,2])*9,0,1)*np.clip((V[:,2]+.25)*5,0,1);cabeza(s,'varn',pi_,1.42,vi,'#201c20','r',2600,dz=-.02,fuerza=.05)
    arc=lambda a,b,c,n:[(np.interp(t,[0,.72,1],[a[0],b[0],c[0]]),np.interp(t,[0,.72,1],[a[1],b[1],c[1]]),np.interp(t,[0,.72,1],[a[2],b[2],c[2]])) for t in np.linspace(.12,1,n)]
    dientes(s,arc((.60,-.50,-.05),(.32,-.28,1.05),(.0,-.22,1.28),9),di,.26,.085,s.rig(s.H),-1,n=14);dientes(s,arc((.58,-.62,-.05),(.33,-.86,.76),(.0,-.86,1.0),8),di,.24,.08,s.rig(MAND),1,n=14)
    s.pieza('boca',bola(s.P(0,-.60,.25),np.array([.50,.24,.55])*s.U,14,9),enc,s.rig(s.H),120)
    # aleta dorsal y de los codos
    def aleta(b0,b1,pt,g,W,nom):
        L=[]
        for t in np.linspace(0,1,9):a=b0+(pt-b0)*t;b=b1+(pt-b1)*t+(b0-b1)*.12*np.sin(pi*t);ce=(a+b)/2;ej=(b-a)/2;n=np.cross(b1-b0,pt-b0);n/=np.linalg.norm(n);L.append([ce+ej*np.cos(x)+n*g*(1-t*.9)*np.sin(x) for x in np.linspace(0,2*pi,16,endpoint=False)])
        gg=anillos(L);v=gg[0];k=np.cross(v[16]-v[0],v[1]-v[0])@(v[0]-np.mean(L[0],0));s.pieza(nom,gg if k>0 else gira(gg),pi_,W,150)
    y=s.c.hombro-.02;zb=lambda y:-(2-(s.c.b.ray_cast(Vector((0,y,-2)),Vector((0,0,1)))[3] or 1.85));z0=zb(y-.10);aleta(np.array([0,y-.04,z0+.05]),np.array([0,y-.46,z0+.09]),np.array([0,y-.16,z0-.46]),.040,s.rig('Torso_Main'),'dorsal')
    for q,k in(('L',1),('R',-1)):
        a,b,c=s.c.brazo[q];ax=(c-b)/np.linalg.norm(c-b);e=np.array([k*.35,.1,-1.]);e-=ax*(e@ax);e/=np.linalg.norm(e);aleta(b+ax*.03+e*.035,b+ax*.16+e*.03,b-ax*.02+e*.21,.014,s.el(q),'codo'+q)
    L=cuentas(s,cu,15,.012,.36,1.5,.02,None,3,20);s.pieza('collar_d',une(*[tubo([p+[0,-.005,.008],p+[0,-.075-.02*(i%2),.016]],[.020,.001],6,arr=(0,0,1)) for i,p in enumerate(L)]),di,s.c.pesa,240)
    s.brazales(cu,or_,1.25,1.9,.014);dedos_garra(s,T('hueso','#20242a'),.8);garras_pie(s,T('hueso','#20242a'));tridente(s,T('madera','#2c3c4c'),or_)
    s.rostro(None,pest=False,dientes=False);N=s.c.N;s.pinturas=[(lambda Q:np.clip((Q[:,2]-.055)*14,0,1)*np.clip((s.hx*1.05-np.abs(Q[:,0]))*14,0,1)*np.clip((Q[:,1]-s.cin+.2)*9,0,1)*.80,'#c4c8c0')]
    s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.rod));s.fin(srgb('#3c5060'),.88,.9,tris=4600,brillo=.7,tapado=True)
# ------------------------------------------------------------------ tritón
def f_thalor():
    def esc(b):b.orejas(3.2,(.95,.40,-.35),1.4).mueve((.95,.85,.5),(.9,.45,.8),(0,-.10,.34)).mueve((0,-1.2,1.),(.6,.6,.7),(0,.1,-.10)).escala((0,-3.0,-.4),(2.6,1.3,2.2),(1.12,1.,1.))
    ficha('thalor',ATLETA,MACHO,2.20,'middleage_caucasian_male','ice',{**TORSO,**MED,**DURO,**ENJUTO,'ears/*-ear-shape-pointed':1.},marca=.8,esculpe=esc,luzpiel=0.7)
    s=Sastre('thalor');T=s.T;or_=T('hierro','#b8903c','#6c5a2c');al=T('lana','#1f6a50','#0f3a2c','#58a070');al2=T('lana','#2c7c6c','#164438');cu=T('cuero','#2c4a44','#162a28');al_=T('goma','#2a8c84','#124c4c');co=T('laca','#c8543c','#8a2c20');pe=T('laca','#d8d4c8','#a0a098',rug=.15);conc=T('hueso','#d0bc9c','#947c58')
    s.pantalon(T('escamas','#1f5a58','#103432',esc=.06),None,.014,520);bt=tronco(s);s.faldon(al,s.rod-.02,.13,9,.02,.03,rasga=.30,sobre=(s.pan,),tris=560);s.faldon(al2,s.rod+.18,.12,7,.02,.044,rasga=.30,tris=380);s.cinto(or_,None,.085,.046);p=s.cuelga(0,.02,.095);s.pieza('concha',une(*[tubo([p-[0,.035,0],p+np.array([np.sin(a)*.05,-.03+.075*np.cos(a),.012])],[.006,.012],6,arr=(0,0,1)) for a in np.linspace(-1.2,1.2,9)]),conc,s.rig('Pelvis_Chassis'),160)
    s.tahali(cu,1,.036,bt);v=verts(s.pr[-1][0]);ix=[i for i in s.rg.permutation(len(v)) if v[i,2]>.05][:14];s.pieza('percebes',une(*[tubo([v[i],v[i]+np.array(bt.find_nearest(Vector(v[i]))[1])*.030],[.020,.008],7) for i in ix]),conc,s.c.pesa,240)
    s.hombreras(or_,cu,4,k=1.16,tris=520);s.brazales(or_,None,1.3,1.9,.014);dedos_garra(s,T('hueso','#143434'),.7);garras_pie(s,T('hueso','#143434'));tridente(s,T('madera','#1f4a44'),or_)
    # aletas con radios: cresta, orejas y antebrazos
    def aleta(P_,Q_,W,nom,n=30,onda=.012):
        P_,Q_=np.array(P_,float),np.array(Q_,float);m=n*3;t=np.linspace(0,1,m);I=lambda X:np.stack([np.interp(t,np.linspace(0,1,len(X)),X[:,i]) for i in range(3)],1);a,b=I(P_),I(Q_);k=np.abs(np.sin(t*pi*len(Q_)*1.0));L=[a+(b-a)*(u*(1-.22*(1-k)*u))[:,None] if 0 else a+(b-a)*(u*(1-.22*(1-k)))[:,None] for u in np.linspace(0,1,7)];g=anillos([list(x) for x in L],False);o=s.pieza(nom,g,al_,W,240);modif(o,'SOLIDIFY',thickness=.007,offset=0);aplica(o)
        r=[tubo([a[int(i)],b[int(i)]],[.006,.002],5,arr=(.3,.2,.9)) for i in np.linspace(2,m-3,len(Q_)*2)];s.pieza(nom+'r',une(*r),co,W,40*len(r))
    U=s.U=s.hh*.5;O=np.array([0,s.oj[1],s.cc[2]]);P=lambda x,y,z:O+np.array([x,y,z])*U
    hs=np.linspace(.25,2.5,9);ce=np.array([0,s.cy,(s.zf+s.zb)/2]);d=[np.array([0,np.sin(x),np.cos(x)]) for x in hs];base=[ce+q*[0,s.coro-s.cy,(s.zf-s.zb)/2]*.98 for q in d];aleta(base,[p_+q*[0,1,1]*(.07+.15*np.sin((x-.25)/2.25*pi)**.7)+[0,.02,-.05] for p_,q,x in zip(base,d,hs)],s.rig(s.H),'cresta')
    for q,k in(('L',1),('R',-1)):
        a,b,c=s.c.brazo[q];ax=(c-b)/np.linalg.norm(c-b);e=np.array([k*.5,.1,-1.]);e-=ax*(e@ax);e/=np.linalg.norm(e);R=s.RB[q]*.75;aleta([b+ax*.02+e*R,b+ax*.10+e*R,b+ax*.20+e*R*.9],[b-ax*.08+e*(R+.10),b+ax*.04+e*(R+.16),b+ax*.14+e*(R+.12),b+ax*.22+e*(R+.05)],s.el(q),'antebrazo'+q)
    s.tonos('#0c3a34','#4cb89c',50,ralo=.2,onda=12);s.barba((.14,.26),150,.05,onda=.10);s.melena((.12,.22),110,.045,.86,.2,onda=.12,cae=.02)
    s.rostro('eyebrow012',('#0c3a34','#2c7c6c'),ojos='#d8fff0');s.pinturas=[(ESC(85,.55),'#0c2c2c'),(manchas(27,31,.6,.5),'#58b098')];s.ve(True,True,(0,2.4),(s.cin-.05,9),(-1,s.pie+.12));s.fin(srgb('#2c7470'),.85,1.1,tris=5400,brillo=.7)
# ------------------------------------------------------------------ jabalí
def f_hrogar():
    ficha('hrogar',GORDO,PANZA,2.10,'middleage_caucasian_male','brown',{**TORSO},marca=.4,luzpiel=0.55)
    s=Sastre('hrogar');T=s.T;pl=T('pelaje','#6c4a34','#432a1c','#a87c6c',esc=.09,rel=.6);cu=T('cuero','#46281a','#26140c');ro=T('lana','#7a2418','#48120c');hi=T('hierro','#8a8e96','#54575e');or_=T('hierro','#b08a3c','#6c5420');hu=T('hueso','#d8caa4','#8a744c');ma=T('madera','#4a2e1c')
    s.pantalon(cu,None,.018,460);s.botas(cu,None,.15,doblez=pl);bt=tronco(s);s.faldon(ro,s.rod+.04,.13,8,.018,.03,rasga=.20,sobre=(s.pan,),tris=520);s.tiras(cu,or_,14,.24);s.cinto(cu,or_,.11,.050);s.craneo(s.cuelga(0,.02,.10),.055,hu,s.rig('Pelvis_Chassis'),tris=200)
    mz=lambda V:((V[:,2]>1.55)&(V[:,1]>-.75)&(V[:,1]<.2))*1.;cabeza(s,'hrogar',pl,1.40,mz,'#ff9a30',tris=2900);P=s.P
    s.pieza('colmillos',une(*[tubo([P(k*x,y,z) for x,y,z in((.36,-.66,1.12),(.62,-.55,1.42),(.80,-.15,1.52),(.74,.22,1.40))],np.array([.13,.125,.085,.01])*s.U,9,arr=(0,0,1)) for k in(1,-1)],*[tubo([P(k*x,y,z) for x,y,z in((.34,-.50,1.42),(.50,-.62,1.60),(.60,-.42,1.70))],np.array([.09,.075,.01])*s.U,8,arr=(0,0,1)) for k in(1,-1)]),hu,s.rig(MAND),330);s.pieza('aro_n',tubo([P(.17*np.cos(a),-.55+.17*np.sin(a),1.93) for a in np.linspace(0,2*pi,18,endpoint=False)],.007,6,True,arr=(0,0,1)),or_,s.rig(s.H),90)
    q=s.hombros(.18);pelliza(s,pl,q=q);s.pelambre(q,480,(.10,.19),('#22130c','#8a5e3c'))
    # crin erizada sobre el lomo
    G_=[]
    for h in np.linspace(.35,2.6,58):
        for x in s.rg.uniform(-.24,.24,3):b=np.array([x*(1+.3*np.sin(h*9)),.25+.72*np.sin(h),-.05+.86*np.cos(h)]);n=np.array([x*1.5,np.sin(h),np.cos(h)-.55]);n/=np.linalg.norm(n);l=(.45+.35*np.sin(h))*s.rg.uniform(.75,1.15);G_.append(tubo([P(*b),P(*(b+n*l*.6+[0,.05,-.08])),P(*(b+n*l+[0,.02,-.30]))],np.array([.034,.022,.002])*s.U,4,arr=(1,0,0)))
    s.pieza('crin',une(*G_),T('pelo','#2a1810','#120a06'),s.rig(s.H),1500)
    s.hombreras(or_,cu,4,'L',1.14,tris=460);picos(s,hu,'L',1.25);s.tahali(cu,-1,.036,bt);s.brazales(cu,or_,1.2,1.9,.014)
    p,d,f,l=s.eje('R')
    m,h=hacha(p,d,f,1.10,.36);_,h2=hacha(p,d,-f,1.10,.30);s.pieza('mango',m,ma,s.el('R'),130);s.pieza('hoja',h,hi,s.el('R'),280,liso=False);s.pieza('hoja2',h2,hi,s.el('R'),240,liso=False);s.loft('R',[(1.0,.030,.030),(1.18,.034,.034),(1.20,.01,.01)],or_,50)
    s.rostro(None,pest=False,dientes=False);s.pinturas=[(manchas(37,31,.4,.5),'#2a160e'),(lambda Q:((np.abs(np.abs(Q[:,0])-.10)<.022)&(Q[:,2]>0)&(Q[:,1]>s.cin+.12)&(Q[:,1]<s.c.hombro-.12))*.75,'#a02414')];s.ve(False,True,(0,2.4),(s.cin-.05,9));s.fin(srgb('#48301f'),.88,1.3,tris=4200,brillo=.2,tapado=True)
# ------------------------------------------------------------------ espantapájaros
def f_harrow():
    ficha('harrow',{**FLACO,'upperarm':(1.2,1.),'lowerarm':(1.3,1.),'upperleg':(1.05,.95),'lowerleg':(1.05,.95),'wrist':(1.45,1.35),'spine01':(1.3,1.02,1.1),'clavicle':(1.3,1.)},HOMBRE,2.16,'old_caucasian_male','brown',{},luzpiel=0.7)
    s=Sastre('harrow');T=s.T;sa=T('burda','#a8885a','#7c6040',esc=.13,rel=.8,hueco=.12);ca=T('burda','#8a7448','#5a482a','#5c2c1c',esc=.10,hueco=.2);ch=T('lana','#6a2c1c','#3c160e','#a8885a');ne=T('fieltro','#3c2418','#20120c');cu=T('cuero','#3c2416');paja=('#6c4c1c','#e0b85c');so=T('burda','#7c5c34');pj=T('burda','#c09a4c','#8a6a2c');ma=T('madera','#4a3220');hi=T('hierro','#74706c','#3c2c22')
    s.pantalon(T('burda','#54442c','#3a2c1a',esc=.12,hueco=.2),None,.022,460);s.botas(cu,None,.12);s.tunica(ca,1.86,.022,tris=820,arruga=-.16);s.coraza(ch,.032,ancho=.92,tris=560,escote=.24,y0=s.cin-.10);s.faldon(ch,s.rod+.08,.12,6,.018,.03,rasga=.30,angs=(.42,2*pi-.42),tris=460,n=100);s.pieza('soga',cinturon(s.c,s.cin+.01,.045,.020,.045),so,s.rig('Pelvis_Chassis'),240)
    cabeza(s,'harrow',sa,1.22,lambda V:0*V[:,0],'#ffb030',False,2000,fuerza=.9);P=s.P
    G_=[tubo([P(x,-.42+.55*x*x+.03*np.sin(x*20),.98-.45*x*x) for x in np.linspace(-.52,.52,22)],.030*s.U,6)]+[tubo([P(x+.03,-.30+.55*x*x,1.0-.45*x*x),P(x-.03,-.56+.55*x*x,.97-.45*x*x)],.024*s.U,5,arr=(0,0,1)) for x in np.linspace(-.46,.46,9)]
    s.pieza('costura',une(*G_,*[tubo([P(.15+.05*j,.62+.12*j,.84-.10*j),P(.32+.05*j,.56+.12*j,.80-.10*j)],.022*s.U,5) for j in range(4)]),T('burda','#1c120c'),s.rig(s.H),560)
    s.pieza('lazo',une(*[tubo([P(.47*np.sin(a),-1.05-.05*j,-.11+.45*np.cos(a)) for a in np.linspace(0,2*pi,30,endpoint=False)],.012,6,True) for j in(0,1)]),so,s.rig(s.H),320)
    # sombrero
    c=P(0,.60,-.05);n=48;in_=lambda r,y,dx=0.,dz=0.,o=0.:[c+np.array([r*np.sin(a)+dx,y+o*np.sin(a*2+.6),r*np.cos(a)+dz]) for a in np.linspace(0,2*pi,n,endpoint=False)];R0=.94*s.U
    g=anillos([in_(.004,.52,.09,-.10),in_(.030,.44,.06,-.07),in_(.062,.30,.012,-.03),in_(.095,.16,0,-.01),in_(R0,.02),in_(R0*1.25,.0,o=.006),in_(R0*1.9,-.012,o=.016),in_(R0*2.35,-.02,o=.024),in_(R0*2.33,-.032,o=.024),in_(R0*1.2,-.014,o=.006),in_(R0*.96,-.01)]);s.pieza('sombrero',g if np.cross(g[0][n*5]-g[0][n*4],g[0][n*4+1]-g[0][n*4])[1]>0 else gira(g),ne,s.rig(s.H),680);s.pieza('cinta',anillos([in_(R0*.93,.062),in_(R0*.99,.060),in_(R0*1.04,.018),in_(R0*.98,.014)][::1]),ch,s.rig(s.H),160)
    # paja
    s.tonos(*paja,60,'j',ralo=.15,onda=6);V=s.V;c_=s.c;q=np.isin(c_.dom,[1,2])&(s.y>c_.cuello-.07)&(s.y<c_.cuello+.03);s.pelambre(q,170,(.12,.22),off=.05,baja=.55,pre='j',an=.035)
    for hu,a,b in(('Elbow_Joint_L',1.80,1.98),('Elbow_Joint_R',1.80,1.98)):s.pelambre(s.br&(c_.dom==n_(hu))&(s.tb>a)&(s.tb<b),60,(.10,.17),off=.026,baja=1.6,pre='j',an=.03)
    s.pelambre(c_.pi&(s.y<s.pie+.16)&(s.y>s.pie+.07),80,(.09,.15),off=.03,baja=-.8,pre='j',an=.03);s.pelambre((V[:,2]>.04)&s.tr&(np.abs(V[:,0])<.05)&(s.y<c_.cuello-.05)&(s.y>c_.cuello-.22),70,(.09,.16),off=.045,baja=.7,pre='j',an=.03)
    # parches y cuervo
    bt=s.sup()
    a=s.c.brazo['L'][0]+[.0,s.RB['L']+.075,0];U=.05;V1,F1=cz.malla([cz.E((0,0,0),(.62,.62,1.15),.2),cz.E((0,.85,.75),(.48,.48,.52),.4),cz.C((0,.05,-.8),(0,-.25,-2.3),.40,.14,.3,(1,.45,1)),cz.C((.45,.1,.1),(.35,-.05,-1.6),.30,.08,.15,(.6,1,1),1)],.07);s.pieza('cuervo',(a+[0,.03,0]+V1*U,F1.tolist(),_uv(V1*U,F1)),T('pelaje','#1c1a22','#0c0a10',esc=.06),s.rig('Arm_Or_Foreleg_L'),420);s.pieza('cuervo_p',une(tubo([a+U*np.array(x)+[0,.03,0] for x in((0,.85,1.15),(0,.80,1.7),(0,.62,2.0))],[.012,.008,.001],6),*[tubo([a+[k*.014,.0,.0],a+[k*.014,-.045,.01]],.004,5,arr=(0,0,1)) for k in(1,-1)]),T('laca','#2a2622'),s.rig('Arm_Or_Foreleg_L'),80);s.luz(une(*[bola(a+U*np.array([k*.40,.98,.98])+[0,.03,0],.006,7,5) for k in(1,-1)]),'Arm_Or_Foreleg_L','#ff4020',.6)
    # hoz de labranza
    s.asta('R',ma,-.95,.92,.018);p,d,f,l=s.eje('R');t=np.linspace(0,1,18);h_=p+d*.88;s.pieza('guadana',tubo([h_+f*(.58*x)+d*(.10*np.sin(pi*x*.75)-.24*x**2.2) for x in t],np.interp(t,[0,.12,.4,.8,1],[.030,.052,.050,.030,.002]),8,plano=.14,arr=l),hi,s.el('R'),240);s.pieza('atado',une(*[tubo([p+d*(.80+.016*i)+.026*(np.cos(a_)*f+np.sin(a_)*l) for a_ in np.linspace(0,2*pi,12,endpoint=False)],.009,5,True,arr=d) for i in range(6)]),so,s.el('R'),220)
    s.rostro(None,pest=False,dientes=False);s.ve(False,False,(1.75,2.5));s.fin(srgb('#5c4024'),.88,1.2,tris=1500,tapado=True)
# ------------------------------------------------------------------ espectro glacial
def f_nivareth():
    ficha('nivareth',{**FLACO,'clavicle':(1.4,1.1),'spine02':(1.3,1.05,1.12),'spine01':(1.36,1.05,1.15),'upperarm':(1.2,1.),'lowerarm':(1.3,1.),'wrist':(1.5,1.4),'head':(1.14,1.14)},SECO,2.10,'old_caucasian_male','ice',{**VIEJO},abierta='L')
    s=Sastre('nivareth');T=s.T;hu=T('hueso','#a8b8c0','#5c707c');di=T('hueso','#c8d4d8','#84949c');az=T('lana','#28404e','#14222c','#90b0bc');osc=T('lana','#141c24','#0a0f14','#6c8894');pl=T('hierro','#8c9ca8','#54626e')
    p,r=calavera(s,hu,di)
    for k in(1,-1):s.luz(bola(p+r*np.array([k*.32,-.13,.52]),[r*.080]*3,9,7),s.H,'#90e8ff',1.)
    huesos(s,hu);s.tunica(osc,.9,.020,tris=560);fv=s.faldon(az,s.pie-.02,.24,13,.03,.03,rasga=.55,rod=.6,tris=900,n=130);s.faldon(osc,s.pie+.0,.15,9,.02,.012,rasga=.30,rod=.6,tris=460);s.faldon(az,s.rod+.10,.15,7,.02,.055,rasga=.35,tris=460);s.cinto(osc,pl,.07,.075)
    manga_ancha(s,az,R1=.15,rasga=.05);s.coraza(az,.034,ancho=.95,tris=520,y0=s.cin-.06)
    # capucha honda
    P=lambda x,y,z:np.array([0,s.oj[1],s.cc[2]])+np.array([x,y,z])*s.hh*.5;L=[]
    for t in np.concatenate([np.linspace(0,.55,7),np.linspace(.62,1,8)]):e=max(0,(t-.55)/.45)*pi/2;z=1.45-1.65*t/.55 if e==0 else -.20-1.25*np.sin(e);k=max(np.cos(e),.03);L.append([P(1.12*k*np.sin(a),.12+(1.28*k if np.cos(a)>0 else 1.75)*np.cos(a)+.22*(1-t)*max(0,np.cos(a))**3,z+.25*max(0,np.cos(a))*(1-t)) for a in np.linspace(-2.45,2.45,46)])
    g=anillos(L,False);v=g[0];n=np.cross(v[46*3+23]-v[46*2+23],v[46*2+24]-v[46*2+23]);s.U=s.hh*.5;s.O=P(0,0,0);o=s.pieza('capucha',g if n[1]>0 else gira(g),az,lambda V:_rota(s,V,-.7,-1.7),620);modif(o,'SUBSURF',levels=1,render_levels=1);aplica(o);modif(o,'SOLIDIFY',thickness=.012,offset=-1);aplica(o);s.pieza('orla',tubo(L[0],.012,6),osc,lambda V:_rota(s,V,-.7,-1.7),200)
    s.pelambre(s.hombros(.10),0,(.1,.1)) if 0 else None;q=s.tr&(s.y>s.c.cuello-.13)&(s.y<s.c.cuello+.04)|(s.br&(s.tb<.28));pelliza(s,az,q=q,sep=.052,tris=420)
    # hielo
    rg=s.rg
    for q_,k in(('L',1),('R',-1)):
        a,b=s.c.brazo[q_][:2];ax=(b-a)/np.linalg.norm(b-a);s.cristal([(a+ax*(.10*j-.06)+np.array([0,s.RB[q_]+.045,.05*z]),[k*(.25+.35*j),1.,.35*z],rg.uniform(.16,.30)*(1.2-.25*j),.024) for j in range(3) for z in(-1,0,1)],'Arm_Or_Foreleg_'+q_,'#a8ecff',.35)
    s.cristal([(P(x,1.52-.45*abs(x),.25),[x*.6,1.,.1],.10+.10*(1-abs(x)),.016) for x in(-.75,-.4,0,.4,.75)],s.H,'#a8ecff',.35)
    baculo(s,T('madera','#2c3c48'),pl,'#a0f0ff',garras=4);s.rostro(None,pest=False,dientes=False);s.ve(False,False);s.vis|=s.cabV&(np.abs(s.y-s.oj[1]+.02)<.03)&(np.abs(s.V[:,0])<.02)&(s.V[:,2]<0);s.fin(srgb('#202c34'),.8,.5,tris=200,tapado=True)
# ------------------------------------------------------------------ cobra
def f_zahrakan():
    ficha('zahrakan',ATLETA,MACHO,2.16,'middleage_caucasian_male','brown',{**TORSO},marca=.8,luzpiel=0.62)
    s=Sastre('zahrakan');or_,az,ro,tur,li=EG(s);T=s.T;es=T('escamas','#748a48','#4a5c2e','#c4b878',esc=.075,rel=.6,rug=.58,hueco=.6,desgaste=.04);tel=T('lana','#94241c','#5c120e','#c89a3c');bt=tronco(s)
    s.pantalon(T('escamas','#66793e','#435229',esc=.075,rug=.6),None,.012,480);s.faldon(tel,s.rod+.02,.12,10,.016,.03,rasga=.10,sobre=(s.pan,),angs=(.35,2*pi-.35),tris=560,n=110);s.faldon(T('lana','#c08a2c','#80581c','#94241c'),s.rod-.14,.09,2,.008,.045,angs=(-.34,.34),rasga=.06,tris=170,n=40);s.cinto(or_,or_,.095,.046)
    cabeza(s,'zahrakan',es,1.36,lambda V:np.clip((-.12-V[:,1])*8,0,1)*(V[:,2]>-.2),'#ffd020',.9,2300,dz=.02);P=s.P
    mk=lambda V:np.maximum((V[:,2]>-.52)*(np.abs(V[:,0])<.62)*(V[:,1]<.2)*((V[:,1]*5.5)%1>.22),(V[:,2]<-.55)*(np.abs(np.hypot((np.abs(V[:,0])-.75)/.42,(V[:,1]+.55)/.48)-.8)<.25))*1.
    s.sdf('capuchon',cz.capuchon(),es,lambda V:_rota(s,V,-.4,-2.2),1500,.045,None,mk)
    di=T('hueso','#e4dcc4','#b0a47c');dientes(s,[(.24,-.18,1.25)],di,.52,.07,s.rig(s.H),-1,dz=-.25,n=40);dientes(s,[(.22,-.52,1.15)],di,.18,.05,s.rig(MAND),1,n=24)
    s.pieza('lengua',une(tubo([P(0,-.44,.7),P(0,-.46,1.5),P(0,-.56,2.0)],np.array([.09,.06,.045])*s.U,7,plano=.4,arr=(0,1,0)),*[tubo([P(0,-.55,1.96),P(k*.10,-.66,2.25),P(k*.20,-.62,2.5)],np.array([.04,.03,.004])*s.U,6) for k in(1,-1)]),T('goma','#a02430','#5c1018'),s.rig(MAND),160)
    s.hombreras(or_,tel,4,k=1.16,tris=540);collar(s,(or_,ro,or_),bt,.150,.034);s.brazales(or_,ro,1.3,1.9,.016);s.grebas(or_,ro,.022);dedos_garra(s,T('hueso','#241c14'),.8);garras_pie(s,T('hueso','#241c14'));[jopesh(s,q,or_,T('cuero','#3c1c14')) for q in'LR']
    s.rostro(None,pest=False,dientes=False);s.pinturas=[(ESC(95,.65),'#141c0c'),(lambda Q:np.clip((.085-np.abs(Q[:,0]))*30,0,1)*(Q[:,2]>.03)*(((Q[:,1]*22)%1)>.2)*.75,'#b8a870')];s.ve(False,True,(0,2.4),(s.cin-.05,9),(-1,s.pie+.12));s.fin(srgb('#435226'),.88,1.,tris=4800,brillo=.6,tapado=True)
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
