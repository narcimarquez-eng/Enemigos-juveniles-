# Diez de escama y pluma: pangolín, tortuga caimán, anquilosaurio, ceratops, varano, basilisco, camaleón, raptor, tiranosaurio y ave del terror.
from cuatro import *
from pelos import _hex
import fiera as fi
from fiera import _malla as _malla_,_caja as _caja_
from pelos import pluma
def bip(id,nom,U,sube=.05,pasa=.04,gi=0.,**k):
    s=Fiera(id);s.bipedo(**k);s.cara(nom,U,sube,pasa,gi);fi.YK[0]=s.J[KN+'L'][1];return s
def esca(s,a,b,c=None,esc=.07,rel=.9,rug=.55,**k):return s.T('escamas',a,b,c,esc=esc,rel=rel,rug=rug,metal=0,desgaste=k.pop('desgaste',.03),mugre=k.pop('mugre',.2),hueco=k.pop('hueco',.55),**k)
Qh=lambda s,V:(V-s.O)@s.RG/s.U
raya=lambda s,f=20,u=.5,k=.9:lambda V,N:(np.sin(V[:,2]*f+1.8*np.sin(V[:,1]*7)+np.abs(V[:,0])*6)>u)*np.clip((V[:,1]-s.yc+.12)*8,0,1)*k
lomo=lambda s,k=.8:lambda V,N:np.clip(N[:,1]*1.5-.2,0,1)*np.clip((V[:,1]-s.yc+.1)*6,0,1)*k
def fila_dientes(s,di,x,y,z0,z1,n,h,r,rig,sube,ce=.35,var=.3):
    """Hilera de dientes por los dos lados del morro, de z0 a z1; x es la media anchura atrás y ce lo que se cierra delante."""
    U=s.U;G_=[]
    for k in(1,-1):
        for i in range(n):t=(i+.5)/n;z=z0+(z1-z0)*t;xx=k*x*np.sqrt(max(.02,1-(1-ce)*t*t));l=h*(1-var+var*2*s.rg.random());b=s.P(xx,y,z);G_.append(tubo([b,b+s.RG@np.array([0,sube*l*.55,.02*l])*U,b+s.RG@np.array([-k*.08*l,sube*l,-.12*l])*U],[r*U,r*U*.75,.0008],5,arr=(0,0,1)))
    s.pieza('dientes%d'%len(s.pr),une(*G_),di,s.rig(rig),18*n*2)
def pico_(s,secs,mat,tris=240):P=s.P;s.pieza('pico',anillos([[P(w*np.sin(h),y+hh*np.cos(h),z) for h in np.linspace(0,2*pi,20,endpoint=False)] for z,y,w,hh in secs][::-1]),mat,s.rig(HD),tris)
def lagarto(s,pts,R,**k):s.cola_(pts,R,.010,18)
# ------------------------------------------------------------------ pangolín
def f_tengri():
    s=base('tengri','pangolin',.150,.02,.02,.12,pecho=(.24,.27),vientre=(.27,.28),grupa=(.24,.27),cruz=.03,cuello=(.21,.14),brazo=(.110,.080,.062),pierna=(.125,.080,.056),pata=(.075,.045,.095),corvejon=.07);T=s.T
    lagarto(s,[(0,.68,-.55),(.02,.52,-.80),(.07,.34,-1.02),(.13,.24,-1.25),(.20,.16,-1.55)],[.20,.17,.13,.10,.045]);pi_=T('cuero','#a8886c','#7c5e48','#c8ac90',esc=.08,rel=.7);s.modela(pi_,pat=vient(s,5),tris=(3200,2200));s.quijada(pi_);s.ojo('#6c4420');nariz(s,(0,-.19,1.90),(.13,.10,.07),'#3c2824');s.pieza('lengua',tubo([s.P(0,-.30,1.6),s.P(.02,-.42,2.1),s.P(.10,-.62,2.4),s.P(.16,-.60,2.65)],np.array([.05,.045,.035,.01])*s.U,7,plano=.5,arr=(1,0,0)),T('goma','#c06468','#7c3438',rug=.2),s.rig(MAND),70);s.garras(T('hueso','#c8b890','#7c6844'),.085,.014,.7)
    pl=T('hueso','#9c6c34','#6c441e','#d8b070',esc=.10,rel=.55,rug=.42,desgaste=.25,mugre=.15)
    s.escudos(lambda V,N:(N[:,1]>-.35)&(V[:,1]>.20)&(Qh(s,V)[:,2]<-.35),pl,lambda p:.135-.05*np.clip(abs(p[2]+.1)-.6,0,1),lambda p:.068-.028*np.clip(abs(p[2]+.1)-.6,0,1),.066,.16,.28,900,tris=8,fl=lambda p,n:np.array([0,-.45*abs(n[0]),-1.]));s.escudos(lambda V,N:(Qh(s,V)[:,2]>-.38)&(Qh(s,V)[:,2]<1.0)&(Qh(s,V)[:,1]>.22),pl,.050,.026,.026,.14,.25,160,'placasc',6);s.escudos(lambda V,N:(V[:,1]<.36)&(V[:,1]>.12)&(V[:,2]>-.65)&(np.abs(V[:,0])>.12)&((N[:,0]*np.sign(V[:,0])>.1)|(N[:,2]>.4)),pl,.075,.038,.040,.15,.28,300,'placasp',6,fl=lambda p,n:np.array([0,-1,-.1]))
    s.fin()
