# Sastrería: prendas, armaduras, armas y peinados que se ajustan a cualquier cuerpo.
from vestidor import *;from pelos import _hex
pi=np.pi
BESTIA={'root':(1.2,1,1.2),'pelvis':(1.2,1,1.2),'spine05':(1.2,1,1.2),'spine04':(1.28,1.02,1.25),'spine03':(1.42,1.05,1.32),'spine02':(1.6,1.08,1.42),'spine01':(1.7,1.05,1.42),'breast':(1.6,1.1,1.42),'clavicle':(1.55,1.55),'shoulder01':(1.6,1.6),'upperarm':(1.12,1.85),'lowerarm':(1.2,1.75),'wrist':(1.55,1.55),'upperleg':(.74,1.38),'lowerleg':(.76,1.45),'foot':(1.4,1.4),'neck':(.55,1.6),'head':(1.05,1.05)}
ATLETA=dict(BESTIA,**{'spine01':(1.52,1.05,1.38),'spine02':(1.52,1.06,1.4),'clavicle':(1.42,1.5),'shoulder01':(1.5,1.6),'neck':(.78,1.55),'head':(1.08,1.08)})
TORSO={'torso/torso-muscle-pectoral-incr':1.,'torso/torso-muscle-dorsi-incr':1.,'torso/torso-vshape-incr':.6,'stomach/stomach-tone-incr':1.}
FUERTE={'root':(1.12,1,1.1),'pelvis':(1.12,1,1.1),'spine05':(1.1,1,1.08),'spine04':(1.15,1,1.12),'spine03':(1.26,1.02,1.18),'spine02':(1.4,1.03,1.24),'spine01':(1.46,1.02,1.26),'breast':(1.4,1.03,1.24),'clavicle':(1.4,1.35),'shoulder01':(1.42,1.42),'upperarm':(1.1,1.55),'lowerarm':(1.15,1.5),'wrist':(1.38,1.38),'upperleg':(.85,1.25),'lowerleg':(.88,1.3),'foot':(1.25,1.25),'neck':(.72,1.4),'head':(1.03,1.03)}
FLACO={'spine02':(1.08,1.02,1.05),'spine01':(1.12,1.02,1.08),'clavicle':(1.15,1.05),'upperarm':(1.1,1.),'lowerarm':(1.16,1.05),'wrist':(1.35,1.28),'foot':(1.15,1.15),'head':(1.06,1.06)}
GORDO=dict(BESTIA,**{'neck':(.7,1.6),'spine01':(1.56,1.05,1.4),'clavicle':(1.45,1.5),'root':(1.35,1,1.3),'pelvis':(1.35,1,1.3),'spine05':(1.4,1,1.4),'spine04':(1.45,1.02,1.45),'spine03':(1.5,1.05,1.4),'upperleg':(.72,1.35),'lowerleg':(.7,1.4)})
ENANO={'root':(1.35,1,1.3),'pelvis':(1.35,1,1.3),'spine05':(1.35,.95,1.3),'spine04':(1.4,.95,1.35),'spine03':(1.5,.95,1.35),'spine02':(1.62,.95,1.4),'spine01':(1.68,.95,1.42),'breast':(1.6,1,1.4),'clavicle':(1.5,1.5),'shoulder01':(1.5,1.5),'upperarm':(.92,1.75),'lowerarm':(1.0,1.8),'wrist':(1.6,1.6),'upperleg':(.5,1.35),'lowerleg':(.52,1.45),'foot':(1.4,1.4),'neck':(.5,1.6),'head':(1.4,1.4)}
MACHO=macro('male','young',{'max':1.},{'average':.5,'max':.5},.5);HOMBRE=macro('male','young',{'average':.7,'max':.3},{'average':1.},.6);SECO=macro('male','old',{'min':.4,'average':.6},{'min':.8,'average':.2},.6);PANZA=macro('male','young',{'max':.6,'average':.4},{'max':1.},.4)
def ficha(id,cuerpo,mac,alto,piel,ojos,cara_,emp={'L':[.12,.35,.93],'R':[-.12,.35,.93]},marca=0,raza='caucasian',**k):
    P[id]=dict(alto=alto,piel='skin_'+piel+'.jpg',ojos='eyes_'+ojos+'.png',macro={**mac,**{f'macrodetails/{raza}-male-young':.0}} if 0 else mac,cara=cara(cara_),bruto=cuerpo,marca=marca,empuna=emp,**k)