# ------------------------------------------------------------------ tortuga caimán
def f_grondar():
    s=base('grondar','tortuga',.175,.03,.03,pecho=(.42,.20),vientre=(.44,.20),grupa=(.40,.20),cuello=(.17,.145),brazo=(.125,.095,.078),pierna=(.135,.092,.070),pata=(.100,.045,.110),corvejon=.05,baja=-.02);T=s.T
    lagarto(s,[(0,.46,-.60),(0,.34,-.85),(0,.20,-1.10),(0,.14,-1.42)],[.12,.09,.06,.018]);pi_=T('cuero','#5c6440','#3c4028','#98946c',esc=.06,rel=1.1,rug=.75,borde2='#2c3020',mugre=.35);s.modela(pi_,pat=vient(s,6),pat2=lambda V,N:np.clip(ruido(V,2.),0,1)*.7,rel=lambda P:-.006*np.maximum(0,np.sin(P[...,0]*70)*np.sin(P[...,1]*70)*np.sin(P[...,2]*70)));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.8);s.ojo('#d8a828','v');s.garras(T('hueso','#3c3426','#1c1812'),.075,.017);boca(s,y=-.36,z1=.95,lengua='#b86468')
    pc=T('hueso','#8c8058','#4c4428',esc=.10);pico_(s,((.80,.04,.50,.37),(1.05,.02,.43,.38),(1.28,-.04,.33,.35),(1.45,-.14,.19,.31),(1.52,-.32,.07,.20),(1.50,-.50,.01,.03)),pc)
    # caparazón: domo con escudos y tres quillas
    zc=-.02;yb=.56;ce=[(x*.21,z) for z in np.linspace(.36,-.44,4) for x in(-1.35,0,1.35)]
    def rel(P):
        x,y,z=P[...,0],P[...,1],P[...,2]-zc;d=np.stack([np.hypot(x-a,(z-b+zc)*1.05) for a,b in ce]);q=np.sort(d,0);g=q[1]-q[0];return .018*np.clip(1-g/.030,0,1)-.055*np.clip(1-q[0]/.13,0,1)**1.2-.0035*np.sin(q[0]*150)
    V,F=_malla_([E_((0,yb,zc),(.58,.40,.74),.1),E_((0,yb-.03,zc),(.64,.10,.80),.08),E_((0,yb-.50,zc),(1.2,.40,1.4),.05,resta=1)],.0125,rel);ca=T('hueso','#5c5434','#38341f','#8c7c4c',esc=.14,rel=.9,rug=.7,mugre=.2,borde2='#3c5c28');WC=lambda X:s.pesa(X,.10,(AR,EL,LE,KN,NK,HD,TA,TB));o=s.pieza('caparazon',(V,F.tolist(),_caja_(V,F)),ca,WC,1700,1.2);bordea(o,np.clip((V[:,1]-yb-.26)*7,0,1));bordea(o,np.clip(ruido(V,2.2)*1.6,0,1)*np.clip((V[:,1]-yb)*6,0,1),'borde2')
    s.pieza('bordes',une(*[tubo([[.60*np.sin(a),yb-.01,zc+.76*np.cos(a)],[.70*np.sin(a),yb-.01,zc+.87*np.cos(a)],[.79*np.sin(a),yb+.03,zc+.97*np.cos(a)]],[.062,.045,.004],7,plano=.6) for a in np.linspace(.62,2*pi-.62,17)]),ca,WC,420)
    # musgo y setas del islote
    s.tonos('#2c4c1c','#7ca83c',60,'g',4);b=BVHTree.FromPolygons([Vector(x) for x in V],F.tolist())
    for _ in range(150):
        x,z=s.rg.uniform(-.42,.42),s.rg.uniform(-.55,.45);h=b.ray_cast(Vector((x,2,z)),Vector((0,-1,0)))
        if h[0] is None:continue
        p=np.array(h[0]);l=s.rg.uniform(.05,.12);d=np.array([s.rg.normal(0,.35),1,s.rg.normal(0,.35)]);s.ca.carta(np.array([p-[0,.01,0],p+d*l*.6,p+d*l+[0,-.01,0]]),s.rg.normal(0,1,3)*[1,0,1],[.035,.04,.02],s._m('g'),WC(p[None])[0],p-[0,.3,0])
    so=T('hueso','#c86030','#8c3818');ta=T('hueso','#d8ccac');G1=[];G2=[]
    for x,z,l in((.20,.10,.10),(.26,.05,.07),(-.24,-.22,.11),(-.18,-.27,.075),(-.30,-.18,.06),(.10,-.42,.08)):p=np.array(b.ray_cast(Vector((x,2,z)),Vector((0,-1,0)))[0]);G1.append(tubo([p-[0,.02,0],p+[.005,l,0]],[l*.16,l*.12],7,arr=(1,0,0)));G2.append(bola(p+[.005,l,0],[l*.55,l*.32,l*.55],10,6))
    s.pieza('tallos',une(*G1),ta,WC,80);s.pieza('sombreros',une(*G2),so,WC,300);s.fin()
# ------------------------------------------------------------------ anquilosaurio
def f_ankor():
    s=base('ankor','anquilo',.170,.03,.04,.12,pecho=(.36,.27),vientre=(.42,.28),grupa=(.38,.27),cuello=(.22,.17),brazo=(.125,.095,.080),pierna=(.150,.100,.078),pata=(.092,.045,.095),dedos='elefante',corvejon=.05);T=s.T
    lagarto(s,[(0,.66,-.60),(0,.54,-.95),(0,.44,-1.30),(0,.42,-1.62),(0,.44,-1.90)],[.19,.13,.085,.062,.060]);s.mus(TB,E_((.10,.45,-2.02),(.16,.10,.20),.05,1),E_((0,.45,-2.14),(.13,.11,.12),.05))
    pi_=esca(s,'#a08058','#6c5438','#d8c8a0',esc=.09,borde2='#8c3820');s.modela(pi_,paso=.014,pat=vient(s,5),pat2=suma(lomo(s,.55),lambda V,N:np.clip(ruido(V,1.3)-.3,0,1)*(V[:,1]>.5)));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.8);s.ojo('#d89030');di=T('hueso','#e0d2ac','#8c7850',esc=.10,rel=.6)
    pico_(s,((1.22,-.16,.46,.28),(1.42,-.20,.43,.26),(1.56,-.26,.30,.21),(1.63,-.36,.12,.13),(1.60,-.44,.01,.02)),T('hueso','#5c4c34','#2c2418',rug=.4))
    # osteodermos en hileras y púas laterales
    G_=[];P_=[];WC=lambda X:s.pesa(X,.06,(AR,EL,LE,KN,HD))
    for z in np.linspace(.50,-.80,9):
        k=1-.45*max(0,-z-.45)/.35
        for a in(-.95,-.58,-.2,.2,.58,.95):x,d=s.anillo_(z,a);r=.050*k;G_.append(tubo([x-d*.02,x+d*.022,x+d*(.065*k)+[0,0,-.02]],[r*1.15,r*.9,.004],8,plano=1.25,arr=(1,0,0)))
        for sg in(1,-1):x,d=s.anillo_(z,sg*1.42);l=(.24 if z>-.2 else .17)*k;P_.append(tubo([x-d*.04,x+d*l*.5+[0,.0,-.02],x+d*l+[0,.05,-.10]],[.058*k,.040*k,.002],8,plano=.7,arr=(0,0,1)))
    s.pieza('osteo',une(*G_),di,WC,900);s.pieza('puas_l',une(*P_),di,WC,420);s.escudos(lambda V,N:(N[:,1]>.35)&(V[:,1]>s.yc)&(Qh(s,V)[:,2]<-.2)&(V[:,2]>-1.4),T('hueso','#8c6444','#583c28','#c8a878',rel=.5),.055,.034,.062,.10,.4,170,'escud',6)
    G_=[]
    for i in range(5,15):
        q=s.Qc[i];r=s.Rc[i]
        for sg in(1,-1):G_.append(tubo([q+[sg*r*.7,.01,0],q+[sg*(r+.075),.02,-.05]],[.030,.002],6,arr=(0,0,1)))
    s.pieza('puas_c',une(*G_),di,WC,240);s.pieza('maza',une(*[tubo([[sg*x*.6,.45+y*.5,-2.02+z*.5],[sg*x,.45+y,-2.02+z]],[.050,.003],7,arr=(.2,1,.1)) for sg in(1,-1) for x,y,z in((.27,.03,.05),(.24,.06,-.16),(.10,.18,-.05),(.07,.10,-.30))]),di,s.rig(TB),130)
    s.fin()