LARGA=[0,.7,.72];CORTA=lambda q:[.12 if q=='L' else -.12,.35,.93];ESCUDO=[-.546,-.246,.805]
class Sastre(Taller):
    def __init__(s,id):
        super().__init__(id);c=s.c;s.V=V=c.V;J=c.J;s.tb=c.t_brazo(V);s.br=np.isin(c.dom,[n_(x+q) for x in('Arm_Or_Foreleg_','Elbow_Joint_') for q in'LR']);s.tr=np.isin(c.dom,[0,1,2]);s.y=V[:,1];s.pie=J('foot.L')[1];s.rod=J('lowerleg01.L')[1];s.cin=c.cintura;s.hx=c.brazo['L'][0][0]
        a,b,e=c.pierna['L'][0][1],s.rod,s.pie;s.tp_=np.where(s.y>b,(a-s.y)/(a-b),1+(b-s.y)/(b-e))
        s.E=P[id]['alto']/1.9*(1.25 if (P[id].get('bruto') or {}).get('upperarm',(1,1))[1]>1.4 else 1);s.ms={};s.oj=J('eye.L');s.nariz=V[s.cabV][:,2].max();s.vis=np.zeros(13380,bool);colisionador(c);s.pinturas=[];s.pint0=[];s.luces=[];s.H='Head_Helm_Assembly';s.sub_={}
        s.RB={q:s._r(c.brazo[q][0],c.brazo[q][1],.35,'Arm_Or_Foreleg_'+q) for q in'LR'};s.cy=s.menton+.62*s.hh;print('cara %.3f'%s.oj[1])
    def bvh(s,hueso):
        if hueso not in s.sub_:s.sub_[hueso]=BVHTree.FromPolygons([Vector(x) for x in s.V],[list(map(int,f)) for f in s.c.F if s.c.dom[f[0]]==n_(hueso)])
        return s.sub_[hueso]
    def _marco(s,a,b):
        ax=(b-a)/np.linalg.norm(b-a);e1=np.cross(ax,[0,0,1.]);e1/=np.linalg.norm(e1);return ax,e1,np.cross(ax,e1)
    def _radios(s,a,b,t,hueso,n=24,lim=(.02,.2)):
        ax,e1,e2=s._marco(a,b);p=a+(b-a)*t;o=[]
        for x in np.linspace(0,2*pi,n,endpoint=False):
            d=np.cos(x)*e1+np.sin(x)*e2;r=s.bvh(hueso).ray_cast(Vector(p+2*d),Vector(-d));o.append(np.clip(2-r[3],*lim) if r[0] is not None else np.nan)
        o=np.array(o);o[np.isnan(o)]=np.nanmean(o) if (~np.isnan(o)).any() else lim[0]*2;return p,ax,e1,e2,o
    def _r(s,a,b,t,h):return s._radios(a,b,t,h)[4].mean()
    # telas ------------------------------------------------------
    def T(s,k,a,b=None,borde=None,**o):
        key=(k,a,b,borde,str(o))
        if key in s.ms:return s.ms[key]
        if b is None:h=_hex(a)*.66;b='#%02x%02x%02x'%tuple(int(x) for x in h)
        D=dict(lino=('sarga',.92,0,dict(esc=.05,rel=.35)),lana=('sarga',.95,0,dict(esc=.06,rel=.55)),burda=('sarga',.97,0,dict(esc=.16,rel=.6,hueco=.45)),cuero=('cuero',.6,0,dict(esc=.10,rel=.42,desgaste=.06,hueco=.6)),fieltro=('cuero',.92,0,dict(esc=.09,rel=.6,mugre=0)),hierro=('cuero',.36,1,dict(esc=.26,rel=.13,desgaste=.4,hueco=.6)),malla=('malla',.42,.9,dict(esc=.085,rel=1.)),escamas=('escamas',.36,1,dict(esc=.105,rel=1.,desgaste=.35)),madera=('pelo',.75,0,dict(esc=.3,rel=.6)),hueso=('cuero',.55,0,dict(esc=.1,rel=.4,mugre=0)),laca=('cuero',.22,.1,dict(esc=.3,rel=.06,desgaste=.12,mugre=0,hueco=.12)),pelaje=('pelo',.97,0,dict(esc=.12,rel=1.)),pelo=('pelo',.55,0,dict(esc=.07,rel=.9,desgaste=0,mugre=0)),goma=('cuero',.3,0,dict(esc=.3,rel=.05,desgaste=0,mugre=.3)))
        t,ru,me,op=D[k];op={**op,**o};s.ms[key]=s.mat('m%d'%len(s.ms),t,a,b,op.pop('rug',ru),op.pop('metal',me),borde=borde,**op);return s.ms[key]
    # ropa de tela -----------------------------------------------
    def pantalon(s,mat,hasta=None,ancho=.012,tris=520,flojo=-.05):
        c=s.c;h=s.pie+.05 if hasta is None else hasta;q=c.concha((c.pi|(c.dom==0))&(s.y>h)&(s.y<s.cin+.05),ancho,5);o=obj('pantalon',q['V'],q['F'],mat,c.cil(q['V'],q['F']));subdiv(o);v=verts(o);simula(o,np.where((v[:,1]>s.cin-.03)|(v[:,1]<max(h+.05,s.rod-.08)),1,0),22,.2,12,.3,flojo,grav=.25);s.pan=o;return s.pon(o,c.pesa,tris)
    def bombacho(s,mat,y1,ancho=.07,tris=560,rod=.6):
        """Pernera ancha independiente por pierna (hakama, calzón)."""
        c=s.c
        for q in'LR':
            a,b=c.pierna[q][0],c.pierna[q][2];L=[];th=np.linspace(0,2*pi,48,endpoint=False);m=16;k=1 if q=='L' else -1
            for t in np.linspace(0,1,m):
                yy=s.cin-.04+(y1-s.cin+.04)*t;p=a+(b-a)*np.clip((a[1]-yy)/(a[1]-b[1]),0,1);R=s._r(c.pierna[q][0],c.pierna[q][1],.45,'Leg_'+q)+.02+ancho*np.sin(min(t*1.3,1)*pi*.5);cx=p[0] if t>.2 else p[0]*(.75+t*1.25);L.append(np.stack([cx+R*np.sin(th)*(1+.05*np.sin(9*th)*t),np.full(48,yy),p[2]+R*np.cos(th)*(1+.05*np.sin(9*th+1)*t)],1))
            g=anillos(L);o=obj('pernera'+q,g[0],g[1],mat,g[2]);bordea(o,(np.arange(len(g[0]))//48>=m-1)*1.);subdiv(o)
            def w(V,q=q):
                o=np.zeros((len(V),13));t=np.clip((s.cin-V[:,1])/(s.cin-c.cadera+.1),0,1);k=np.clip((s.rod+.1-V[:,1])/.25,0,1)*rod;o[:,0]=1-t;o[:,n_('Leg_'+q)]=t*(1-k);o[:,n_('Knee_Hock_'+q)]=t*k;return o
            s.pon(o,w,tris//2)
    def botas(s,mat,suela=None,alto=.14,punta=.02,doblez=None,tris=280):
        c=s.c
        for q in'LR':
            hu='Knee_Hock_'+q;bo,su=bota(c,q,.012,punta);s.pieza('bota'+q,bo,mat,s.rig(hu),tris);s.pieza('suela'+q,su,suela or mat,s.rig(hu),80);s.pon(s.concha('canya'+q,(c.dom==n_(hu))&(s.y>s.pie-.04)&(s.y<s.pie+alto),.014,mat,8),s.rig(hu),160)
            if doblez:a,b=c.pierna[q][1],c.pierna[q][2];s.aro(a,b,np.clip((a[1]-s.pie-alto)/(a[1]-b[1]),0,1),hu,'dob'+q,doblez,.02,.018)
    def vendas(s,mat,hueso='Knee_Hock_',t0=.12,t1=.92,vueltas=9,tris=190):
        c=s.c
        for q in'LR':
            a,b=(c.pierna[q][1:] if hueso[0] in'KL' else c.brazo[q][1:]);L=[];hs=np.linspace(0,1,26,endpoint=False)
            for i in range(50):
                t=i/49;p,ax,e1,e2,R=s._radios(a,b,t0+(t1-t0)*t,hueso+q,26);L.append([p+(r+.012+.006*((t*vueltas+h)%1))*(np.cos(2*pi*h)*e1+np.sin(2*pi*h)*e2) for r,h in zip(R,hs)])
            g=anillos(L);n_g=np.cross(g[0][26]-g[0][0],g[0][1]-g[0][0])@(g[0][0]-np.mean(L[0],0));s.pieza('vendas'+hueso+q,g if n_g>0 else gira(g),mat,s.rig(hueso+q),tris)
    def tunica(s,mat,manga=.4,off=.016,y0=None,y1=None,tris=760,arruga=-.11,borde=.06,escote=0,cuadros=24,abierta=None,fin=1):
        c=s.c;V=s.V;y0=s.cin-.09 if y0 is None else y0;y1=c.cuello+.01 if y1 is None else y1;sel=(s.tr&(s.y>y0)&(s.y<y1))|(s.br&(s.tb<manga))
        if escote:sel&=~((V[:,2]>0)&(s.y>y1-escote+np.abs(V[:,0])*1.1))
        if abierta:sel&=~((V[:,2]>0)&(np.abs(V[:,0])<abierta(V[:,1]))&s.tr)
        q=c.concha(sel,off,8);o=obj('tunica%d'%len(s.pr),q['V'],q['F'],mat,c.cil(q['V'],q['F']));subdiv(o);v=verts(o);t=c.t_brazo(v);man=(np.abs(v[:,0])>s.hx*.92)&(t>0);puño=np.clip((t-manga+.1)/.05,0,1)*(1 if manga>1.2 else 0)
        if arruga:simula(o,np.where(man,np.clip(np.clip(1-t*3,0,1)+puño,0,1),1),cuadros,.3,8,.2,arruga)
        v=verts(o);t=c.t_brazo(v);bordea(o,((np.abs(v[:,0])>s.hx*.92)&(t>manga-borde)).astype(float));
        if fin:subdiv(o,fin)
        s.tun=o;return s.pon(o,c.pesa,tris)
    def coraza(s,mat,off=.03,manga=0,y0=None,y1=None,suave=14,fin=2,tris=800,laminas=0,esc=1.1,ancho=.95,escote=0,peso=None):
        c=s.c;y0=s.cin-.02 if y0 is None else y0;y1=c.cuello-.02 if y1 is None else y1;sel=(s.tr&(s.y>y0)&(s.y<y1)&((np.abs(s.V[:,0])<s.hx*ancho) if not manga else True))|((s.br&(s.tb<manga)) if manga else False)
        if escote:sel&=~((s.V[:,2]>0)&(s.y>y1-escote+np.abs(s.V[:,0])*.9))
        o=s.concha('coraza%d'%len(s.pr),sel,off,mat,suave,2 if laminas else 1,fin=fin)
        if laminas:
            v=verts(o);n=v-np.stack([v[:,0]*.0,v[:,1],np.zeros(len(v))],1);n/=np.linalg.norm(n,axis=1,keepdims=True);f=((v[:,1]-y0)/laminas)%1;v=v+n*(.014*(1-f))[:,None];o.data.vertices.foreach_set('co',b2(v).ravel());bordea(o,(f<.16)*1.);o.data.update()
        s.cor=o;s.bc=None;return s.pon(o,peso or c.pesa,tris,esc)
    def sup(s,o=None):
        o=o or getattr(s,'cor',None) or s.tun;return BVHTree.FromPolygons([Vector(x) for x in verts(o)],[list(p.vertices) for p in o.data.polygons])
    def faldon(s,mat,y1,vuelo=.12,pliegues=13,amp=.018,off=.03,rasga=0,rod=.4,tris=620,seed=3,y0=None,angs=(0,2*pi),sobre=(),sim=True,franja=2,flex=.5,peso=None,n=120,m=24):
        c=s.c;y0=s.cin+.02 if y0 is None else y0
        for x in sobre:choca(x,.005)
        g=falda(c,y0,y1,vuelo,pliegues,amp,off,n,m,seed,rasga=rasga,angs=angs);nn=n if angs[1]-angs[0]>6.2 else n+1;o=obj('faldon%d'%len(s.pr),g[0],g[1],mat,g[2]);v=verts(o)
        if sim:simula(o,np.clip((v[:,1]-(y0-.05))/.03,0,1),34,.35,14,flex,0)
        v=verts(o);bordea(o,(np.arange(len(v))//nn>=m-franja)*1.);subdiv(o);s.fal=o;return s.pon(o,peso or (lambda V:pesa_falda(c,V,y0,rod)),tris)
    def tiras(s,mat,met=None,n=18,largo=.25,ancho=.024,tris=460,angs=None,off=.011,sobre=None):
        c=s.c;bf=s.sup(sobre or s.fal);G1=[];G2=[];y0=s.cin+.02;H_=np.linspace(0,2*pi,n,endpoint=False)+.17 if angs is None else np.linspace(*angs,n)
        for h in H_:
            L=[];ys=np.linspace(y0,y0-largo,8);u=np.array([np.sin(h),0,np.cos(h)])
            for yy in ys:r=bf.ray_cast(Vector(2*u+[0,yy,0]),Vector(-u));L.append(2-r[3] if r[0] is not None else c.radio(yy,h)+.03)
            L=np.maximum.accumulate(np.array(L))+off;Pp=[a*u+[0,yy,0] for a,yy in zip(L,ys)];G1.append(tubo(Pp,[ancho]*7+[ancho*.5],8,plano=.18,arr=u));e=np.array(Pp[-1]);G2.append(bola(e+[0,.03,0],[ancho*.55]*3,8,5))
        s.pieza('tiras%d'%len(s.pr),une(*G1),mat,lambda V:pesa_falda(c,V,s.cin),tris)
        if met:s.pieza('tachas%d'%len(s.pr),une(*G2),met,lambda V:pesa_falda(c,V,s.cin),180,.7)
    def cinto(s,mat,met=None,alto=.06,off=.036,hebilla='placa',y=None):
        y=s.cin+.015 if y is None else y;s.pieza('cinto%d'%len(s.pr),cinturon(s.c,y,alto,.011,off),mat,s.rig('Pelvis_Chassis'),240);z=s.c.radio(y,0)+off+.013;r=alto*.75
        if met and hebilla=='placa':s.pieza('heb',une(bola([0,y,z],[r,r,.014],20,8),tubo([[r*np.cos(a),y+r*np.sin(a),z] for a in np.linspace(0,2*pi,22,endpoint=False)],.0065,6,True,arr=(0,0,1))),met,s.rig('Pelvis_Chassis'),220)
        elif met:s.pieza('heb',une(tubo([[r*np.sign(np.cos(x))*abs(np.cos(x))**.5,y+r*np.sign(np.sin(x))*abs(np.sin(x))**.5,z+.003] for x in np.linspace(0,2*pi,20,endpoint=False)],.0075,8,True,arr=(0,0,1)),tubo([[-r,y,z+.006],[0,y,z+.011],[r,y,z+.006]],.006,6)),met,s.rig('Pelvis_Chassis'),200)
        return y,off
    def cuelga(s,h,dy=-.05,e=.07):r=s.c.radio(s.cin,h)+e;return np.array([r*np.sin(h),s.cin+dy,r*np.cos(h)])
    def capa(s,mat,y1,ancho=None,rasga=.1,off=.045,pliegues=5,amp=.025,tris=560,sobre=()):
        for x in sobre:choca(x,.005)
        g=capa(s.c,s.c.hombro,y1,ancho or s.hx*2.2,pliegues,amp,80,38,off,2,rasga);o=obj('capa',g[0],g[1],mat,g[2]);f=np.arange(len(g[0]))//80;simula(o,(f<=1)*1.,40,.3,14,.5,0);bordea(o,(f>=36)*1.);subdiv(o)
        def w(V):
            o=np.zeros((len(V),13));t=np.clip((s.cin-V[:,1])/.7,0,1)*.75;o[:,1]=1-t;o[:,0]=t;return o
        s.cap=o;return s.pon(o,w,tris)
    def tahali(s,mat,lado=1,ancho=.026,sup=None,tris=240):
        """Correa en bandolera: de una cadera al hombro contrario, por encima del trapecio."""
        bt=sup or s.sup();c=s.c;A=np.array([lado*s.hx*.52,c.hombro+.06,0]);B=np.array([-lado*s.hx*.95,s.cin+.05,0]);C=(A+B)/2;a=(A-B)/np.linalg.norm(A-B);b=np.array([0,0,1.]);L=[];NN=[]
        for h in np.linspace(0,2*pi,72,endpoint=False):
            u=np.cos(h)*a+np.sin(h)*b;r=bt.ray_cast(Vector(C+3*u),Vector(-u));L.append(3-r[3] if r[0] is not None else np.nan);NN.append(u)
        L=np.array(L);ok=~np.isnan(L);L=np.interp(np.arange(72),np.where(ok)[0],L[ok],period=72);NN=np.array(NN)
        for _ in range(4):L=np.maximum(L,.5*L+.25*(np.roll(L,1)+np.roll(L,-1)))
        P_=C+NN*(L+.010)[:,None];return s.pieza('tahali%d'%len(s.pr),correa(P_,NN,ancho,.006),mat,c.pesa,tris)
    # armadura de brazos y piernas -------------------------------
    def aro(s,a,b,t,hueso,nom,mat,gr=.012,r=.0065,tris=100):
        p,ax,e1,e2,R=s._radios(a,b,t,hueso);s.pieza(nom+'%d'%len(s.pr),tubo([p+(x+gr)*(np.cos(h)*e1+np.sin(h)*e2) for x,h in zip(R,np.linspace(0,2*pi,24,endpoint=False))],r,6,True,arr=ax),mat,s.rig(hueso),tris)
    def brazales(s,mat,met=None,t0=1.36,t1=1.9,off=.008,lados='LR',tris=220,**k):
        for q in lados:
            h='Elbow_Joint_'+q;s.pon(s.concha('brazal'+q,(s.c.dom==n_(h))&(s.tb>t0)&(s.tb<t1),off,mat,5),s.rig(h),tris)
            if met:
                for t in(t0-.96+.06,t1-1.03):s.aro(s.c.brazo[q][1],s.c.brazo[q][2],t,h,'ab'+q,met,off+.004)
    def grebas(s,mat,met=None,off=.013,tris=260):
        for q in'LR':
            h='Knee_Hock_'+q;s.pon(s.concha('greba'+q,(s.c.dom==n_(h))&(s.y>s.pie+.05)&(s.y<s.rod-.03),off,mat,5),s.rig(h),tris)
            if met:
                for t in(.16,.80):s.aro(s.c.pierna[q][1],s.c.pierna[q][2],t,h,'ag'+q,met,off+.005)
    def hombreras(s,mat,met=None,n=3,lados='LR',k=1.,tris=420):
        for q in lados:
            sg=1 if q=='L' else -1;a,b=s.c.brazo[q][0],s.c.brazo[q][1];ax=(b-a)/np.linalg.norm(b-a);up=np.array([sg*.55,.83,0]);up-=ax*(up@ax);up/=np.linalg.norm(up);la=np.cross(ax,up);gs=[];rb=[];R0=(s.RB[q]+.028)*k;hs=np.linspace(-1.75,1.75,24);st=R0*.62
            for j in range(n):
                L=[]
                for u in np.linspace(0,1,8):ce=a+ax*(st*(j-1)+st*1.35*u);R=R0*(1-.05*j+.12*np.sin(u*pi*.6)+.08*u);L.append([ce+R*(np.cos(f)*up+np.sin(f)*la) for f in hs])
                gs.append(anillos(L,False));rb.append(tubo(L[-1],.006,6,arr=ax))
            L=[]
            for u in np.linspace(.05,1,7):L.append([a-ax*st*.95-ax*st*.6*np.cos(u*1.57)+R0*np.sin(u*1.57)*(np.cos(f)*up+np.sin(f)*la) for f in hs])
            gs.append(anillos(L,False));s.pieza('hombrera'+q,gira(une(*gs)),mat,s.rig('Arm_Or_Foreleg_'+q),tris)
            if met:s.pieza('hombrera_o'+q,une(*rb),met,s.rig('Arm_Or_Foreleg_'+q),180)
    # cabeza -----------------------------------------------------
    def domo(s,f,h,k=1.,cy=None,hol=.016,alza=0,fr=0):
        cy=s.cy if cy is None else cy;ce=np.array([0,cy,(s.zf+s.zb)/2]);rx,rz=s.rx+hol,(s.zf-s.zb)/2+hol;hy=s.coro-cy+hol+.008;return ce+np.array([rx*k*np.cos(f)*np.sin(h),hy*k*np.sin(max(f,0))**.92,(rz*k+fr*max(0,np.cos(h))**4)*np.cos(f)*np.cos(h)])+[0,alza*np.cos(f)*max(0,np.cos(h))**6,0]
    def casquete(s,mat,cy=None,hol=.016,alza=0,tris=460,nom='casco'):
        return s.pieza(nom,anillos([[s.domo(f,h,1,cy,hol,alza) for h in np.linspace(0,2*pi,48,endpoint=False)] for f in np.linspace(1.5,0,14)]),mat,s.rig(s.H),tris)
    def banda(s,mat,cy=None,hol=.018,r=.0125,alza=0,tris=260,plano=.6):
        hs=np.linspace(0,2*pi,48,endpoint=False);return s.pieza('banda%d'%len(s.pr),correa([s.domo(0,h,1,cy,hol,alza) for h in hs],[[np.sin(h),0,np.cos(h)] for h in hs],r,r*plano),mat,s.rig(s.H),tris)
    def yelmo(s,mat,y0,abre=None,hol=.02,cierra=.0,plano=0,tris=900,frente=None,gros=.005,nom='yelmo',atras=0):
        """Yelmo cerrado hasta y0; abre(x,y relativa al ojo,z) dice qué material se queda."""
        fr=(s.nariz-s.zf+.012 if frente is None else frente);hs=np.linspace(0,2*pi,120,endpoint=False);L=[];ce=np.array([0,s.cy,(s.zf+s.zb)/2]);rx,rz=s.rx+hol,(s.zf-s.zb)/2+hol;hy=s.coro-s.cy+hol+.006
        if plano:  # tapa del yelmo plano: anillos desde el centro hasta el borde
            r1=min(1,np.cos(1.52)+plano*np.sin(1.52)*.9)
            for q in(.02,.25,.5,.75,.92):L.append([ce+[rx*q*r1*np.sin(h),hy*(1.004-.004*q),(rz+fr*max(0,np.cos(h))**4*q*r1)*q*r1*np.cos(h)] for h in hs])
        for f in np.linspace(1.52,0,16)[:-1]:
            cf=np.cos(f) if not plano else min(1,np.cos(f)*1.0+plano*np.sin(f)*.9*(np.cos(f)>.05 or 1));yy=hy*(np.sin(f)**.92 if not plano else np.sin(f)**(.35))
            L.append([ce+[rx*cf*np.sin(h),yy,(rz+fr*max(0,np.cos(h))**4*cf)*cf*np.cos(h)] for h in hs])
        for t in np.linspace(0,1,34):
            k=1-cierra*t;L.append([[rx*k*np.sin(h),s.cy+(y0-s.cy)*t-atras*t*max(0,-np.cos(h)),ce[2]+(rz*(1-cierra*.4*t)+fr*max(0,np.cos(h))**4)*np.cos(h)] for h in hs])
        g=anillos(L)
        if abre:
            Fk=[i for i,f in enumerate(g[1]) if abre(*(g[0][f].mean(0)-[0,s.oj[1],0]))];g=(g[0],[g[1][i] for i in Fk],[g[2][i] for i in Fk]);us=np.unique(np.concatenate(g[1]));mp=-np.ones(len(g[0]),int);mp[us]=np.arange(len(us));g=(g[0][us],[list(mp[f]) for f in g[1]],g[2])
        v=np.array(g[0]);ed={}
        for f in g[1]:
            for k_ in range(len(f)):e_=tuple(sorted((f[k_],f[(k_+1)%len(f)])));ed[e_]=ed.get(e_,0)+1
        vb={}
        for (a_,b_),k_ in ed.items():
            if k_==1 and v[a_,1]>y0+.004 and v[b_,1]>y0+.004 and a_!=b_:vb.setdefault(a_,[]).append(b_);vb.setdefault(b_,[]).append(a_)
        for _ in range(7):
            w=v.copy()
            for i_,q_ in vb.items():
                if len(q_)>=2:w[i_]=.4*v[i_]+.6*v[q_].mean(0)
            v=w
        g=(v,g[1],g[2]);o=obj(nom,g[0],g[1],mat,g[2]);modif(o,'SOLIDIFY',thickness=gros,offset=-1);aplica(o);s.yel=(ce,rx,rz,fr);return s.pon(o,s.rig(s.H),tris)
    def capucha(s,mat,quita,off=.012,hasta=None,suave=9,tris=520,sim=0,peso=None):
        c=s.c;V=s.V;hasta=s.menton-.05 if hasta is None else hasta;sel=(s.cabV|(c.dom==2)|(c.dom==1))&(s.y>hasta)&(np.abs(V[:,0])<s.rx*1.9);r=V-[0,s.oj[1],0];sel&=~np.array([quita(*p) for p in r]);d=V-s.cc;sel&=(np.einsum('ij,ij->i',c.N,d)>-.02)
        q=c.concha(sel,off,suave,fin=1);o=obj('capucha',q['V'],q['F'],mat,c.cil(q['V'],q['F']));subdiv(o,2);return s.pon(o,peso or c.pesa,tris)
    def cresta(s,tono,alto=.13,cy=None,trans=False,n=64,hol=.02,base=None,ancho=.075,desde=.25,hasta=2.75):
        """Penacho de crin; trans = de oreja a oreja."""
        for i in range(2):s.at.pon('cr%d'%i,mechon(128,256,_hex(tono[0]),_hex(tono[1]),130,s.rg,.10,2.5,1.0),768+i*128,512)
        w=np.zeros(13);w[3]=1;L=[]
        for j in range(n):
            f=desde+(hasta-desde)*j/(n-1);a=1.5708 if trans else 0;h=(0 if f<pi/2 else pi)+a;p=s.domo(min(f,pi-f),h,1.02,cy,hol);u=np.array([np.sin(h),0,np.cos(h)])*np.cos(min(f,pi-f))+np.array([0,np.sin(min(f,pi-f)),0]);u/=np.linalg.norm(u);L.append(p+u*.012);t=np.array([0,0,1.]) if trans else np.array([1.,0,0]);A=alto*(.75+.25*np.sin(pi*j/(n-1)))
            for k in range(3):
                d=u+t*(k-1)*.16+s.rg.normal(0,.05,3);d/=np.linalg.norm(d);e=np.cross(d,t);s.ca.carta([p+d*A*x+t*(k-1)*.008 for x in(0,.5,1)],e+t*s.rg.uniform(-.8,.8),ancho,'cr%d'%s.rg.integers(2),w,Nf=u+np.array([0,.3,.6]))
        if base:s.pieza('basecr',tubo(L,.012,8,arr=(1,0,0) if not trans else (0,0,1)),base,s.rig(s.H),120)
    # pelo -------------------------------------------------------
    def tonos(s,raiz,punta,n=60,pre='m',x0=0,k=4,ralo=.35,onda=6,y=0):
        if pre=='m':s.raiz=_hex(raiz)*.75+_hex(punta)*.2
        for i in range(k):s.at.pon(pre+'%d'%i,mechon(128,384,_hex(raiz),_hex(punta),n,s.rg,ralo,onda),(x0+i)*128,y)
        s.nk={**getattr(s,'nk',{}),pre:k}
    def _m(s,p):return p+'%d'%s.rg.integers(s.nk[p])
    def cuero_pelo(s,f,k=.8):
        col='#%02x%02x%02x'%tuple(int(x) for x in s.raiz);s.pint0.append((lambda Q:np.array([f((q[1]-s.menton)/s.hh,q[0]/s.rx,(q[2]-s.cc[2])/(s.zf-s.cc[2])) for q in Q])*k,col))
    def barba(s,L=(.1,.17),n=120,an=.045,big=1,pre='m',bigote=True,onda=0.):
        s.cuero_pelo(lambda u,x,z:float(-.1<u<.25 and z>-.15 and (u<.17 or abs(x)>.46)),.55)
        V=s.V;rg=s.rg;mj=np.zeros(13);mj[4]=1;k=s.hh/.24
        for i in s.raices(lambda u,x,z,N:(u<.30 and z>-.1 and (u<.2 or abs(x)>.42) and u>-.05),n):x=V[i,0]/s.rx;s.tira(i,rg.uniform(*L)*(1.25-.7*abs(x)),[-x*.25,-1,.25],an*k,s._m(pre),w=mj,fuera=.5,onda=onda)
        if bigote:
            for i in s.raices(lambda u,x,z,N:(.215<u<.29 and abs(x)<.42 and z>.6),26):x=V[i,0]/s.rx;s.tira(i,.075*k*big,[np.sign(x)*1.1,-.6,.15],.03*k,s._m(pre),4,.9,.35)
    def melena(s,L=(.2,.3),n=140,an=.05,arriba=.9,frente=.45,pre='m',caida=.5,fuera=.25,onda=0.,copa=0,atras=-.12,cae=.012,zc=.62):
        s.cuero_pelo(lambda u,x,z:float((u>.80-.4*max(0,zc-.62) and z<zc+.04 and copa>0) or (u>.35 and z<-.25) or (u>.55 and z<.3 and abs(x)>.7)),.88)
        V=s.V;rg=s.rg;k=s.hh/.24
        for i in s.raices(lambda u,x,z,N:(.2<u<arriba and z<-.02 and (abs(x)>.5 or z<-.45)),n):x=V[i,0]/s.rx;s.tira(i,rg.uniform(*L),[x*.2,-1,atras],an*k,s._m(pre),6,caida,fuera,onda=onda,cae=cae)
        for i in s.raices(lambda u,x,z,N:(.5<u<arriba and -.4<z<frente and abs(x)>.65),n//3):x=np.sign(V[i,0]);s.tira(i,rg.uniform(L[0]*.6,L[0]),[x*.15,-.8,-.6],an*.8*k,s._m(pre),5,.4,.2,onda=onda,cae=cae)
        if copa:
            for i in s.raices(lambda u,x,z,N:(u>.80-.4*max(0,zc-.62) and z<zc),copa):x=V[i,0]/s.rx;zz=(V[i,2]-s.cc[2])/(s.zf-s.cc[2]);s.tira(i,rg.uniform(L[0]*.6,L[0]*1.),[x*1.2,.05,-1+.3*zz],an*k,s._m(pre),6,.75,.35,onda=onda,cae=cae)
    def peluca(s,nom,a,b):
        s.at.pon('pel',tinte(Image.open(AS+'textures/hair_'+nom+'.png'),a,b).resize((384,384),Image.LANCZOS),512,384);e=s.h.proxy('hair_'+nom);s.ca.malla(e['V'],e['F'],e['FU'],e['UV'],pesos(e['W']),'pel')
    def pelambre(s,sel,n=300,L=(.08,.14),tono=('#33261a','#94795a'),off=.036,baja=.55,pre='p',an=.06,y=384):
        c=s.c;V=s.V
        if pre not in getattr(s,'nk',{}):s.tonos(*tono,95,pre,0,4,.6,7,y)
        I=np.where(sel)[0];s.rg.shuffle(I)
        for i in I[:n]:
            p=V[i]+c.N[i]*off;d=np.array([V[i,0]*2.2/max(1,s.hx*4),-baja,V[i,2]*2.])+c.N[i]*.55;d/=np.linalg.norm(d);l=s.rg.uniform(*L);s.ca.carta(np.array([p,p+d*l*.5,p+d*l*.92+[0,-.02,0]]),np.cross(d,c.N[i])+s.rg.normal(0,.35,3),[an*.85,an,an*.8],s._m(pre),c.P[i],p-c.N[i]*.12)
    def hombros(s,baja=.12):
        c=s.c;V=s.V;return np.isin(c.dom,[1,2,5,7])&(s.y>c.hombro-baja)&(np.abs(V[:,0])<s.hx*1.32)&((c.N[:,1]>.05)|(V[:,2]<.02))&(s.y<c.cuello+.02)&~((V[:,2]>.06)&(np.abs(V[:,0])<.1))
    # armas ------------------------------------------------------
    def eje(s,q,v=None):
        d=s.dir[q](v if v is not None else s.p['empuna'][q]);d=d/np.linalg.norm(d);f=s.dir[q]([0,-.93,.35]);f=f-d*(f@d);f/=np.linalg.norm(f);return s.puno[q],d,f,np.cross(d,f)
    def el(s,q):return s.rig('Elbow_Joint_'+q)
    def asta(s,q,mat,a,b,r=.014,tris=130):
        p,d,f,l=s.eje(q);return s.pieza('asta%d'%len(s.pr),tubo([p+d*t for t in np.linspace(a,b,14)],r,8,arr=f),mat,s.el(q),tris)
    def loft(s,q,secs,mat,tris=160,nom='loft',liso=True):
        """secs: (t a lo largo, ancho f, grueso l, centro f)"""
        p,d,f,l=s.eje(q);L=[]
        for t,w,g,*e in secs:e=e[0] if e else 0;L.append([p+d*t+f*(w*x+e)+l*(g*yv) for x,yv in((1,0),(.5,.6),(0,1),(-.5,.6),(-1,0),(-.5,-.6),(0,-1),(.5,-.6))])
        g=anillos(L);vv=g[0];ce=np.mean(L[0],0);n=np.cross(vv[8]-vv[0],vv[1]-vv[0]);g=g if n@(vv[0]-ce)>0 else gira(g);return s.pieza(nom+'%d'%len(s.pr),g,mat,s.el(q),tris,liso=liso)
    def bloque(s,q,c0,ej,w1,w2,L1,mat,tris=140,nom='bloque',bisel=.12):
        """Prisma biselado centrado en c0 a lo largo de ej."""
        ej=ej/np.linalg.norm(ej);p,d,f,l=s.eje(q);u=l if abs(ej@l)<.7 else d;u=u-ej*(u@ej);u/=np.linalg.norm(u);v=np.cross(ej,u);sq=[(1,.0),(1,.8),(.8,1),(0,1),(-.8,1),(-1,.8),(-1,0),(-1,-.8),(-.8,-1),(0,-1),(.8,-1),(1,-.8)];L=[]
        for t,k in((-.5,.02),(-.5,1-bisel),(-.5+bisel*.5,1),(-.2,1),(.2,1),(.5-bisel*.5,1),(.5,1-bisel),(.5,.02)):L.append([c0+ej*t*L1+u*w1*a*k+v*w2*b*k for a,b in sq])
        return s.pieza(nom+'%d'%len(s.pr),anillos(L),mat,s.el(q) if isinstance(q,str) else q,tris,liso=False)
    def espada(s,q,L,w,mat,guarda,puño,g=.008,an=.11,pomo=.022,curva=0,tris=200,ancha=.6):
        p,d,f,l=s.eje(q);k=s.E;s.loft(q,[(.09*k,w,g),(.12*k,w,g)]+[(.12*k+(L-.12*k)*t,w*(1-(1-ancha)*t),g*(1-.4*t),curva*t*t) for t in(.2,.4,.6,.8,.93)]+[(L,.001,.001,curva*1.05)],mat,tris,'hoja');s.pieza('guarda'+q,une(tubo([p+d*.085*k+f*x*an*k+d*abs(x)**2*.015 for x in np.linspace(-1,1,9)],.011*k,8,arr=d),bola(p-d*.13*k,[pomo*k]*3,12,8)),guarda,s.el(q),190);s.pieza('puno'+q,tubo([p+d*k*t for t in np.linspace(-.12,.085,8)],.015*k,8,arr=f),puño,s.el(q),60)
    def redondo(s,mat,met,R=.34,emblema=None,q='L',tris=480):
        d=s.dir[q](ESCUDO);nr=s.dir[q]([.75,.34,.6]);nr-=d*(nr@d);nr/=np.linalg.norm(nr);fo=np.cross(nr,d);ce=s.puno[q]*.72+s.c.brazo[q][1]*.28+nr*(s.RB[q]*.55+.035);hs=np.linspace(0,2*pi,120,endpoint=False);cp=lambda r,h,z=0:ce+nr*(z+.055*(1-(r/R)**2))+r*(np.cos(h)*d+np.sin(h)*fo)
        def dis(z):v,f,_=anillos([[cp(r,h,z) for h in hs] for r in np.linspace(.004,R,44)]);return v,f,[[[(v[i]-ce)@d,(v[i]-ce)@fo] for i in t] for t in f]
        o=s.pieza('escudo',une(dis(0),dis(-.012)),mat,s.el(q),tris,1.15);s.esc=(ce,nr,d,fo,cp,R);vv_=s.c.brazo[q][1]-s.puno[q];vv_-=nr*(vv_@nr);vv_/=np.linalg.norm(vv_);hh_=np.cross(vv_,nr)
        if emblema:v=verts(o);bordea(o,emblema((v-ce)@hh_/R,(v-ce)@vv_/R))
        s.pieza('escudo_o',tubo([cp(R,h,-.006) for h in hs[::2]],.0125,8,True,arr=nr),met,s.el(q),300,.8);return o
    def umbo(s,met,r=.07):
        ce,nr,d,fo,cp,R=s.esc;b=bola([0,0,0],[r]*3,18,9);s.pieza('umbo',(np.array([cp(0,0,-.01)+a*d+b_*fo+max(0,z)*.8*nr for a,b_,z in b[0]]),b[1],b[2]),met,s.el('L'),130)
    def craneo(s,p,r,mat,W,arr=(0,1,0),fr=(0,0,1),tris=200):
        u=np.array(arr,float);u/=np.linalg.norm(u);z=np.array(fr,float);z-=u*(z@u);z/=np.linalg.norm(z);x=np.cross(u,z);g=bola([0,0,0],[1,1,1],28,18);v=g[0].copy();v[:,0]*=.80;lo=v[:,1]<-.2;v[lo,0]*=np.interp(v[lo,1],[-1,-.2],[.62,1]);v[:,1]=np.where(lo,v[:,1]*1.15,v[:,1]);v[:,2]*=1.05
        for a,b,c_,w,h in((.34,-.02,1,.20,.55),(-.34,-.02,1,.20,.55),(0,-.38,1,.11,.30)):
            k=np.exp(-(((v[:,0]-a)/w)**2+((v[:,1]-b)/w)**2)**1.5)*(v[:,2]>0);v[:,2]-=k*h
        k=(np.abs(v[:,1]+.78)<.12)&(v[:,2]>.2);v[k,2]-=.10*(np.sin(v[k,0]*38)>0)
        return s.pieza('craneo%d'%len(s.pr),(np.asarray(p)+r*(v[:,[0]]*x+v[:,[1]]*u+v[:,[2]]*z),g[1],g[2]),mat,W,tris,1.2)
    def luz(s,g,hueso,color,fuerza=.55):
        V_=[];N_=[];I=[]
        for q in g[1]:
            P_=np.asarray(g[0])[q];nn=np.cross(P_[1]-P_[0],P_[2]-P_[0]);nn=nn/(np.linalg.norm(nn)+1e-12);b_=len(V_);V_+=list(P_);N_+=[nn]*len(q);I+=[[b_,b_+k,b_+k+1] for k in range(1,len(q)-1)]
        V_=np.array(V_);N_=np.array(N_);I=np.array(I);ar=np.linalg.norm(np.cross(V_[I[:,1]]-V_[I[:,0]],V_[I[:,2]]-V_[I[:,0]]),axis=1);I=I[ar>1e-9];w=np.zeros((len(V_),13));w[:,n_(hueso)]=1;j,w=cuatro(w);s.luces.append((dict(V=V_,N=N_,UV=np.zeros((len(V_),2)),J=j,W=w,I=I),color,fuerza))
    def farol(s,q,met,color='#ffc060',k=1.):
        p,d,f,l=s.eje(q);r=.055*k*s.E;h=.17*k*s.E;c0=p+[0,-.10*s.E-h/2,0];rin=lambda y,r_:[c0+[r_*np.sin(a),y,r_*np.cos(a)] for a in np.linspace(0,2*pi,12,endpoint=False)];G_=[tubo([c0+[r*np.sin(a),-h/2,r*np.cos(a)],c0+[r*np.sin(a),h/2,r*np.cos(a)]],.005,5,arr=(1,0,0)) for a in np.linspace(0,2*pi,6,endpoint=False)]+[anillos([rin(h/2+.045,.004),rin(h/2+.04,.02),rin(h/2+.005,r*1.25),rin(h/2-.008,r*1.25)]),anillos([rin(-h/2+.008,r*1.15),rin(-h/2-.018,r*1.15),rin(-h/2-.02,.004)]),tubo([p+[0,-.10*s.E+.04,0],p+[.0,-.03,.0],p],.004,5,arr=(1,0,0))];s.pieza('farol',une(*G_),met,s.el(q),330);s.luz(bola(c0,[r*.62,h*.34,r*.62],8,6),'Elbow_Joint_'+q,color)
    def cristal(s,ps,hueso,color,fuerza=.4):
        """ps: (base, dirección, largo, radio)"""
        G_=[]
        for p,d,L,r in ps:
            d=np.array(d,float);d/=np.linalg.norm(d);u=np.cross(d,[.3,.1,.9]);u/=np.linalg.norm(u);v=np.cross(d,u);R=lambda t,k:[np.array(p)+d*t*L+r*k*(np.cos(a)*u+np.sin(a)*v) for a in np.linspace(0,2*pi,6,endpoint=False)];g=anillos([R(0,.8),R(.65,1),R(1,.02)]);n=np.cross(g[0][6]-g[0][0],g[0][1]-g[0][0]);G_.append(g if n@(g[0][0]-np.mean(R(0,.8),0))>0 else gira(g))
        s.luz(une(*G_),hueso,color,fuerza)
    def fin(s,color=(.93,.82,.75,1),mezcla=0.,arr=.6,tris=3400,brillo=.12,S=1024,cabeza=2.1,tapado=False):
        v=np.zeros(19158,bool);v[:13380]=s.vis;s.piel(v,tris,color if len(color)!=7 else srgb(color),mezcla,arr,(s.pint0+s.pinturas) or None,cabeza);s.acaba(S);ex=[];s.tapado=tapado
        if s.luces:
            # todas las luces comparten un material: una paleta pequeña de color y otra de emisión
            K=sorted({x[1:] for x in s.luces});n=len(K);p1=np.zeros((4,4*n,3),'u1');p2=p1.copy()
            for i,(c_,f_) in enumerate(K):h=_hex(c_);p1[:,4*i:4*i+4]=h;p2[:,4*i:4*i+4]=np.clip(h*min(1,f_*1.15),0,255)
            for g_,c_,f_ in s.luces:g_['UV'][:]=[(K.index((c_,f_))+.5)/n,.5]
            P=lambda a:(lambda b:(Image.fromarray(a).save(b,'PNG'),('image/png',b.getvalue()))[1])(io.BytesIO());s.mas=[P(p1),P(p2)];ex=[(s.junta([x[0] for x in s.luces]),dict(name=s.id+'_brillo',pbrMetallicRoughness=dict(baseColorTexture={'index':7},metallicFactor=0,roughnessFactor=.35),emissiveTexture={'index':8},emissiveFactor=[1,1,1]))]
        s.glb('n_'+s.id+'.glb',brillo,ex)
    def ve(s,cabeza=True,cuello=True,brazos=None,torso=None,piernas=None,cy=None):
        c=s.c
        if cabeza:s.vis|=s.cabV&~(s.y>(cy if cy is not None else 9)+.06)
        if cuello:s.vis|=((c.dom==2)&(s.y>c.cuello-.12))|((c.dom==1)&(s.y>c.cuello-.09)&(np.abs(s.V[:,0])<.16))
        if brazos:s.vis|=s.br&(s.tb>brazos[0])&(s.tb<brazos[1])
        if torso:s.vis|=(s.tr|(s.br&(s.tb<.3)))&(s.y>torso[0])&(s.y<torso[1])
        if piernas:s.vis|=c.pi&(s.y>piernas[0])&(s.y<piernas[1])
def _farol(s,q,met,color='#ffc060',k=1.):
    p=s.puno[q];e=s.E;r=.055*k*e;h=.17*k*e;M=rot(np.array([0,-1.,0]),s.dir[q]([0,-1,0]));c0=np.array([0,-.10*e-h/2,0]);rin=lambda y,r_:[c0+[r_*np.sin(a),y,r_*np.cos(a)] for a in np.linspace(0,2*pi,12,endpoint=False)];z=lambda g:(np.asarray(g[0])@M.T+p,g[1],g[2])
    G_=[tubo([c0+[r*np.sin(a),-h/2,r*np.cos(a)],c0+[r*np.sin(a),h/2,r*np.cos(a)]],.005,5,arr=(1,0,0)) for a in np.linspace(0,2*pi,6,endpoint=False)]+[anillos([rin(h/2+.045,.004),rin(h/2+.04,.02),rin(h/2+.005,r*1.25),rin(h/2-.008,r*1.25)]),anillos([rin(-h/2+.008,r*1.15),rin(-h/2-.018,r*1.15),rin(-h/2-.02,.004)]),tubo([c0+[0,h/2+.03,0],[0,-.03,0],[0,.01,0]],.004,5,arr=(1,0,0))]
    s.pieza('farol',z(une(*G_)),met,s.el(q),330);s.luz(z(bola(c0,[r*.62,h*.34,r*.62],8,6)),'Elbow_Joint_'+q,color)
Sastre.farol=_farol
def _ala(s,mat,cy=None,a=1.02,b=1.5,cae=.03,alza=0,tris=300,hol=.016,sube=0,angs=None,gros=.006,nom='ala'):
    """Ala de sombrero o visera."""
    hs=np.linspace(0,2*pi,56,endpoint=False) if angs is None else np.linspace(*angs,36);L=[]
    for r in(a,(a+b)/2,b):L.append([(lambda p,h:np.array([p[0]*r,p[1]-cae*(r-a)/(b-a)+sube*((r-a)/(b-a))**2*abs(np.sin(h))**3,(p[2]-s.cc[2])*r+s.cc[2]]))(s.domo(0,h,1,cy,hol,alza),h) for h in hs])
    g=anillos(L,angs is None);o=obj(nom,g[0],g[1],mat,g[2]);modif(o,'SOLIDIFY',thickness=gros,offset=0);aplica(o);subdiv(o);return s.pon(o,s.rig(s.H),tris)
Sastre.ala=_ala
def _escudo(s,borde,mat,met,alto,ancho,curva=.08,emblema=None,q='L',tris=520,gros=.014,sube=.0):
    """Escudo recto a lo largo del antebrazo. borde: puntos (x,y) en -1..1."""
    nr=s.dir[q]([.75,.34,.6]);a,b=s.c.brazo[q][1],s.puno[q];v=a-b;v-=nr*(v@nr);v/=np.linalg.norm(v);h=np.cross(v,nr);ce=b*.75+a*.25+nr*(s.RB[q]*.55+.05)+v*sube;B=np.array(borde,float);B=np.r_[B,B[:1]];t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))];u=np.linspace(0,t[-1],64,endpoint=False);B=np.stack([np.interp(u,t,B[:,k]) for k in(0,1)],1)
    if B[0]@B[0]>0 and np.cross(B[0],B[4])<0:B=B[::-1]
    pt=lambda x,y,z=0:ce+h*x*ancho+v*y*alto+nr*(z-curva*x*x)
    def dis(z):g=anillos([[pt(*(p*r),z) for p in B] for r in np.linspace(.01,1,12)]);return g[0],g[1],[[[(g[0][i]-ce)@h,(g[0][i]-ce)@v] for i in f] for f in g[1]]
    f1=dis(0);n=np.cross(f1[0][f1[1][70][1]]-f1[0][f1[1][70][0]],f1[0][f1[1][70][2]]-f1[0][f1[1][70][0]]);f1=f1 if n@nr>0 else gira(f1);f2=gira(dis(-gros));f2=f2 if n@nr>0 else gira(f2);o=s.pieza('escudo',une(f1,f2),mat,s.el(q),tris,1.15)
    if emblema:V=verts(o);bordea(o,emblema((V-ce)@h/ancho,(V-ce)@v/alto))
    s.pieza('escudo_o',tubo([pt(*p,-gros/2) for p in B],.0125,8,True,arr=nr),met,s.el(q),300,.8);s.esc=(ce,nr,h,v,lambda r,a_,z=0:pt(r*np.sin(a_),r*np.cos(a_),z),1);return o
Sastre.escudo=_escudo
def correa(L,N,ancho,gros,cerrada=True):
    """Cinta plana que sigue la curva L y se apoya según las normales N."""
    L=np.asarray(L,float);N=np.asarray(N,float);N=N/np.linalg.norm(N,axis=1,keepdims=True);T=(np.roll(L,-1,0)-np.roll(L,1,0)) if cerrada else np.gradient(L,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=N-T*np.einsum('ij,ij->i',N,T)[:,None];N/=np.linalg.norm(N,axis=1,keepdims=True);B=np.cross(N,T);R=[]
    for p,n,b in zip(L,N,B):R.append([p+b*ancho*x+n*gros*y for x,y in((1,0),(.92,1),(.4,1.15),(-.4,1.15),(-.92,1),(-1,0),(-.9,-.4),(.9,-.4))])
    if cerrada:R.append(R[0])
    g=anillos(R);n=np.cross(g[0][8+2]-g[0][2],g[0][3]-g[0][2])@N[0];return g if n>0 else gira(g)
RECTO=[(-1,-1),(-1,1),(1,1),(1,-1)];HERALDO=[(0,-1),(-.45,-.62),(-.8,-.15),(-.97,.35),(-1,.85),(-.5,.93),(0,1),(.5,.93),(1,.85),(.97,.35),(.8,-.15),(.45,-.62)]
def _panel(s,mat,h,an,y0,y1,lam=.05,off=.045,abre=.05,tris=130,w=None,fila=None):
    """Panel de láminas colgante (kusazuri, escarcelas)."""
    c=s.c;hs=np.linspace(h-an/2,h+an/2,14);ys=np.linspace(y0,y1,30);L=[]
    for y in ys:
        t=(y0-y)/(y0-y1);k=((y0-y)/lam)%1;L.append([(c.radio(y0,a)+off+abre*t+.012*(1-k))*np.array([np.sin(a),0,np.cos(a)])+[0,y,0] for a in hs])
    g=anillos(L,False);v=g[0];n=np.cross(v[14]-v[0],v[1]-v[0])@(v[0]*[1,0,1]);o=s.pieza('panel%d'%len(s.pr),g if n>0 else gira(g),mat,w or (lambda V:pesa_falda(c,V,s.cin)),tris);bordea(o,(((y0-v[:,1])/lam)%1<.22)*1.);modif(o,'SOLIDIFY',thickness=.006,offset=-1);aplica(o)
Sastre.panel=_panel
def _alas(s,hueso,memb,esc=1.):
    """Alas de murciélago: dedos y membrana."""
    for q,k in(('L',1),('R',-1)):
        W0=s.B['Wing_'+q][:3,3];w=np.zeros(getattr(s,'M',15));w[s.N.index('Wing_'+q) if hasattr(s,'M') else 13+(q=='R')]=1;W=lambda V,w=w:np.tile(w,(len(V),1));E=lambda x,y,z:W0+np.array([x*k,y,z])*esc;mu=E(.42,.50,-.16);pt=[E(1.25,.62,-.25),E(1.22,.05,-.26),E(.86,-.30,-.24),E(.42,-.42,-.2)];ra=E(0,0,0);arc=lambda a,b,h=.06:[a+(b-a)*t+np.array([0,h*np.sin(pi*t),0])*esc for t in np.linspace(0,1,10)]
        G_=[tubo(arc(ra,mu,-.05),np.linspace(.045,.026,10)*esc,8,arr=(0,0,1)),tubo([mu,mu+np.array([-.02*k,.07,.02])*esc,mu+np.array([-.05*k,.13,.05])*esc],[.016*esc,.012*esc,.002],6,arr=(0,0,1))]+[tubo(arc(mu,p,.07),np.linspace(.02,.004,10)*esc,6,arr=(0,0,1)) for p in pt];s.pieza('huesos'+q,une(*G_),hueso,W,420)
        cur=[arc(mu,p,.07) for p in pt]+[[mu+(ra-mu)*t for t in np.linspace(0,1,10)]]
        for a,b in zip(cur,cur[1:]):
            a,b=np.array(a),np.array(b);L=[]
            for t in np.linspace(0,1,11):
                l=a*(1-t)+b*t;s_=np.linspace(0,1,10);l=mu+(l-mu)*(1-.26*np.sin(pi*t)*s_[:,None]**2)+np.array([0,0,-.05*esc])*(np.sin(pi*t)*np.sin(pi*s_*.9))[:,None];L.append(l)
            g=anillos(L,False);n=np.cross(g[0][11]-g[0][1],g[0][2]-g[0][1]);g=g if n[2]>0 else gira(g);s.pieza('memb%s%d'%(q,len(s.pr)),g,memb,W,230)
Sastre.alas=_alas