# ------------------------------------------------------------------ ceratops
def f_kragor():
    s=base('kragor','ceratops',.215,.05,.04,.22,pecho=(.31,.35),vientre=(.33,.35),grupa=(.30,.35),cruz=.03,cuello=(.27,.21),brazo=(.155,.112,.088),pierna=(.195,.120,.088),pata=(.105,.05,.115),dedos='elefante',corvejon=.08);T=s.T
    lagarto(s,[(0,.96,-.72),(0,.84,-1.02),(0,.70,-1.32),(0,.62,-1.70)],[.21,.13,.075,.018]);pi_=esca(s,'#7c8054','#50543a','#c0b48c',esc=.10,borde2='#a04020');s.modela(pi_,paso=.014,pat=vient(s,5),pat2=raya(s,15,.45,.75));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.7);s.ojo('#e0a030');di=T('hueso','#e0d0a8','#7c6440',esc=.14,rel=.6);P=s.P;U=s.U
    pc=T('hueso','#5c5038','#2c261a');s.pieza('pico',tubo([P(0,-.14,1.42),P(0,-.28,1.74),P(0,-.62,1.90),P(0,-.92,1.80)],np.array([.24,.22,.13,.005])*U,10,plano=.8,arr=(1,0,0)),pc,s.rig(HD),110);cuernos_(s,di,[(.34,.52,.42),(.46,1.05,.78),(.52,1.62,1.15),(.46,2.25,1.35)],[.20,.165,.11,.006],300,.03);s.pieza('nasal',tubo([P(0,.20,1.22),P(0,.62,1.38),P(0,1.02,1.36)],np.array([.20,.13,.005])*U,10,arr=(1,0,0)),di,s.rig(HD),90)
    # gola con ventanas pintadas y picos
    L=[];hs=np.linspace(-1.95,1.95,49);rad=lambda h:1.92-.28*abs(h/1.95)**2
    for t in np.linspace(0,1,14):L.append([P(np.sin(h)*(.50+(rad(h)-.50)*t),.22+np.cos(h)*(.42+(rad(h)*.95-.42)*t),-.12-.62*t+.30*t*t-.20*abs(np.sin(h))*t+.03*np.cos(h*9)*t) for h in hs])
    g=anillos(L,False);v=g[0];nn=np.cross(v[49*6+24]-v[49*5+24],v[49*5+25]-v[49*5+24]);go=esca(s,'#7c8054','#50543a','#c84c20',esc=.09,borde2='#e8b060');o=s.pieza('gola',g if nn@(s.RG@np.array([0,0,1.]))>0 else gira(g),go,s.rig(HD),760,1.5);t=np.repeat(np.linspace(0,1,14),49);h=np.tile(hs,14);oj=np.exp(-(((t-.58)/.24)**2+((np.abs(h)-.62)/.36)**2)**2);bordea(o,np.clip(oj*1.4+.6*(np.sin(h*14)>.55)*(t>.35),0,1));bordea(o,np.exp(-(((t-.58)/.11)**2+((np.abs(h)-.62)/.17)**2)**2),'borde2');modif(o,'SOLIDIFY',thickness=.030,offset=-1);aplica(o)
    s.pieza('epo',une(*[tubo([L[-1][i]-(np.array(L[-1][i])-L[-3][i])*.3,L[-1][i]+(np.array(L[-1][i])-L[-3][i])*.55,L[-1][i]+(np.array(L[-1][i])-L[-3][i])*1.5+s.RG@np.array([0,0,.05])],[.034,.026,.002],7,arr=(0,0,1)) for i in range(2,48,4)]),di,s.rig(HD),260)
    for h_ in(EL,KN):
        for q,sg in(('L',1),('R',-1)):c=s.pies[h_]*[sg,1,1];zz=c[2]-s.dat[2]*.35;s.pieza('unas'+h_+q,une(*[bola([c[0]+.092*np.sin(a),.030,zz+.012+.106*np.cos(a)],[.026,.030,.020],8,6) for a in(-.7,0,.7)]),di,s.rig(h_+q),100)
    cu=T('cuero','#4c2e1c','#26160c');hi=T('hierro','#6c625c','#38302c','#a07838');s.manta('barda',hi,.26,-.40,1.02,.030,620,nz=44,ondas=0,lam=4,borde=.02,gros=.012);s.cincha('cincha',cu,.14,.05,.022);s.cincha('cincha2',cu,-.30,.05,.022);W=lambda X:s.pesa(X,.06,(AR,EL,LE,KN,NK,HD));s.pieza('pinchos',une(*[tubo([x+d*.04,x+d*.13+[0,0,-.02]],[.028,.001],8,arr=(0,0,1)) for zz in(.16,0,-.16,-.32) for a in(-.6,0,.6) for x,d in[s.anillo_(zz,a)]]),hi,W,260)
    s.fin()
# ------------------------------------------------------------------ varano acorazado
def f_skarn():
    s=base('skarn','varano',.185,.04,.02,pecho=(.185,.23),vientre=(.175,.18),grupa=(.165,.19),cuello=(.145,.115),brazo=(.095,.066,.048),pierna=(.125,.074,.046),pata=(.074,.036,.105),dedos=5);T=s.T
    lagarto(s,[(0,.92,-.62),(0,.82,-.95),(0,.70,-1.28),(0,.66,-1.60),(0,.72,-1.88)],[.135,.095,.065,.040,.010]);pi_=esca(s,'#6c7040','#3e4426','#b8b080',esc=.055,borde2='#24281a');s.modela(pi_,pat=vient(s,6),pat2=raya(s,24,.35,.85));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.7);s.ojo('#e8c020','v');di=T('hueso','#e8dcb8','#a08c5c');fila_dientes(s,di,.30,-.24,.55,1.72,8,.16,.034,HD,-1);fila_dientes(s,di,.26,-.30,.60,1.60,8,.13,.030,MAND,1);boca(s,ancho=.24,y=-.24,z1=1.5,lengua='#8c4c6c');s.garras(T('hueso','#241e16'),.060,.012)
    s.pieza('bifida',une(*[tubo([s.P(0,-.27,1.6),s.P(0,-.34,2.0),s.P(k*.07,-.40,2.25),s.P(k*.15,-.34,2.45)],np.array([.045,.04,.025,.004])*s.U,6,arr=(1,0,0)) for k in(1,-1)]),T('goma','#7c3458','#401828',rug=.2),s.rig(MAND),90);cuernos_(s,T('hueso','#4c4230','#241e16','#a89468'),[(.36,.36,-.05),(.50,.72,-.42),(.52,.86,-.90)],[.13,.085,.006],160,.05)
    pl=T('hueso','#4c4c30','#2c2c1c','#9c9468',rel=.6,rug=.5);s.escudos(lambda V,N:(N[:,1]>.10)&(V[:,1]>s.yc-.03)&(Qh(s,V)[:,2]<-.5)&(V[:,2]>-1.5),pl,lambda p:.075-.030*np.clip(-p[2]-.6,0,1),lambda p:.040-.016*np.clip(-p[2]-.6,0,1),.046,.20,.5,380,tris=8);G_=[]
    for y,z in cresta_(s,.62,-1.45,24):h=.085*(1-.6*max(0,-z-.4)/1.);G_.append(hoja_([0,y-.015,z],[0,1,-.55],h,.030,[1,0,0],.25))
    s.pieza('cresta',une(*G_),pl,lambda X:s.pesa(X,.05,(AR,EL,LE,KN)),520);cu=T('cuero','#5c3820','#2c1a0e');hi=T('hierro','#7c746c','#403a34','#a88848');s.collar_(hi,.22,.020,1.14,'collar',240,hi,10,.055);s.cincha('cincha',cu,.0,.045,.035)
    s.fin()
# ------------------------------------------------------------------ basilisco
def f_drakmor():
    s=base('drakmor','basilisco',.190,.03,.03,pecho=(.27,.21),vientre=(.28,.20),grupa=(.25,.20),cuello=(.19,.145),brazo=(.105,.080,.060),pierna=(.125,.082,.056),pata=(.088,.038,.110),dedos=5,corvejon=.06);T=s.T
    lagarto(s,[(0,.58,-.62),(0,.44,-1.0),(0,.28,-1.42),(0,.16,-1.85),(0,.20,-2.20)],[.18,.13,.09,.055,.012]);pi_=esca(s,'#1f6e5a','#0f3a34','#c0d0a8',esc=.06,rug=.40,borde2='#0a2822',luz='#8cff50');s.modela(pi_,pat=vient(s,6),pat2=raya(s,17,.40,.85),luz=lambda V,N:np.clip(1.4-np.abs(np.sin(V[:,2]*19)-0)/.10,0,1)*(np.abs(V[:,1]-s.yc+.02+.05*np.sin(V[:,2]*19+1))<.022)*(np.abs(N[:,0])>.6)*(Qh(s,V)[:,2]<-.6)*(V[:,2]>-.7));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.8);s.ojo('#d8ff60',fuerza=1.);di=T('hueso','#ece4c0','#9c9060');fila_dientes(s,di,.36,-.28,.50,1.62,8,.20,.042,HD,-1);fila_dientes(s,di,.31,-.38,.55,1.50,7,.17,.038,MAND,1);boca(s,ancho=.28,y=-.30,z1=1.4,lengua='#7c3c5c');s.garras(T('hueso','#1c1c16'),.062,.014)
    cuernos_(s,T('hueso','#c8bc90','#4c4430'),[(.42,.40,.0),(.62,.82,-.40),(.66,1.02,-.95),(.56,1.05,-1.40)],[.16,.12,.075,.006],240,.05)
    # velas del lomo y la gorguera
    me=T('goma','#1f9c74','#0c4c3c','#a8f0a0',esc=.2,rel=.3,rug=.35);ra=T('hueso','#0f3a34','#0a2420');CR=cresta_(s,s.J[HD][2]-.20,-1.30,34);H=lambda t:.24*np.sin(np.clip(t*1.05,0,1)*pi)**.7*(1-.35*t)+.015;L=[]
    for j in np.linspace(0,1,7):L.append([[0,y-.02+H(i/33)*j*(1-.13*(i%2)*(j>.8)),z-.10*j] for i,(y,z) in enumerate(CR)])
    g=anillos(L,False);WW=lambda X:s.pesa(X*[1,1,1]-[0,.0,0],.07,(AR,EL,LE,KN));o=s.pieza('vela',g,me,lambda X:s.pesa(np.stack([X[:,0],np.interp(-X[:,2],[-z for _,z in CR],[y for y,_ in CR]),X[:,2]],1),.06,(AR,EL,LE,KN)),420);bordea(o,np.clip((np.repeat(np.linspace(0,1,7),34)-.6)*2.6,0,1));modif(o,'SOLIDIFY',thickness=.008,offset=0);aplica(o)
    s.pieza('radios',une(*[tubo([[0,y-.03,z],[0,y+H(i/33)*1.05,z-.105]],[.011,.003],5,arr=(1,0,0)) for i,(y,z) in list(enumerate(CR))[1:33:2]]),ra,lambda X:s.pesa(np.stack([X[:,0],np.interp(-X[:,2],[-z for _,z in CR],[y for y,_ in CR]),X[:,2]],1),.06,(AR,EL,LE,KN)),200);P=s.P
    for k in(1,-1):
        an=np.linspace(-.6,1.0,7);R0=P(k*.55,.05,-.10);D=[s.RG@np.array([k*.92*np.cos(a),np.sin(a),-.55]) for a in an];D=[d/np.linalg.norm(d) for d in D];n_=25;L=[]
        for j in np.linspace(0,1,6):
            R=[]
            for i in range(n_):t=i/(n_-1)*6;a=min(5,int(t));f=t-a;d=D[a]*(1-f)+D[a+1]*f;R.append(R0+d*.27*j*(1-.22*np.sin(pi*f)*j))
            L.append(R)
        g=anillos(L,False);o=s.pieza('gorguera%d'%k,g,me,s.rig(HD),190);bordea(o,np.clip((np.repeat(np.linspace(0,1,6),n_)-.6)*2.6,0,1));modif(o,'SOLIDIFY',thickness=.007,offset=0);aplica(o);s.pieza('varas%d'%k,une(*[tubo([R0,R0+d*.285],[.013,.003],5) for d in D]),ra,s.rig(HD),90)
    s.fin()
# ------------------------------------------------------------------ camaleón
def f_zekko():
    s=base('zekko','camaleon',.170,.04,.04,pecho=(.115,.23),vientre=(.120,.24),grupa=(.105,.18),cuello=(.12,.115),brazo=(.072,.046,.032),pierna=(.082,.050,.032),pata=(.050,.040,.060),dedos=3,corvejon=.05);T=s.T
    a=np.linspace(0,2*pi*1.35,14);R=np.linspace(.27,.055,14);C=np.array([0,.33,-.98]);esp=[(0,C[1]+R[i]*np.cos(a[i]),C[2]-R[i]*np.sin(a[i])) for i in range(14)];lagarto(s,[(0,.76,-.50),(0,.70,-.72),(0,.63,-.88)]+esp[1:],None or [.085,.070,.058,.05,.04,.03,.022,.014]);pi_=T('escamas','#4a7f44','#275a3a','#c4b050',esc=.045,rel=.8,rug=.45,metal=0,desgaste=.05,mugre=0,hueco=.5,borde2='#2c6480')
    s.modela(pi_,paso=.0105,pat=lambda V,N:np.clip((np.sin(V[:,2]*26+2.4*np.sin(V[:,1]*8))-.55)*3,0,1)*(V[:,1]>.45)*.9,pat2=lambda V,N:np.clip((np.sin(V[:,2]*26+2.4*np.sin(V[:,1]*8)+3.1)-.65)*3,0,1)*(V[:,1]>.45)*.85+np.clip(ruido(V,3)-.6,0,1)*(V[:,1]<.45));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.5)
    ne=T('laca','#0c0a08',rug=.1);P=s.P;U=s.U
    for (p,r) in s.ojos:
        for k in(1,-1):c=P(p[0]*k,p[1],p[2]);d=s.RG@np.array([k*.86,.05,.50]);d/=np.linalg.norm(d);s.pieza('globo%d'%k,bola(c-d*r*U*.25,r*U*1.05,16,10),pi_,s.rig(HD),110);s.pieza('iris%d'%k,_iris(c-d*r*U*.2,r*U*1.10,d,.50,.50),T('laca','#f0b020',rug=.1),s.rig(HD),50);s.pieza('pup%d'%k,_iris(c-d*r*U*.2,r*U*1.14,d,.26,.26),ne,s.rig(HD),40)
    G_=[hoja_([0,y-.012,z],[0,1,-.4],.050*(1-.5*max(0,-z-.3)),.020,[1,0,0],.3) for y,z in cresta_(s,.42,-.55,20)];s.pieza('cresta',une(*G_),T('hueso','#c4b050','#7c6c28'),lambda X:s.pesa(X,.05,(AR,EL,LE,KN)),360);s.garras(T('hueso','#2c3c24'),.030,.008)
    # lengua recogida que asoma, con punta en maza
    ro=T('goma','#e07080','#a03c50',rug=.18);s.pieza('lengua',une(tubo([P(0,-.30,.70),P(0,-.32,1.35),P(0,-.62,1.95),P(0,-1.35,2.15),P(.0,-1.95,2.0)],np.array([.13,.12,.10,.10,.13])*U,9,arr=(1,0,0)),bola(P(0,-2.05,1.98),np.array([.20,.22,.20])*U,12,8)),ro,s.rig(MAND),260);cuernos_(s,T('hueso','#c8b878','#6c5c30'),[(.13,.18,1.10),(.16,.42,1.48),(.15,.55,1.85)],[.075,.05,.005],130,.06)
    s.fin()
# ------------------------------------------------------------------ raptor emplumado
def plumas(s,sel,n,L,tono,pre,an,alza=.3,fl=None,y=512,cae=.0,sep=.004):
    if pre not in s.nk:
        for i,(a,b) in enumerate(tono):s.at.pon(pre+'%d'%i,pluma(128,384,a,b,s.rg),(i%4)*128 if y==512 else 512+(i%4)*128,y)
        s.nk[pre]=len(tono)
    s.manto(sel,n,L,None,an,alza,pre,fl=fl,cae=cae,sep=sep)
def abanico(s,pre,base,dirs,L,an,hueso,lado=None):
    w=np.zeros(s.M);w[s.N.index(hueso)]=1
    for i,(b,d) in enumerate(zip(base,dirs)):d=np.array(d,float);d/=np.linalg.norm(d);l=L[i] if np.ndim(L) else L;s.ca.carta(np.array([b,b+d*l*.5,b+d*l+[0,-.02,0]]),np.cross(d,lado if lado is not None else [0,1,0]),[an*.7,an,an*.8],s._m(pre),w,np.array(b)-[0,.1,0])
def f_skirr():
    s=bip('skirr','raptor',.175,.04,.02,pecho=(.150,.195),grupa=(.150,.185),cuello=(.095,.080),muslo=(.125,.070,.038),brazo=(.048,.034),pata=(.055,.032,.105),mano=1.2);T=s.T
    lagarto(s,[(0,1.0,-.28),(0,.92,-.62),(0,.80,-1.0),(0,.78,-1.38)],[.13,.085,.050,.018]);pi_=esca(s,'#8c7c48','#5c4e2c','#d8c890',esc=.05,borde2='#3c2c1c');s.modela(pi_,pat=lambda V,N:np.clip(-N[:,1]*1.4+.1,0,1)*(V[:,1]>.7),pat2=suma(raya(s,24,.4,.8),lambda V,N:np.clip((.25-V[:,1])*6,0,1)*.6),tris=(4200,3000));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.7);s.ojo('#ffb020','v');di=T('hueso','#ece0bc','#a08c5c');fila_dientes(s,di,.23,-.24,.50,1.62,9,.15,.030,HD,-1);fila_dientes(s,di,.20,-.32,.55,1.48,8,.12,.027,MAND,1);boca(s,ancho=.19,y=-.27,z1=1.4);s.garras2(T('hueso','#1c1612'),.050,.013,.075,.050)
    ro=[('#4c1410','#c83020'),('#6c1c12','#e85028'),('#141c38','#2c5cb0'),('#2c1410','#8c2418')];pa=[('#3c2c1c','#8c6c40'),('#4c3820','#a8864c'),('#2c2014','#6c5030'),('#5c4426','#c0a064')];at=lambda p,n:np.array([0,-.35,-1.])
    plumas(s,lambda V,N:(V[:,1]>.80)&(Qh(s,V)[:,2]<-.35)&((N[:,1]>-.5)|(V[:,1]>1.2))&(np.abs(V[:,2]-.1)<1.4)&(V[:,2]>-1.25),900,(.07,.13),pa,'e',.050,.18,at,512,.05);plumas(s,lambda V,N:(np.abs(V[:,0])<.045)&(N[:,1]>.2)&(V[:,1]>1.15)&(Qh(s,V)[:,2]<.25)&(Qh(s,V)[:,1]>-2.5),110,(.12,.21),ro,'r',.050,.95,lambda p,n:np.array([0,.4,-1.]),128)
    for k,q in((1,'L'),(-1,'R')):
        a=s.J[EL+q];b=s.mano*[k,1,1];n=9;B=[a+(b-a)*t for t in np.linspace(-.25,1.05,n)];abanico(s,'r',B,[[k*.45,-.55-.2*t,-1+.5*t] for t in np.linspace(0,1,n)],np.linspace(.20,.30,n),.055,EL+q,[k,0,0])
    n=11;B=[s.Qc[int(i)] for i in np.linspace(9,17,n) for _ in(0,1)];abanico(s,'r',B,[[k*.55,.05,-1] for _ in range(n) for k in(1,-1)],[x for x in np.linspace(.16,.34,n) for _ in(0,1)],.075,TB)
    cu=T('cuero','#4c2c18','#26160c');tu=T('laca','#2c9c9c','#145c5c');hu=T('hueso','#e0d4b4','#a08c64');s.fin()
# ------------------------------------------------------------------ tiranosaurio
def f_tyrakh():
    s=bip('tyrakh','tirano',.245,.03,.02,pecho=(.245,.29),grupa=(.235,.28),cuello=(.20,.165),muslo=(.190,.108,.066),brazo=(.045,.034),pata=(.095,.048,.150),curva_=.10,mano=.75);T=s.T
    lagarto(s,[(0,1.20,-.28),(0,1.10,-.72),(0,.96,-1.15),(0,.92,-1.70)],[.23,.165,.10,.020]);pi_=esca(s,'#6c5a40','#40331f','#c0a880',esc=.075,rel=1.,borde2='#8c2c18');s.modela(pi_,paso=.0145,fino=.0085,pat=lambda V,N:np.clip(-N[:,1]*1.4+.1,0,1)*(V[:,1]>.8),pat2=suma(raya(s,14,.45,.6),lambda V,N:np.clip((Qh(s,V)[:,1]-.42)*5,0,1)*(Qh(s,V)[:,2]>-.3)*.85),relc=lambda P:-.0045*np.maximum(0,np.sin(P[...,0]*62)*np.sin(P[...,1]*55)*np.sin(P[...,2]*58)));s.quijada(pi_,pat=lambda V,N:np.ones(len(V))*.7);s.ojo('#f0b828','v',ira=.5);di=T('hueso','#e8d8a8','#94783c');fila_dientes(s,di,.36,-.30,.45,1.80,10,.27,.052,HD,-1,.45);fila_dientes(s,di,.31,-.46,.50,1.66,9,.22,.046,MAND,1,.45);boca(s,ancho=.30,y=-.38,z1=1.55);s.garras2(T('hueso','#241c14','#100c08'),.085,.024,0,.040)
    pl=T('hueso','#4c3c28','#2a2014','#a08858',rel=.6);WC=lambda X:s.pesa(X,.05,(AR,EL,LE,KN));G_=[]
    for y,z in cresta_(s,.55,-1.35,20):h=.10*(1-.6*max(0,-z-.2)/1.2);[G_.append(tubo([[x,y-.02-abs(x)*.25,z],[x*1.2,y+h*(1-.4*(x!=0)),z-.05]],[.034*(1-.35*(x!=0)),.003],6,arr=(1,0,0))) for x in(0,.07,-.07)]
    s.pieza('cresta',une(*G_),pl,WC,560);s.pieza('cejas',une(*[tubo([s.P(k*.40,.60,.50),s.P(k*.52,.92,.36)],np.array([.15,.01])*s.U,7,arr=(0,0,1)) for k in(1,-1)]),pl,s.rig(HD),50)
    # cicatrices y bozal roto de cadenas
    hi=T('hierro','#6c625a','#342e2a','#a06030');P_,c,ax=s.collar_(hi,.20,.032,1.08,'collar',280,hi,9,.09);b=P_[np.argmin(P_[:,1])];s.pieza('cadena',eslabones(corta([b,b+[.05,-.14,.02],b+[.10,-.30,-.02],b+[.10,-.44,-.05]],9),.030,.009),hi,s.rig(NK),420)
    s.fin()
# ------------------------------------------------------------------ ave del terror
def f_gastor():
    s=bip('gastor','terror',.205,.03,.0,pecho=(.225,.27),grupa=(.225,.25),cuello=(.105,.085),muslo=(.145,.070,.040),brazo=(.060,.045),pata=(.060,.032,.135),curva_=.05,mano=.5);T=s.T
    lagarto(s,[(0,1.13,-.26),(0,1.10,-.42),(0,1.02,-.56)],[.16,.11,.05]);am=T('escamas','#d09a30','#8c5c18',esc=.05,rel=.9,rug=.5,metal=0,mugre=.3,borde='#c8b8a0',borde2='#b02018');s.modela(am,pat2=lambda V,N:np.clip((V[:,1]-s.J[HD][1]+.10)*9,0,1)*(Qh(s,V)[:,2]<.62),pat=lambda V,N:(V[:,1]>.8)*(V[:,1]<1.95)*1.,tris=(3000,3000));pc=T('hueso','#d8a83c','#8c5c1c','#3c2c1c',esc=.14,rel=.5,rug=.35);s.quijada(pc);s.ojo('#ffd040');P=s.P;U=s.U
    s.pieza('pico',une(tubo([P(0,.12,.62),P(0,.18,1.0),P(0,.12,1.45),P(0,-.10,1.86),P(0,-.52,2.10),P(0,-.92,2.02)],np.array([.36,.41,.36,.26,.14,.006])*U,14,plano=.68,arr=(1,0,0)) if 0 else anillos([[P(w*np.sin(h),y+hh*np.cos(h),z) for h in np.linspace(0,2*pi,20,endpoint=False)] for z,y,w,hh in((.60,.10,.30,.40),(.85,.14,.29,.45),(1.20,.12,.26,.42),(1.55,.02,.21,.36),(1.82,-.14,.15,.30),(2.00,-.40,.09,.22),(2.06,-.72,.03,.12),(2.03,-.86,.005,.02))][::-1])),pc,s.rig(HD),320)
    at=lambda p,n:np.array([0,-.8,-.6]);gr=[('#3c4048','#787c84'),('#2c3038','#5c6068'),('#50545c','#a0a4a8'),('#24262c','#484c54')];bl=[('#a8a090','#e8e0d0'),('#c0b8a8','#f4eee0'),('#8c8474','#d0c8b4'),('#787060','#bcb4a0')]
    plumas(s,lambda V,N:(V[:,1]>.88)&(V[:,1]<1.52)&~((V[:,2]>.28)&(N[:,2]>.35)),1000,(.13,.22),gr,'e',.085,.22,at,512,.08);plumas(s,lambda V,N:(V[:,1]>1.05)&(Qh(s,V)[:,1]<-.75)&((V[:,1]>1.48)|((V[:,2]>.22)&(N[:,2]>.2))),620,(.09,.16),bl,'b',.065,.28,lambda p,n:np.array([0,-1,-.15]),128,.05)
    ro=[('#6c100c','#d82818'),('#8c1810','#f04424')];s.nk['r']=2;[s.at.pon('r%d'%i,pluma(128,384,a,b,s.rg),(i)*128,128) for i,(a,b) in enumerate(ro)];s.manto(lambda V,N:(np.abs(V[:,0])<.05)&(Qh(s,V)[:,1]>.35)&(Qh(s,V)[:,2]<.45),46,(.13,.24),None,.060,.9,'r',fl=lambda p,n:np.array([0,.6,-1]))
    for k,q in((1,'L'),(-1,'R')):
        a=s.J[AR+q]*[1.15,1,1];b=s.J[EL+q];n=10;B=[a+(b-a)*t+[k*.02,0,0] for t in np.linspace(0,1.25,n)];abanico(s,'e',B,[[k*.18,-.75,-.8] for t in range(n)],np.linspace(.22,.34,n),.085,EL+q,[k,.3,0]);abanico(s,'e',[x+[k*.02,.02,.0] for x in B],[[k*.12,-.9,-.6] for t in range(n)],np.linspace(.14,.20,n),.075,EL+q,[k,.3,0])
    abanico(s,'e',[s.Qc[-3]+[x*.05,.02,0] for x in np.linspace(-1,1,11)],[[x*.55,.25-.2*abs(x),-1] for x in np.linspace(-1,1,11)],.36,.10,TB,[0,1,.2]);s.garras2(T('hueso','#241c14'),.075,.018,0,0);cu=T('cuero','#4c2c18','#26160c');hu=T('hueso','#e0d4b4','#a08c64');s.fin()
from fiera import _malla as _malla_,_caja as _caja_
from pelos import pluma
from bestias import _iris
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
