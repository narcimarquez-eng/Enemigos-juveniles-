# Juveniles con cuerpo de animal: cabeza, gesto, ropa y accesorios comunes, y una función corta por personaje.
from chicos import *
from chicos import _malla,_caja,_dk,_iris,_hex,_tubo
GESTO=dict( # párpado, inclinación, párpado de abajo, cejas (dentro, medio, fuera), curva de la boca
 simpatico=(.80,.10,.90,(.050,.085,.050),.055),tierno=(.88,-.15,.92,(.090,.085,.030),.040),travieso=(.56,.42,.80,(.010,.062,.095),.060),
 gruñon=(.44,.52,.80,(-.012,.045,.070),-.045),fiero=(.44,.60,.80,(-.012,.055,.120),.030),serio=(.52,.22,.84,(.022,.048,.040),.012),dormido=(.12,.0,.86,(.055,.070,.045),.030),sorpresa=(.95,.0,.97,(.105,.125,.085),.0))
def _bvh(L,p=.02):v,q=_malla(L,p);return BVHTree.FromPolygons([Vector(x) for x in v],q.tolist())
class Fauna(Juve):
    cb=1.02
    def craneo_(s,r=(.335,.295,.305),y=1.46,mej=(.205,1.32,.06,.165,.140,.17),hoc=(1.30,.13,.095,.19,.20),jaw=True,cuello=.11,mas=()):
        """Cráneo, carrillos, hocico (y, ancho, alto, fondo, z) y mandíbula."""
        L=[C_((0,s.cb,0),(0,1.2,0),cuello,cuello,.06),E_((0,y,-.01),r,.10)]
        if mej:L.append(E_(mej[:3],mej[3:],.10,1))
        if hoc:
            hy,hw,hh,hz,z=hoc;L.append(E_((0,hy,z),(hw,hh,hz),.07));s.hoc=hoc
            if jaw:L.append(E_((0,hy-hh*.78,z-.03),(hw*.92,hh*.72,hz*.88),.05))
        L+=list(mas);s.sk=L;s.mus('head',*L);s.bk=_bvh(L);return L
    def zf(s,x,y,b=None):
        r=(b or s.bk).ray_cast(Vector((x,y,3)),Vector((0,0,-1)));return r[0][2] if r[0] is not None else 0.
    def orejas(s,t='redonda',p=None,k=1.):
        if t=='redonda':x,y,z=p or(.27,1.70,-.02);s.mus('head',E_((x,y,z),(.115*k,.115*k,.055),.03,1));s.ore=[E_((x+.005,y+.005,z+.062),(.078*k,.078*k,.050),.015,1,1)]
        elif t=='punta':a,b=p or((.215,1.62,-.03),(.285,1.86,-.05));a,b=A_(a),A_(b);s.mus('head',C_(tuple(a),tuple(b),.115*k,.028,.05,(1,1,.55),1));s.ore=[C_(tuple(a+[0,.02,.062]),tuple(b*.8+a*.2+[-.004,0,.058]),.070*k,.012,.02,(1,1,.55),1,1)]
        elif t=='larga':a,b=p or((.12,1.68,-.04),(.19,2.16,-.09));a,b=A_(a),A_(b);s.mus('head',C_(tuple(a),tuple((a+b)/2),.062*k,.090*k,.05,(1,1,.55),1),C_(tuple((a+b)/2),tuple(b),.090*k,.040*k,.05,(1,1,.55),1));s.ore=[C_(tuple(a*.75+b*.25+[0,0,.048]),tuple(a*.12+b*.88+[0,0,.046]),.052*k,.026*k,.015,(1,1,.55),1,1)]
        elif t=='lado':a,b=p or((.28,1.56,-.02),(.47,1.60,.0));a,b=A_(a),A_(b);s.mus('head',C_(tuple(a),tuple((a+b)/2),.045,.070*k,.03,(1,1,.55),1),C_(tuple((a+b)/2),tuple(b),.070*k,.022,.03,(1,1,.55),1));s.ore=[C_(tuple((a+b)/2+[-.02,0,.045]),tuple(b*.85+a*.15+[0,0,.035]),.044*k,.014,.015,(1,1,.55),1,1)]
        s.mus('head',*s.ore)
    def boca(s,gesto='simpatico',y=None,w=.13,h=.034,curva=None,prof=1.7):
        """Boca tallada siguiendo la curva del gesto; h pequeña = boca cerrada."""
        hy,hw,hh,hz,z=s.hoc;y=hy-hh*.62 if y is None else y;c=GESTO[gesto][4] if curva is None else curva;X=np.linspace(0,1,5);P=[(x*w,y+c*x*x,s.zf(x*w,y+c*x*x)-h*.25) for x in X];R=[h*(1-.55*x**2) for x in X];s.bo=[C_(P[i],P[i+1],R[i],R[i+1],.010,(1,1,prof),1,1) for i in range(4)];s.mus('head',*s.bo);s.bd=(y,w,h,c)
    def bz(s,x):y,w,h,c=s.bd;t=min(1,abs(x)/w);return y+c*t*t,h*(1-.55*t*t)
    def lengua(s,col='#f0687c'):
        y,w,h,c=s.bd;z=s.zf(0,y);s.pieza('lengua',tubo([(0,y-h*.75,z-.13),(0,y-h*.42,z-.055),(0,y-h*.50,z-.018),(0,y-h*.85,z-.004)],[w*.40,w*.48,w*.42,w*.18],12,plano=.35),s.T('goma',col,rug=.18),s.rig('head'),100)
    def colmillos(s,L,abajo=False,mat=None):
        """L de (x, largo, radio) sobre el labio de arriba o el de abajo."""
        Q=[]
        for x,l,r in L:
            y,h=s.bz(x);z=s.zf(x,y);sg=1 if abajo else -1
            for k in((1,-1) if x else (1,)):Q.append(((k*x,y-sg*h*1.12,z-r*.75),(k*x,y-sg*h*1.12+sg*l,z-r*.35),r))
        s.dientes(mat or s.T('hueso','#fffaf0','#f0e4cc',rug=.15),Q)
    def paletas(s,w=.030,l=.062,mat=None):
        """Dos dientes de roedor."""
        y,h=s.bz(0);z=s.zf(0,y)
        for k in(1,-1):
            L=[]
            for t in np.linspace(0,1,5):L.append([(k*w*.95+w*.86*np.sign(np.cos(a))*abs(np.cos(a))**.5*(1-.10*(t>.9)),y+h*1.0-l*t,z-.012+.016*np.sign(np.sin(a))*abs(np.sin(a))**.6+.010*t) for a in np.linspace(0,2*pi,16,endpoint=False)])
            L.append([np.mean(L[-1],0)]*16);g=anillos(L);n=np.cross(g[0][16]-g[0][0],g[0][1]-g[0][0]);c=np.mean(L[0],0);s.pieza('paleta%d'%k,g if n@(g[0][0]-c)>0 else gira(g),mat or s.T('hueso','#fffaf0','#f0e4cc',rug=.15),s.rig('head'),70)
    def mirada(s,gesto,color,lid,x=.150,y=1.485,r=.098,claro=None,hue='r',ceja='#4a2814',grueso=.030,hunde=.42,mira=None,cejas=True):
        ab,ira,aba,cj,_=GESTO[gesto];z=s.zf(x,y)-r*hunde;s.oj=(x,y,z,r);s.ojo_((x,y,z),r,mira or(.16,.02,1),color,lid,hue,ab,ira,aba,claro=claro)
        if cejas:s.ceja(s.T('pelaje',ceja,rel=.4) if isinstance(ceja,str) else ceja,[(px,y+r+dy,max(s.zf(px,y+r+dy),z+r*fz)+grueso*.45) for px,dy,fz in((x-.095,cj[0],.60),(x,cj[1],.55),(x+.100,cj[2]*.8,.10))],grueso)
    def nariz(s,col='#1c1418',r=(.046,.034,.032),dy=.55,dz=-.004):
        hy,hw,hh,hz,z=s.hoc;y=hy+hh*dy;s.pieza('nariz',bola((0,y,s.zf(0,y)+dz),r,14,10),s.T('laca',col,rug=.12),s.rig('head'),130)
    # pinturas
    def claro_cara(s,ancho=1.25,alto=1.35):hy,hw,hh,hz,z=s.hoc;return lambda V,N:sua(1-np.hypot(V[:,0]/(hw*ancho),(V[:,1]-hy+hh*.3)/(hh*alto)),0,.06)*(V[:,2]>z-.02)*(V[:,1]>1.06)
    def panza_(s,w=.15,y=.62,h=.27):return lambda V,N:sua(1-np.hypot(V[:,0]/w,(V[:,1]-y)/h),0,.08)*sua(N[:,2],.05,.25)*(V[:,1]<1.02)*(V[:,2]>0)*(np.abs(V[:,0])<.26)
    def oido(s):return dentro(s.ore,.006)
    def fuera(s,ym=.60,yp=.24):return lambda V,N:np.maximum(sua(V[:,1],ym,ym-.06)*(np.abs(V[:,0])>.27)*(V[:,2]>-.2)*(V[:,1]<.9),sua(V[:,1]+.01*np.sin(V[:,0]*90),yp+.05,yp)*(V[:,2]>-.22))
    def cola(s,P,R,n=14,k=.02):
        Q,R=perfil(P,R,n);s.Q,s.R=Q,R;[s.mus('tail',C_(tuple(Q[i]),tuple(Q[i+1]),R[i],R[i+1],k)) for i in range(n-1)]
    def cola_pelo(s,mats,i0=3,paso=2,m=6,l=.17,w=.055,tris=800):
        """Mechones sobre la cola; mats: [(desde t, material)]."""
        n=len(s.Q);G=[[] for _ in mats]
        for i in range(i0,n-1,paso):
            t=s.Q[i+1]-s.Q[i];t/=np.linalg.norm(t);u=np.cross(t,[1,.2,0]);u/=np.linalg.norm(u);v=np.cross(t,u);j=max(k for k,(a,_) in enumerate(mats) if i/(n-1)>=a)
            for a in np.linspace(0,2*pi,m,endpoint=False)+i*.5:e=u*np.cos(a)+v*np.sin(a);G[j].append((s.Q[i]+e*s.R[i]*.80,t+e*.55,l,w,0))
        for j,(g,(a,mt)) in enumerate(zip(G,mats)):
            if g:s.mechones('colap%d'%j,g,mt,'tail',tris=tris*len(g)//sum(map(len,G)))
    # ropa
    def Lt_(s):return [p for h,p in s.q if h=='body']
    def chaleco(s,mat,y0=.50,y1=1.0,abre=.40,yb=.70,off=.016,gros=.013,x=.262,manga=True,tris=1300,fin=None):
        cu=lambda V:np.where(V[:,2]>0,np.abs(V[:,0])-(abre*(V[:,1]-yb) if fin is None else fin(V[:,1])),1);return s.concha('chaqueta',mat,s.Lt_()+([p for h,p in s.q if h=='arm_'] if manga else []),lambda V:np.minimum(np.minimum(np.minimum(V[:,1]-y0,y1-V[:,1]),cu(V)),x-np.abs(V[:,0])),off,gros,tris)
    def pantalon(s,mat,y0=.235,y1=.56,off=.018,tris=850,ar=.006):s.concha('pantalon',mat,[p for h,p in s.q if h in('body','leg_')],lambda V:np.minimum(y1-V[:,1],V[:,1]-y0),off,.012,tris,rel=lambda P:ar*np.sin(P[...,1]*55+np.sin(P[...,0]*20)*2))
    def cinto(s,mat,heb=None,y=.55,r=.044,off=.014):
        s.aro_('cinto',mat,y,r,off,h='body',tris=340,plano=1.1)
        if heb:z=s.radio(y,0)+off+r*.85;s.pieza('hebilla',tubo([(.070*np.sign(np.cos(a))*abs(np.cos(a))**.35,y+.056*np.sign(np.sin(a))*abs(np.sin(a))**.35,z) for a in np.linspace(0,2*pi,28,endpoint=False)],.015,8,True,arr=(0,0,1)),heb,s.rig('body'),180)
    def faja(s,mat,y=.55,r=.042,x=-.08):
        s.aro_('faja',mat,y,r,.012,h='body',tris=380,ondas=.07);z=s.radio(y,x/.2)+.03;s.paño('fajap1',mat,[(x-.02,y-.01,z-.01),(x-.07,y-.13,z+.05),(x-.07,y-.25,z+.05)],[.026,.042,.046],'body');s.paño('fajap2',mat,[(x+.01,y-.01,z-.01),(x+.05,y-.11,z+.05),(x+.09,y-.20,z+.05)],[.026,.040,.044],'body');s.pieza('fajan',bola((x,y,z+.008),(.046,.040,.034),12,8),mat,s.rig('body'),90)
    def bufanda(s,mat,y=1.075,punta=1):
        s.aro_('bufanda1',mat,y,.064,.004,ondas=.10,h='body',tris=520,inc=-.02);s.aro_('bufanda2',mat,y-.085,.054,.016,ondas=.12,h='body',tris=480,inc=.015,m=2)
        if punta:s.pieza('nudo',bola((.15,y-.085,.150),(.056,.052,.046),14,10),mat,s.rig('body'),120);s.paño('punta1',mat,[(.15,y-.10,.17),(.195,y-.21,.215),(.19,y-.35,.225)],[.038,.058,.066],'body');s.paño('punta2',mat,[(.17,y-.09,.15),(.28,y-.15,.16),(.35,y-.26,.15)],[.034,.052,.056],'body',arr=(0,1,.3))
    def diadema(s,mat,y=1.62,r=.034,cola=True):
        s.aro_('cinta',mat,y,r,-.006,h='head',b=s.bk,tris=340,plano=1.25)
        if cola:z=-s.radio(y,pi,s.bk)-.02;s.pieza('nudoc',bola((0,y,z),(.050,.038,.032),12,8),mat,s.rig('head'),80);s.paño('cinta1',mat,[(.03,y,z),(.13,y-.05,z-.11),(.18,y-.19,z-.16)],[.028,.040,.044],'head');s.paño('cinta2',mat,[(-.03,y,z),(-.06,y-.07,z-.10),(-.05,y-.23,z-.14)],[.028,.040,.044],'head')
    def capa_(s,mat,y0=.98,y1=.22,vuelo=.16,met=None):
        s.falda_('capa',mat,y0,y1,vuelo,.030,9,.018,.012,620,a0=pi-1.45,a1=pi+1.45)
        if met:
            z=s.radio(.955,0);s.pieza('cadena',tubo([(.17*x,.985-.06*(1-x*x),z*np.sqrt(max(.1,1-.55*x*x))+.030) for x in np.linspace(-1,1,14)],.013,7),met,s.rig('body'),110)
            for k in(1,-1):s.pieza('broche%d'%k,bola((k*.170,.985,.105),(.036,.036,.026),12,8),met,s.rig('body'),80)
    def mano_(s,q):k=1 if q=='L' else -1;return (s.m+s.dm*.088+A_([-.005,0,.01]))*[k,1,1],k
    def palo(s,q,mat,L=(.16,.42),r=.022,d=(.10,.55,.75),nom='mango'):
        """Mango en la mano q; devuelve la punta y la dirección."""
        c,k=s.mano_(q);d=A_(d,float)*[k,1,1];d/=np.linalg.norm(d);s.pieza(nom+q,tubo([c-d*L[0],c,c+d*L[1]],[r*1.12,r,r*1.05],10,arr=(1,0,0)),mat,s.rig('arm_'+q),110);return c+d*L[1],d
    def hacha_(s,q,ma,ac,or_,d=(.12,.75,.62),L=(.22,.50),k=1.):
        p,d_=s.palo(q,ma,L,.026,d);f_=A_([0,-.62,.75]);f_-=d_*(f_@d_);f_/=np.linalg.norm(f_);x=np.cross(d_,f_);h0=p-d_*.10;pf=A_([(-.055,-.055),(.045,-.050),(.12,-.115),(.215,-.175),(.262,-.10),(.280,.0),(.262,.11),(.205,.20),(.12,.115),(.045,.060),(-.055,.055)])*k;W=s.rig('arm_'+q);L=[[h0+f_*u+d_*v+x*z*(1.25 if u<.05 else 1-.92*sua(A_(u),.10*k,.27*k)) for u,v in pf] for z in(-.034,-.030,0,.030,.034)];L=[np.mean(L[0],0)[None].repeat(11,0)]+L+[np.mean(L[4],0)[None].repeat(11,0)];o=s.pieza('hacha',anillos(L),ac,W,220);edita([o],lambda:bpy.ops.mesh.normals_make_consistent(inside=False));s.pieza('hachac',une(tubo([h0-d_*.075,h0+d_*.075],[.046,.046],12,arr=tuple(f_)),bola(h0+d_*.115,[.038]*3,12,8)),or_,W,190)
    def corona(s,met,gema='#e8304c',y=None,R=None,n=5,h=.13):
        y=y or s.bk.ray_cast(Vector((0,3,0)),Vector((0,-1,0)))[0][1]-.07;R=R or s.radio(y,0,s.bk)+.012;H=s.rig('head');a=np.linspace(0,2*pi,n*8,endpoint=False);u=np.abs(((a*n/(2*pi))%1)-.5)*2;L=[]
        for e,sg in((0,1),(.012,-1)):
            for t in((0,.25,.6,1) if sg>0 else (1,.6,.25,0)):hh=.045+(h-.045)*u**1.3;L.append(np.stack([(R+.012*sg+.035*t)*np.sin(a),y+hh*t,(R+.012*sg+.035*t)*np.cos(a)],1))
        L.append(L[0]);g=anillos(L);c=np.cross(g[0][len(a)]-g[0][0],g[0][1]-g[0][0]);s.pieza('corona',g if c[2]>0 else gira(g),met,H,620);s.pieza('coronab',une(tubo([((R+.010)*np.sin(x),y+.008,(R+.010)*np.cos(x)) for x in np.linspace(0,2*pi,32,endpoint=False)],.020,8,True),*[bola(((R+.040)*np.sin(x),y+h+.012,(R+.040)*np.cos(x)),[.020]*3,10,7) for x in np.arange(n)*2*pi/n]),met,H,430);s.pieza('gemas',une(*[bola(((R+.026)*np.sin(x),y+.045,(R+.026)*np.cos(x)),[.020,.024,.014],10,7) for x in (np.arange(n)+.5)*2*pi/n]),s.T('laca',gema,rug=.08),H,200)
    def garrap(s,mat,r=.020,L=.040):s.uñas(mat,r,L)
    def mago(s,mat,banda,y=1.68,R=.20,ala=.34,h=.42,dobla=(.10,0,-.16),c=(0,0,-.02)):
        """Sombrero de mago con la punta caída."""
        n=36;A=np.linspace(0,2*pi,n,endpoint=False);L=[];c=A_([c[0],y,c[2]])
        for r_,yy in((R*.92,-.01),(ala*.97,-.022),(ala,-.010),(ala*.95,.006),(R*1.12,.018)):L.append([c+[r_*np.sin(a),yy+.020*np.cos(2*a)*(r_/ala)**2,r_*np.cos(a)] for a in A])
        for t in np.linspace(0,1,14)[1:]:q=c+[dobla[0]*t**2.4,h*(t-.22*t**3),dobla[2]*t**2.2];r_=max(.004,R*1.04*(1-t)**.85);L.append([q+[r_*np.sin(a)*(1+.05*np.sin(t*22)),.018*np.sin(t*20+a)*(1-t),r_*np.cos(a)*(1+.05*np.sin(t*22))] for a in A])
        g=anillos(L);k=n*8;q=np.cross(g[0][k+n]-g[0][k],g[0][k+1]-g[0][k]);o=s.pieza('sombrero',g if q[2]>0 else gira(g),mat,s.rig('head'),620);t=np.repeat(np.arange(len(L)),n);bordea(o,((t>=1)&(t<=2))*1.);s.pieza('cintas',tubo([c+[R*1.05*np.sin(a),.050,R*1.05*np.cos(a)] for a in np.linspace(0,2*pi,32,endpoint=False)],.030,8,True),banda,s.rig('head'),200);return c
    def puas_(s,nom,sel,n,L,w,mat,h='head',sep=.06,dir_=(0,.1,-.5),tris=16,V=None,N=None):
        V=s.Vh if V is None else V;N=s.Nh if N is None else N;I=np.where(sel(V,N))[0];s.rg.shuffle(I);K=[]
        for i in I:
            if len(K)>=n:break
            if all((V[i]-V[j])@(V[i]-V[j])>sep*sep for j in K):K.append(i)
        G=[tubo([V[i]-N[i]*.015,V[i]+(d:=(N[i]+A_(dir_))/np.linalg.norm(N[i]+A_(dir_)))*l*.4,V[i]+d*l],[w,w*.8,.001],7,arr=(.3,1,.1)) for i in K for l in [s.rg.uniform(*L)]];g=une(*G);o=s.pieza(nom,g,mat,s.rig(h),tris*len(G),1.1);k=len(G[0][0]);bordea(o,np.tile(np.linspace(0,1,k)**2,len(G)));return o
    def guantes(s,mat,puño,r=.125):
        for q,k in(('L',1),('R',-1)):
            K=A_([k,1,1]);c=s.m+s.dm*.105;P=[E_(tuple((c+[0,-.01,.012])*K),(r*.98,r,r*1.08),.02),E_(tuple((c+A_([-.045,.030,r*.80]))*K),(r*.40,r*.52,r*.40),.03)];s.masa('guante'+q,'arm_'+q,P,mat,420,.009);s.aro2('puñog'+q,puño,s.m-s.dm*.025,s.dm,.094,.045,'arm_'+q,k)
    def orbe(s,q,mat,met,col,L=(.36,.44),d=(.12,.88,.38),r=.060):
        p,d=s.palo(q,mat,L,.020,d,'baston');W=s.rig('arm_'+q);g=[pon(torneado([(.020,-.03),(.036,.0),(.040,.03),(.030,.05)],16),p,d)]+[pon(tubo([(.030*np.sin(a),.03,.030*np.cos(a)),(r*1.35*np.sin(a),.05+r*.6,r*1.35*np.cos(a)),(r*1.10*np.sin(a),.05+r*1.75,r*1.10*np.cos(a))],[.014,.013,.004],6,arr=(np.cos(a),0,-np.sin(a))),p,d) for a in np.arange(3)*2*pi/3];s.pieza('garrab'+q,une(*g),met,W,260);s.luz(bola(p+d*(.055+r*.8),[r]*3,14,10),'arm_'+q,col,.8)
    def porra(s,q,d=(.12,.60,.75),L=.44,pu=True):
        c,k=s.mano_(q);d=A_(d,float)*[k,1,1];d/=np.linalg.norm(d);W=s.rig('arm_'+q);t=np.linspace(0,1,12);s.pieza('porra',tubo([c+d*(-.13+(L+.13)*x) for x in t],np.interp(t,[0,.05,.35,.8,1],[.040,.030,.044,.085,.070])*(1+.04*np.sin(t*17)),14,arr=(1,0,0)),MAD(s),W,260)
        if pu:x=np.cross(d,[1.,0,0]);x/=np.linalg.norm(x);s.pieza('clavos',une(*[tubo([(p:=c+d*z*L)+(e:=A_([1.,0,0])*np.cos(a)+x*np.sin(a))*.060,p+e*.135],[.018,.001],7,arr=tuple(d)) for z in(.62,.86) for a in np.arange(5)*1.257+z*7]),ACE(s),W,150)
    def peto(s,mat,y0=.22,y1=.60,yt=.88,met=None):
        """Mono de tirantes."""
        s.pantalon(mat,y0,y1);s.concha('peto',mat,s.Lt_(),lambda V:np.minimum(np.minimum(yt-V[:,1],V[:,1]-y1+.05),np.minimum(.125-np.abs(V[:,0]),V[:,2])),.020,.012,240)
        for k in(1,-1):
            P=[(k*.100,yt-.05),(k*.125,yt+.04),(k*.130,.985)];Q=[A_([x,y,s.zf(x,y,s.bt)+.026]) for x,y in P]+[A_([k*.125,1.035,.0]),A_([k*.10,.95,-.145]),A_([k*.05,.75,-.205]),A_([k*.03,.60,-.235])];s.pieza('tirante%d'%k,tubo(corta(Q,18),.022,7,arr=(1,0,0),plano=.6),mat,s.rig('body'),150)
            if met:s.pieza('boton%d'%k,bola(Q[0]+[0,0,.016],(.026,.026,.014),10,7),met,s.rig('body'),50)
def torneado(L,n=36):
    """Pieza de revolución alrededor de Y: L de (radio, y)."""
    g=anillos([[(r*np.sin(a),y,r*np.cos(a)) for a in np.linspace(0,2*pi,n,endpoint=False)] for r,y in L]);k=n*(len(L)//2);c=np.cross(g[0][k+n]-g[0][k],g[0][k+1]-g[0][k]);return g if c[2]>0 or abs(c[2])<1e-9 and c[1]>0 else gira(g)
def pon(g,c,d=(0,1,0),f=(0,0,1)):
    """Lleva una pieza hecha sobre Y a la posición c con el eje d."""
    d=A_(d,float);d/=np.linalg.norm(d);z=A_(f,float);z-=d*(z@d);z/=np.linalg.norm(z);x=np.cross(d,z);return g[0]@np.stack([x,d,z])+A_(c),g[1],g[2]
def caja_(c,a,b,h,r=.18,n=32,m=1.):
    """Bloque de esquinas redondas centrado en c, medio ancho a, medio fondo b, medio alto h."""
    f=lambda t:np.sign(t)*abs(t)**r;A=np.linspace(0,2*pi,n,endpoint=False);return torneado_([(e,y) for e,y in((.001,-1),(.90,-1),(.97,-.95),(1,-.86),(1,.86),(.97,.95),(.90,1),(.001,1))],c,a,b,h,A,f)
def torneado_(P,c,a,b,h,A,f):
    g=anillos([[(c[0]+a*e*f(np.sin(t)),c[1]+h*y,c[2]+b*e*f(np.cos(t))) for t in A] for e,y in P]);n=len(A);k=n*3;q=np.cross(g[0][k+n]-g[0][k],g[0][k+1]-g[0][k]);return g if q@(g[0][k]-A_(c))>0 else gira(g)
rayas=lambda f=30,an=9,u=.35:(lambda V,N:sua(np.sin(V[:,1]*f+np.abs(V[:,0])*an+1.2*np.sin(V[:,2]*9)),u,u+.18))
def base(id,pelo,luz='#fdf4e4',osc='#2c1c20',kab=1.12,rel=.5,liso=False,hunde=.075,pelo2=None,**k):
    s=Fauna(id);s.kab=kab;s.hunde=hunde;s.infante(**k);d=_hex(pelo2 or pelo)*(1 if pelo2 else .90);s.pel=s.T('cuero' if liso else 'pelaje',pelo,'#%02x%02x%02x'%tuple(int(x) for x in d),luz,borde2='#4c1018',borde3=osc,rel=.25 if liso else rel,esc=.10,rug=.5 if liso else .85);s.lz=s.T('pelaje',luz,rel=rel,rug=.85);s.mch=s.T('pelaje',pelo,'#%02x%02x%02x'%tuple(int(x) for x in d),rel=rel,rug=.85);return s
pelusa=lambda P:-.0032*np.sin(P[...,1]*60+4*np.sin(P[...,0]*11)+3*np.sin(P[...,2]*13))
ORO=lambda s:s.T('hierro','#f8c838','#d89820',rug=.25)
ACE=lambda s:s.T('hierro','#dfe6f2','#a8b4c8',rug=.24)
MAD=lambda s:s.T('madera','#a06c3c','#7c4c24',rel=.5,esc=.2)
# ------------------------------------------------------------------ ardilla relámpago
def f_chispin():
    s=base('chispin','#ffc81c','#fffaf0','#e8840c',1.14,pelo2='#f8a010',panza=(.195,.22,.175),pecho=(.15,.13),brazo=(.070,.060),mano=.068,pierna=(.11,.085),pie=(.090,.070,.155));T=s.T
    s.craneo_((.325,.285,.295),mej=(.205,1.31,.06,.165,.140,.17),hoc=(1.305,.105,.080,.13,.22));s.orejas('punta',((.19,1.64,-.03),(.31,2.02,-.08)),.95);s.boca('travieso',w=.105,h=.034)
    s.cola([(0,.50,-.13),(0,.44,-.36),(0,.70,-.56),(0,1.08,-.58),(0,1.38,-.70),(0,1.40,-.90)],[.06,.12,.19,.20,.15,.03],16)
    pu=lambda V,N:sua(np.abs(V[:,0])*0+V[:,1],1.80,1.88)*(np.abs(V[:,0])>.15)*(V[:,2]>-.3)
    s.cuerpo(s.pel,rel=pelusa,borde=suma(s.claro_cara(1.6,1.5),s.panza_(.13),s.oido(),lambda V,N:sua(V[:,1],1.20,1.25)*(V[:,2]<-.42)),borde2=dentro(s.bo,.012),borde3=suma(pu,s.fuera(.52,.12)))
    s.cola_pelo([(0,s.mch),(.68,s.lz)],paso=1,l=.14,w=.066,tris=1500);s.mechones('flequillo',[((x,1.72,.10),(x*3,.8,.5),.15,.040,.2) for x in(-.05,0,.05)],s.mch,'head');s.mechones('moflete',[((k*.33,1.34-.05*i,.05),(k,-.1-.3*i,-.1),.11,.040,.1) for k in(1,-1) for i in(0,1)],s.lz,'head')
    s.lengua();s.paletas(.024,.050);s.mirada('travieso','#2c9ce8',s.pel,claro='#a4e8ff',ceja='#b86c08');s.nariz('#c8583c',(.036,.026,.026))
    # gafas de aviador, chaleco y rayo
    cu=T('cuero','#6c3c20','#4c2812','#e0a848',rug=.5);H=s.rig('head');yg=1.70;s.aro_('correa',cu,yg,.026,-.004,h='head',b=s.bk,tris=260,plano=1.2);me=ORO(s)
    for k in(1,-1):
        z=s.zf(k*.105,yg);c=A_([k*.105,yg,z+.012]);d=A_([k*.30,.38,1.]);d/=np.linalg.norm(d);s.pieza('lente%d'%k,pon(torneado([(.001,.046),(.045,.044),(.070,.034),(.074,.028)],24),c,d),T('laca','#58c4f4','#2880d8',rug=.05),H,120);s.pieza('gafa%d'%k,pon(torneado([(.070,-.03),(.096,-.02),(.098,.030),(.088,.044),(.070,.036)],24),c,d),me,H,190)
    az=T('lino','#2c64c8','#2050a8','#f8f0e0',rel=.45,esc=.05);s.chaleco(az,.50,.98,.42,.60);s.cinto(cu,me)
    P=[(.02,.90),(-.055,.76),(-.008,.765),(-.035,.63),(.060,.79),(.012,.79),(.055,.90)];z=.215;s.luz(une(anillos([[(x,y,s.zf(x,y,s.bt)+d) for x,y in P] for d in(.022,.036)],True),(A_([(x,y,s.zf(x,y,s.bt)+.036) for x,y in P]),[[0,1,2,6],[2,5,6],[2,3,4],[2,4,5]],[[[0,0]]*4,[[0,0]]*3,[[0,0]]*3,[[0,0]]*3])),'body','#fff04c',1.)
    s.fin()
# ------------------------------------------------------------------ tigre ninja
def f_kuro():
    s=base('kuro','#f88c1c','#fff4e4','#2c1814',1.12,hunde=.04,panza=(.215,.23,.19),pecho=(.18,.145),brazo=(.082,.070),mano=.076,pie=(.102,.074,.150));T=s.T
    s.craneo_((.345,.295,.31),mej=(.225,1.32,.06,.18,.15,.18),hoc=(1.315,.135,.090,.13,.225));s.orejas('redonda',(.255,1.71,-.02),.95);s.boca('fiero',w=.135,h=.036)
    s.cola([(0,.50,-.14),(.04,.36,-.36),(.10,.36,-.60),(.16,.62,-.74),(.12,.86,-.72)],[.060,.058,.055,.052,.045],16,.01)
    ti=lambda V,N:np.clip(sua(np.sin(V[:,1]*34+np.abs(V[:,0])*14+1.1*np.sin(V[:,2]*8)),.45,.62)*np.where(V[:,1]>1.1,sua(np.abs(V[:,0]),.20,.24)+sua(-V[:,2],.0,.05)+sua(V[:,1],1.62,1.66)*sua(.10-np.abs(V[:,0]),0,.02),1)*(N[:,1]<.95),0,1)*np.where(V[:,2]<-.25,1,1)*(~((V[:,2]>.1)&(np.abs(V[:,0])<.16)&(V[:,1]<1)))
    co=lambda V,N:sua(np.sin(np.linalg.norm(V-[0,.5,-.14],axis=1)*30),.25,.4)*(V[:,2]<-.26)
    s.cuerpo(s.pel,rel=pelusa,borde=suma(s.claro_cara(1.7,1.7),s.panza_(.13),s.oido()),borde2=dentro(s.bo,.012),borde3=lambda V,N:np.where(V[:,2]<-.24,np.where(V[:,1]<1.05,co(V,N),ti(V,N)),ti(V,N)))
    s.mechones('moflete',[((k*.35,1.36-.06*i,.04),(k,-.1-.35*i,-.1),.13,.046,.1) for k in(1,-1) for i in(0,1,2)],s.lz,'head')
    s.lengua();s.colmillos([(.072,.060,.022),(.028,.024,.015)]);s.colmillos([(.055,.036,.015)],True);s.mirada('fiero','#a4d820',T('lino','#3c2c68','#2c2050'),hue='v',claro='#f8f878',ceja='#2c1814',grueso=.032);s.nariz('#d8586c',(.046,.030,.028))
    mo=T('lino','#40307c','#302460','#f08020',rel=.5,esc=.05);Lm=s.sk[1:3];x,y,z,r=s.oj
    s.concha('antifaz',T('lino','#3c2c68','#2c2050',rel=.45,esc=.045),Lm,lambda V:np.minimum(np.minimum(V[:,1]-1.405,1.60-V[:,1]),np.where(V[:,2]>0,np.hypot(np.abs(V[:,0])-x-.004,(V[:,1]-y)*1.1)-.088,1)),.004,.008,800,'head',.0085,1.2)
    s.chaleco(mo,.48,1.03,.40,.76);s.pantalon(T('lino','#34286c','#281e54','#f08020',rel=.5,esc=.05),.19);na=T('lino','#f87820','#dc5c10','#ffe0a0',rel=.45,esc=.05);s.faja(na);s.bufanda(na,punta=1)
    ve=T('lino','#f0e8d8','#d8ccb4',rel=.45,esc=.045);[s.aro2('br'+q,ve,s.m-s.dm*.06,s.dm,.080,.055,'arm_'+q,k,na) for q,k in(('L',1),('R',-1))]
    s.garrap(T('hueso','#fff6e0',rug=.25));ac=ACE(s)
    for q in'LR':  # garras de acero
        c,k=s.mano_(q);d=A_([k*.05,-.55,.84]);G=[tubo([c+[j*.036,.0,.035],c+[j*.036,-.03,.10],c+A_([j*.040,0,0])+d*.22],[.013,.012,.001],7,arr=(1,0,0)) for j in(-1,0,1)];s.pieza('zarpa'+q,une(*G),ac,s.rig('arm_'+q),120)
    s.fin()
# ------------------------------------------------------------------ panda luchador
def f_bandu():
    s=base('bandu','#fbf8f2','#ffffff','#26222c',1.10,panza=(.275,.26,.24),pecho=(.21,.15),brazo=(.095,.082),mano=.080,pierna=(.125,.105),pie=(.108,.078,.140),muñeca=(.47,.46,.09),codo=(.41,.66,0),cuello=.13);T=s.T
    s.craneo_((.365,.31,.32),mej=(.235,1.32,.07,.185,.155,.18),hoc=(1.315,.125,.090,.12,.235),cuello=.13);s.orejas('redonda',(.285,1.72,-.03),1.05);s.boca('simpatico',w=.115,h=.036);s.cola([(0,.52,-.18),(0,.55,-.27)],[.07,.075],3)
    par=lambda V,N:sua(1-np.hypot((np.abs(V[:,0])-.165-.12*(1.50-V[:,1]))/.125,(V[:,1]-1.465)/.145),0,.05)*(V[:,2]>.1);ore=lambda V,N:(V[:,1]>1.60)*sua(np.hypot(np.abs(V[:,0])-.0,V[:,1]-1.46),.335,.345)*(np.abs(V[:,0])>.17);bra=lambda V,N:np.maximum(sua(np.hypot(V[:,0]/.215,(V[:,1]-.60)/.215),1,1.06)*(V[:,1]>.45)*(V[:,1]<1.02),sua(V[:,1],.40,.38)*(V[:,2]>-.3))
    s.cuerpo(s.pel,rel=pelusa,borde2=dentro(s.bo,.012),borde3=suma(par,ore,bra));s.lengua();s.colmillos([(.050,.022,.016)])
    s.mirada('simpatico','#6c3c1c',T('pelaje','#26222c',rel=.4),x=.158,y=1.475,r=.092,claro='#c88844',ceja='#26222c');s.nariz('#1c1418',(.050,.034,.030))
    ro=T('lino','#e8342c','#c42420','#ffd048',rel=.45,esc=.05);s.diadema(ro,1.665);s.faja(ro,.53,.046,.09);pa=T('lino','#f4ecdc','#dccfb8','#e8342c',rel=.5,esc=.05);s.pantalon(pa,.20,.54,.020)
    s.aro_('rosario',MAD(s),.985,.020,.045,h='body',tris=60);R=s.radio(.965,0);s.pieza('cuentas',une(*[bola((( (r:=s.radio(.98,a)+.040))*np.sin(a),.985-.055*np.cos(a),r*np.cos(a)),[.034]*3,10,7) for a in np.linspace(0,2*pi,18,endpoint=False)]),T('laca','#9c5420','#7c3c14',rug=.2),s.rig('body'),900)
    # caña de bambú con hojas
    ba=T('goma','#84c840','#64a42c',rug=.3);c,k=s.mano_('R');d=A_([-.12,.80,.55]);d/=np.linalg.norm(d);W=s.rig('arm_R');G=[]
    for i in range(6):a=c+d*(-.30+.155*i);G.append(tubo([a,a+d*.012,a+d*.075,a+d*.143,a+d*.155],[.037,.031,.029,.031,.037],12,arr=(1,0,0)))
    s.pieza('bambu',une(*G),ba,W,520);s.mechones('hojas',[(c+d*.60,(-.5,.8,.4),.20,.040,.2),(c+d*.62,(.4,.9,.3),.19,.038,.2),(c+d*.35,(-.9,.4,.3),.17,.036,.2),(c+d*.62,(0,.7,1),.17,.036,.2)],T('goma','#5cb034','#44902a','#a4e060',rug=.4),'arm_R',plano=.2);s.fin()
# ------------------------------------------------------------------ rey león
def f_leonzo():
    s=base('leonzo','#fcb440','#fff2d4','#a0501c',1.06,pelo2='#f09824',panza=(.225,.235,.195),pecho=(.185,.15),brazo=(.082,.070),mano=.075);T=s.T
    s.craneo_((.325,.29,.30),mej=(.205,1.32,.06,.165,.14,.17),hoc=(1.315,.130,.092,.14,.225));s.orejas('redonda',(.25,1.69,-.01),.85);s.boca('serio',w=.125,h=.030)
    s.cola([(0,.50,-.14),(.03,.32,-.38),(.06,.36,-.64),(.04,.62,-.76)],[.045,.038,.034,.03],14,.01)
    s.cuerpo(s.pel,rel=pelusa,borde=suma(s.claro_cara(1.35,1.5),s.panza_(.14),s.oido()),borde2=dentro(s.bo,.012));m1=T('pelaje','#c8641c','#a84c10','#f09030',rel=.6,rug=.85);m2=T('pelaje','#e8882c','#c86818','#ffc458',rel=.6,rug=.85)
    for j,(mt,R,z,l,n,w,at) in enumerate(((m1,1.0,-.10,.23,17,.105,-.25),(m2,1.0,.03,.17,17,.090,.05),(m1,.78,-.20,.21,13,.105,-.75),(m2,.45,-.26,.17,8,.105,-1.1))):
        L=[]
        for a in np.linspace(0,2*pi,n,endpoint=False)+j*.17:u=A_([np.sin(a),np.cos(a),0]);p=A_([0,1.44,z])+u*[.315*R,.275*R,0];L.append((p,u+[0,0,at],l*(1+.25*max(0,-u[1])),w,.10))
        s.mechones('melena%d'%j,L,mt,'head',tris=850,plano=.40)
    s.mechones('pompon',[((.04,.60,-.76),(np.sin(a)*.6,.9,np.cos(a)*.6),.15,.045,0) for a in np.linspace(0,2*pi,6,endpoint=False)],m1,'tail');s.mechones('barbita',[((x,1.165,.30),(x*2,-1,.35),.13,.040,0) for x in(-.05,0,.05)],m1,'head')
    s.lengua();s.colmillos([(.060,.046,.019)]);s.mirada('serio','#e08c14',s.pel,claro='#ffe468',ceja='#a0501c',grueso=.032);s.nariz('#8c3c2c',(.050,.034,.030));or_=ORO(s);s.corona(or_,y=1.70,R=.165,h=.15)
    ro=T('lana','#d82838','#b01c2c','#f8d060',rel=.5,esc=.05);s.capa_(ro,met=or_);ar=T('pelaje','#fffaf0','#e8dcc8',rel=.8);s.mechones('armiño',[(((s.radio(1.0,a)+.02)*np.sin(a),1.03,(s.radio(1.0,a)+.02)*np.cos(a)),(np.sin(a),-.75,np.cos(a)),.13,.058,.1) for a in np.linspace(.55,2*pi-.55,15)],ar,'body');s.cinto(T('cuero','#7c3c1c','#5c2810',rug=.5),or_);s.falda_('faldon',T('lino','#d82838','#b01c2c','#f8d060',rel=.45,esc=.05),.52,.30,.045,.018,9,.012,.012,420);[s.aro2('br'+q,or_,s.m-s.dm*.05,s.dm,.080,.035,'arm_'+q,k) for q,k in(('L',1),('R',-1))]
    p,d=s.palo('R',or_,(.30,.42),.020,(.12,.85,.45),'cetro');W=s.rig('arm_R');s.pieza('cetroc',une(bola(p,[.036]*3,12,8),pon(torneado([(.020,0),(.055,.03),(.066,.075),(.055,.095)],20),p,d),*[pon(tubo([(.066*np.sin(a),.075,.066*np.cos(a)),(.085*np.sin(a),.13,.085*np.cos(a)),(.02*np.sin(a),.215,.02*np.cos(a))],.012,6,arr=(np.cos(a),0,-np.sin(a))),p,d) for a in np.arange(4)*pi/2]),or_,W,420);s.luz(bola(p+d*.125,[.056]*3,14,10),'arm_R','#ff4050',.6);s.garrap(T('hueso','#fff6e0',rug=.25));s.fin()
# ------------------------------------------------------------------ conejo karateka
def f_saltarin():
    s=base('saltarin','#fbf7f4','#fcb8c4','#c8c0cc',1.13,panza=(.190,.22,.175),pecho=(.155,.135),brazo=(.074,.064),mano=.070,pierna=(.115,.088),pie=(.090,.068,.185));T=s.T
    s.craneo_((.325,.285,.295),mej=(.205,1.31,.07,.170,.140,.17),hoc=(1.305,.110,.080,.11,.235));s.orejas('larga');s.boca('gruñon',y=1.245,w=.090,h=.020);s.cola([(0,.50,-.17),(0,.53,-.24)],[.07,.085],3)
    s.cuerpo(s.pel,rel=pelusa,borde=s.oido(),borde2=dentro(s.bo,.012));s.mechones('copete',[((x,1.73,.08),(x*4,.7,.6),.12,.038,.2) for x in(-.04,.0,.04)],s.T('pelaje','#fbf7f4','#e8e0e4',rel=.5),'head')
    s.paletas(.026,.056);s.mirada('gruñon','#e0344c',s.pel,claro='#ff98a0',ceja='#6c6074',grueso=.032);s.nariz('#f0788c',(.034,.026,.024));bi=T('hueso','#ffffff',rug=.4);s.pieza('bigotes',une(*[tubo([(k*.10,1.30+.02*i,s.zf(k*.10,1.30+.02*i)-.005),(k*.25,1.31+.045*i,.33),(k*.37,1.30+.07*i,.26)],[.006,.005,.002],5) for k in(1,-1) for i in(-1,0,1)]),bi,s.rig('head'),120)
    gi=T('lino','#f4f0e8','#dcd6cc','#3c64b8',rel=.55,esc=.05);s.chaleco(gi,.44,1.02,.38,.70,.018,.014,x=.30);s.pantalon(gi,.17,.56,.024);s.faja(T('lino','#2c2830','#1c1a20',rel=.45,esc=.045),.53,.040);s.diadema(T('lino','#e8342c','#c42420',rel=.45,esc=.05),1.62)
    ve=T('lino','#f0e0c4','#d4c0a0',rel=.45,esc=.045);[s.aro2('br'+q,ve,s.m-s.dm*.02,s.dm,.078,.050,'arm_'+q,k) for q,k in(('L',1),('R',-1))]
    c,k=s.mano_('R');d=A_([-.10,-.25,.95]);d/=np.linalg.norm(d);W=s.rig('arm_R');t=np.linspace(0,1,16);s.pieza('zanahoria',tubo([c+d*(-.12+.52*x) for x in t],np.interp(t,[0,.12,.5,1],[.045,.066,.050,.004])*(1+.06*(np.arange(16)%3==0)),12,arr=(1,0,0)),T('cuero','#ff8420','#e86810',rug=.45,rel=.3),W,240);s.mechones('hojas',[(c-d*.12,-d+A_([.45*np.sin(a),.45*np.cos(a),0]),.20,.030,0) for a in np.arange(5)*1.26],T('goma','#5cb834','#449024','#a4e060',rug=.4),'arm_R');s.fin()
# ------------------------------------------------------------------ oso mielero
def f_melosin():
    s=base('melosin','#a86030','#f0c890','#5c2c14',1.08,panza=(.285,.265,.25),pecho=(.21,.15),brazo=(.095,.082),mano=.080,pierna=(.125,.105),pie=(.108,.078,.140),muñeca=(.47,.46,.09),codo=(.41,.66,0),cuello=.13);T=s.T
    s.craneo_((.355,.30,.315),mej=(.23,1.32,.07,.18,.15,.18),hoc=(1.315,.140,.098,.14,.235),cuello=.13);s.orejas('redonda',(.29,1.66,-.02),1.);s.boca('simpatico',w=.120,h=.038);s.cola([(0,.52,-.18),(0,.55,-.28)],[.07,.075],3)
    s.cuerpo(s.pel,rel=pelusa,borde=suma(s.claro_cara(1.12,1.25),s.panza_(.17),s.oido()),borde2=dentro(s.bo,.012),borde3=s.fuera(.46,.08));s.lengua();s.colmillos([(.055,.026,.017)]);s.mirada('simpatico','#5c3414',s.pel,claro='#d89c4c',ceja='#5c2c14',grueso=.034);s.nariz('#2c1814',(.054,.038,.034))
    # tarro de miel por sombrero, con la miel chorreando
    H=s.rig('head');y=1.665;ti=T('goma','#e8843c','#c8642c','#ffd888',rug=.35);R=.225;s.pieza('tarro',torneado([(R*.95,y-.02),(R*1.10,y+.02),(R*1.16,y+.10),(R*1.10,y+.18),(R*.94,y+.215),(R*.98,y+.24),(R*1.02,y+.255),(R*.98,y+.275),(R*.5,y+.27),(.001,y+.27)],40),ti,H,560)
    mi=T('goma','#ffb41c','#f09408',rug=.08);an=[0,.55,1.2,2.,2.9,3.7,4.5,5.4,5.9];s.pieza('miel',une(torneado([(R*1.03,y+.262),(R*1.08,y+.285),(R*.9,y+.318),(R*.45,y+.345),(.001,y+.352)],40),*[tubo([(R*.98*np.sin(a),y+.285,R*.98*np.cos(a)),(R*1.14*np.sin(a),y+.255,R*1.14*np.cos(a)),(R*1.22*np.sin(a),y+.16,R*1.22*np.cos(a)),(R*1.21*np.sin(a),y+.20-l,R*1.21*np.cos(a))],[.036,.040,.032,.036],10,arr=(np.cos(a),0,-np.sin(a))) for a,l in zip(an,(.12,.20,.10,.18,.11,.16,.2,.10,.17))]),mi,H,900)
    cb=T('lino','#d83c30','#b42c24','#f8cc50',rel=.5,esc=.05);s.chaleco(cb,.46,1.0,.36,.60,x=.30);or_=ORO(s);[s.pieza('boton%d'%i,bola((-.115+.03*i,.60+.10*i,s.zf(-.115+.03*i,.60+.10*i,s.bt)+.036),(.024,.024,.014),10,7),or_,s.rig('body'),60) for i in range(3)]
    p,d=s.palo('R',MAD(s),(.20,.36),.022,(.12,.55,.80));W=s.rig('arm_R');t=np.linspace(0,1,25);s.pieza('cazo',pon(torneado([(.001,-.10)]+[((.045+.052*np.sin(pi*(.10+.85*x)))*(1-.24*((i//2)%2)),-.10+.20*x) for i,x in enumerate(t)]+[(.001,.102)],26),p,d),MAD(s),W,700);s.pieza('miel2',une(pon(torneado([(.075,.0),(.102,.02),(.100,.07),(.060,.110),(.001,.118)],24),p,d),tubo([p+[0,-.06,0],p+[0,-.13,.01],p+[0,-.20,.01]],[.030,.022,.030],9,arr=(0,0,1))),mi,W,300);s.garrap(T('hueso','#4c2c1c',rug=.3));s.fin()
# ------------------------------------------------------------------ mono bromista
def f_bananin():
    s=base('bananin','#8c5028','#f4c898','#4c2410',1.12,panza=(.205,.225,.185),pecho=(.165,.14),brazo=(.072,.064),mano=.076,pierna=(.105,.085),pie=(.098,.066,.155),muñeca=(.47,.38,.09),codo=(.38,.60,0));T=s.T
    s.craneo_((.315,.285,.295),mej=(.185,1.30,.09,.155,.125,.16),hoc=(1.290,.165,.105,.12,.215));s.orejas('redonda',(.365,1.46,-.02),1.0);s.boca('travieso',y=1.245,w=.150,h=.040)
    s.cola([(0,.50,-.14),(.03,.34,-.36),(.08,.40,-.62),(.14,.68,-.74),(.16,.92,-.62),(.12,.96,-.48),(.10,.84,-.46)],[.045,.040,.037,.034,.032,.030,.026],22,.01)
    ca=lambda V,N:np.maximum(sua(.145-np.hypot(np.abs(V[:,0])-.105,(V[:,1]-1.47)*.95),0,.012),s.claro_cara(1.15,1.25)(V,N))*(V[:,2]>.08)*(V[:,1]>1.06)
    s.cuerpo(s.pel,rel=pelusa,borde=suma(ca,s.panza_(.13),s.oido(),lambda V,N:sua(V[:,1],.40,.37)*(np.abs(V[:,0])>.33)*(V[:,2]>-.2),lambda V,N:sua(V[:,1],.13,.11)*(V[:,2]>-.2)),borde2=dentro(s.bo,.012));s.lengua();s.colmillos([(.028,.030,.026),(.080,.028,.022),(.120,.022,.016)]);s.mirada('travieso','#7c4818',T('cuero','#f4c898','#e4b080',rug=.6),x=.118,y=1.475,r=.090,claro='#dca050',ceja='#4c2410')
    H=s.rig('head');s.pieza('narinas',une(*[bola((k*.024,1.352,s.zf(k*.024,1.352)),(.011,.009,.008),8,6) for k in(1,-1)]),T('laca','#5c2c18'),H,60);go=T('lino','#2c84d8','#1c64b0','#f8d048',rel=.5,esc=.05);Lm=s.sk[1:2]
    s.concha('gorra',go,Lm,lambda V:V[:,1]-1.645+.14*np.clip(-V[:,2],0,.4),.026,.012,520,'head',.011);L=[]
    for t in np.linspace(0,1,7):L.append([((.205+.05*t)*np.sin(a)*1.05,1.665-.030*t-.05*np.sin(a)**2*t,.205+(.27*t)*np.cos(a)**.7+.05*(np.cos(a)-1)) for a in np.linspace(-1.35,1.35,17)])
    g=anillos(L,False);n=np.cross(g[0][17*3+8]-g[0][17*2+8],g[0][17*2+9]-g[0][17*2+8]);o=s.pieza('visera',g if n[1]>0 else gira(g),T('lino','#f8d048','#e0b028',rel=.45,esc=.05),H,190);modif(o,'SOLIDIFY',thickness=.018,offset=0);aplica(o);s.pieza('botong',bola((0,1.785,-.01),(.028,.018,.028),10,7),T('lino','#f8d048'),H,60)
    # camiseta de rayas, bandolera y plátanos
    s.concha('camiseta',T('lino','#f8f0e0','#e4d8c4','#2c84d8',rel=.4,esc=.05),s.Lt_()+[p for h,p in s.q if h=='arm_'],lambda V:np.minimum(np.minimum(V[:,1]-.52,1.03-V[:,1]),.30-np.abs(V[:,0])),.014,.012,1100,borde=lambda V,N:sua(np.sin(V[:,1]*62),.0,.2));s.pantalon(T('lino','#4c5c94','#3c4a7c','#e8e0d0',rel=.5,esc=.05),.22,.55);cu=T('cuero','#9c6430','#7c4820','#e0b060',rug=.5)
    P=[]
    for a in np.linspace(0,2*pi,40,endpoint=False):x=np.sin(a);y=.76+.24*x*-1;r=s.radio(y,a)+.026;P.append((r*np.sin(a),y,r*np.cos(a)))
    s.pieza('bandolera',tubo(P,.026,8,True,arr=(-.7,.7,0),plano=.5),cu,s.rig('body'),300);s.pieza('bolso',caja_((.275,.50,.03),.050,.095,.080,.4),cu,s.rig('body'),170);s.pieza('hebb',bola((.330,.49,.03),(.014,.022,.022),8,6),ORO(s),s.rig('body'),40)
    pl=T('goma','#ffdc34','#f4c01c','#6c4c14',rug=.35);W=s.rig('arm_R');c,k=s.mano_('R')
    def banana(c,rot,L=.32):
        a=np.linspace(-.95,.95,13);u,v=A_(rot[0],float),A_(rot[1],float);return tubo([c+u*L*.55*np.sin(x)+v*L*.42*(1-np.cos(x)) for x in a],np.interp(np.abs(a),[0,.6,.85,.95],[.044,.038,.020,.013]),8,arr=tuple(np.cross(u,v)))
    g=[banana(c+[j*.045,.0,.04],((0,.55,.84),(0,-.84,.55) if 0 else (0,.84,-.55))) for j in(-1,0,1)];o=s.pieza('platanos',une(*g),pl,W,400);n=len(g[0][0]);t=np.abs(np.linspace(-1,1,n//8+0)).repeat(8);t=np.resize(np.r_[t,np.ones(n)],n);bordea(o,np.tile(sua(t,.88,.95),3)[:len(o.data.vertices)]);s.pieza('platanob',banana(A_([.27,.60,.05]),((0,.9,.3),(1,0,0)),.24),pl,s.rig('body'),120);s.fin()
# ------------------------------------------------------------------ mapache chatarrero
def f_mapachin():
    s=base('mapachin','#8c94a4','#f4f0ec','#2c2c38',1.12,panza=(.220,.235,.195),pecho=(.17,.14),brazo=(.078,.068),mano=.074);T=s.T
    s.craneo_((.345,.285,.30),mej=(.235,1.31,.05,.185,.145,.17),hoc=(1.300,.105,.080,.15,.235));s.orejas('punta',((.225,1.62,-.03),(.31,1.80,-.05)),1.);s.boca('gruñon',w=.100,h=.026)
    s.cola([(0,.50,-.14),(-.05,.42,-.38),(-.14,.60,-.60),(-.20,.92,-.64),(-.18,1.16,-.60)],[.06,.105,.14,.13,.03],16);D=lambda V:np.linalg.norm(V-[0,.5,-.14],axis=1);ani=lambda V,N:sua(np.sin(D(V)*38),.0,.15)*(V[:,2]<-.24)*(V[:,1]<1.25)
    mas=lambda V,N:sua(1-np.hypot((np.abs(V[:,0])-.17)/.175,(V[:,1]-1.455+.22*(np.abs(V[:,0])-.12))/.095),0,.05)*(V[:,2]>.0)*(V[:,1]>1.1)
    s.cuerpo(s.pel,rel=pelusa,borde=suma(s.claro_cara(1.55,1.4),lambda V,N:sua(1-np.hypot((np.abs(V[:,0])-.17)/.19,(V[:,1]-1.545)/.08),0,.08)*(V[:,2]>.05),s.panza_(.13),s.oido()),borde2=dentro(s.bo,.012),borde3=suma(mas,ani,s.fuera(.52,.16)));dk=T('pelaje','#2c2c38',rel=.5);n=len(s.Q)
    s.mechones('moflete',[((k*.36,1.35-.055*i,.02),(k,-.1-.35*i,-.1),.14,.048,.1) for k in(1,-1) for i in(0,1,2)],s.lz,'head');s.mechones('puntac',[(s.Q[-3],(.3*np.sin(a),1,.3*np.cos(a)),.16,.05,0) for a in np.arange(5)*1.26],dk,'tail')
    s.colmillos([(.055,.040,.016)],True);s.mirada('gruñon','#e8b01c',dk,claro='#fff070',ceja='#e8e4e0');s.nariz('#1c1418',(.040,.030,.028))
    # olla por casco, chaleco de bolsillos y trastos
    ac=T('hierro','#a8b0bc','#7c8494',rug=.34,rel=.3);H=s.rig('head');y=1.635;R=.265;s.pieza('olla',torneado([(R*.90,y+.0),(R*1.06,y-.005),(R*1.09,y+.010),(R*1.0,y+.025),(R*1.0,y+.17),(R*.94,y+.20),(R*.5,y+.215),(.001,y+.218)],40),ac,H,420);s.pieza('mangoo',une(tubo([(-R*.95,y+.13,-.02),(-R*1.25,y+.145,-.05),(-R*2.0,y+.19,-.11)],[.022,.018,.026],9,arr=(0,1,0)),bola((R*1.0,y+.12,0),[.026]*3,8,6)),T('cuero','#3c2c28',rug=.45),H,130)
    na=T('lino','#f08428','#d06814','#f8e4a0',rel=.5,esc=.05);s.chaleco(na,.48,1.0,.40,.62);cu=T('cuero','#6c4424','#4c2c14','#d0a050',rug=.5);s.cinto(cu,ORO(s),.54);[s.pieza('bols%d'%k,caja_((k*.175,.51,.150),.052,.030,.052,.4),cu,s.rig('body'),110) for k in(1,-1)]
    # llave inglesa y tapa de cubo
    or_=T('hierro','#e88c30','#b86418',rug=.35);p,d=s.palo('R',or_,(.16,.34),.026,(.10,.62,.75));W=s.rig('arm_R');x=np.cross(d,[1.,0,0]);x/=np.linalg.norm(x);s.pieza('llave',une(*[tubo([p-d*.02,p+x*sg*.075+d*.045,p+x*sg*.078+d*.120,p+x*sg*.040+d*.165],[.040,.036,.032,.020],8,arr=(1,0,0)) for sg in(1,-1)]),or_,W,230)
    W=s.rig('arm_L');c=(s.m+s.dm*.06)+A_([.09,0,.05]);n_=A_([.62,0,.78]);s.pieza('tapa',pon(torneado([(.235,-.030),(.252,-.022),(.250,-.004),(.215,.004),(.205,.018),(.165,.022),(.155,.036),(.09,.044),(.001,.050)],40),c,n_,(0,1,0)),ac,W,420);s.pieza('asa',pon(tubo([(-.055,.04,0),(-.05,.085,0),(.05,.085,0),(.055,.04,0)],.014,8,arr=(0,0,1)),c,n_,(0,1,0)),ac,W,90);s.garrap(T('hueso','#4c4450',rug=.3));s.fin()
# ------------------------------------------------------------------ castor constructor
def f_castorin():
    s=base('castorin','#a4602c','#f0cc98','#4c2814',1.10,panza=(.255,.25,.225),pecho=(.19,.145),brazo=(.085,.074),mano=.076,pie=(.108,.066,.165),muñeca=(.46,.44,.09),codo=(.39,.64,0));T=s.T
    s.craneo_((.335,.285,.30),mej=(.225,1.30,.07,.185,.145,.17),hoc=(1.310,.140,.092,.12,.235));s.orejas('redonda',(.295,1.60,-.05),.72);s.boca('simpatico',w=.120,h=.038)
    s.mus('tail',C_((0,.42,-.18),(0,.24,-.36),.07,.06,.04),E_((0,.20,-.60),(.165,.042,.26),.05));s.Q=None
    re=lambda V,N:(V[:,2]<-.36)*(V[:,1]<.45)*1.;rc=lambda P:np.where(P[...,2]<-.40,-.006*(np.abs(np.sin(P[...,0]*48+P[...,2]*38))*np.abs(np.sin(P[...,0]*48-P[...,2]*38))),pelusa(P))
    s.cuerpo(s.pel,rel=rc,relc=pelusa,borde=suma(s.claro_cara(1.25,1.3),s.panza_(.16),s.oido()),borde2=dentro(s.bo,.012),borde3=suma(re,s.fuera(.46,.12)));s.lengua();s.paletas(.034,.082);s.mirada('simpatico','#6c3c14',s.pel,claro='#e0a050',ceja='#4c2814');s.nariz('#2c1814',(.050,.036,.032))
    # casco de obra, chaleco reflectante, martillo y tablón
    am=T('goma','#ffcc20','#f0ac10',rug=.22);H=s.rig('head');Lm=s.sk[1:2];s.concha('casco',am,Lm,lambda V:V[:,1]-1.650,.034,.014,520,'head',.011);R=s.radio(1.65,0,s.bk)+.03;s.pieza('ala',torneado([(R*.94,1.660),(R*1.24,1.638),(R*1.26,1.648),(R*1.0,1.676)],40),am,H,200);s.pieza('nervios',une(*[tubo([(x,1.65+.150*np.cos(a)*(1-abs(x)*.8),-.01+.290*np.sin(a)) for a in np.linspace(-1.50,1.50,18)],.020,7,arr=(1,0,0)) for x in(-.07,0,.07)]),am,H,330)
    s.concha('chaleco',T('lino','#ff8420','#e8680c','#f4ff70',rel=.45,esc=.05),s.Lt_()+[p for h,p in s.q if h=='arm_'],lambda V:np.minimum(np.minimum(np.minimum(V[:,1]-.48,1.0-V[:,1]),np.where(V[:,2]>0,np.abs(V[:,0])-.055,1)),.285-np.abs(V[:,0])),.016,.013,1200,borde=lambda V,N:np.maximum(sua(.022-np.abs(V[:,1]-.60),0,.004),sua(.022-np.abs(np.abs(V[:,0])-.135),0,.004)));cu=T('cuero','#7c4820','#5c3010','#e0b060',rug=.5);s.cinto(cu,ORO(s),.52)
    p,d=s.palo('R',MAD(s),(.20,.36),.025,(.10,.72,.62));W=s.rig('arm_R');x=np.cross(d,[1.,0,0]);x/=np.linalg.norm(x);s.pieza('mazo',pon(torneado([(.001,-.155),(.070,-.155),(.082,-.145),(.082,-.10),(.064,-.09),(.064,.09),(.082,.10),(.082,.145),(.070,.155),(.001,.155)],24),p,x,d),ACE(s),W,300)
    W=s.rig('arm_L');c,k=s.mano_('L');s.pieza('tablon',pon(caja_((0,0,0),.070,.024,.40,.35),c+[.02,.02,.0],(.25,.25,.95),(0,1,0)),T('madera','#d8a05c','#b47c3c',rel=.6,esc=.16),W,140);s.garrap(T('hueso','#4c2c1c',rug=.3));s.fin()
# ------------------------------------------------------------------ minotauro aprendiz
def f_torete():
    s=base('torete','#8c4c28','#e8bc90','#3c1c10',1.05,panza=(.255,.25,.225),pecho=(.24,.165),brazo=(.102,.084),mano=.084,pierna=(.125,.100),pie=(.095,.085,.125),muñeca=(.50,.45,.09),codo=(.45,.67,0),cuello=.145,dp=2);T=s.T
    s.craneo_((.335,.295,.30),mej=(.195,1.30,.10,.165,.135,.17),hoc=(1.285,.160,.110,.16,.225),cuello=.14);s.orejas('lado',((.29,1.53,-.03),(.50,1.50,.0)));s.boca('gruñon',y=1.215,w=.135,h=.024)
    s.mus('head',E_((.058,1.33,.40),(.024,.030,.04),.010,1,1));s.cola([(0,.52,-.18),(.03,.34,-.40),(.05,.30,-.62),(.06,.46,-.76)],[.040,.032,.028,.024],12,.01)
    s.cuerpo(s.pel,rel=pelusa,borde=suma(s.claro_cara(1.1,1.3),s.oido()),borde2=dentro(s.bo,.010),borde3=lambda V,N:sua(V[:,1],.145,.130)*(V[:,2]>-.2)*1.)
    ne=T('pelaje','#4c2814','#341808','#7c4420',rel=.6);s.mechones('flequillo',[((x,1.735-.3*x*x,.10-.6*abs(x)),(x*2.5,-.10,1),.17,.056,.45) for x in np.linspace(-.17,.17,6)]+[((x,1.74,-.02),(x*2,.6,.5),.14,.05,.3) for x in(-.09,0,.09)],ne,'head');s.mechones('pompon',[((.06,.44,-.76),(.5*np.sin(a),1,.5*np.cos(a)),.15,.042,0) for a in np.arange(6)*1.05],ne,'tail');s.mechones('pecho',[((x,.93-.4*abs(x),s.zf(x,.90-.4*abs(x),s.bt)-.01),(x*2,-1,.6),.11,.04,.1) for x in(-.09,-.03,.03,.09)],ne,'body')
    s.colmillos([(.095,.045,.020)],True);s.mirada('fiero','#e84820',s.pel,y=1.50,r=.092,claro='#ffc040',ceja='#3c1c10',grueso=.036);or_=ORO(s);H=s.rig('head');y=1.235;s.pieza('aro',tubo([(.050*np.sin(a),1.262-.055+.055*np.cos(a),s.zf(0,1.30)+.016) for a in np.linspace(0,2*pi,24,endpoint=False)],.011,8,True,arr=(0,0,1)),or_,H,170)
    ho=T('hueso','#f8ecd0','#d8c098','#4c3828',rug=.35)
    for k in(1,-1):
        Q,R=perfil([(k*.24,1.66,-.03),(k*.44,1.70,-.02),(k*.56,1.85,.03),(k*.50,2.04,.08)],[.078,.068,.046,.003],20);o=s.pieza('cuerno%d'%k,tubo(Q,R*(1+.05*(np.arange(20)%4==0)),14,arr=(0,0,1)),ho,H,260);n=len(o.data.vertices)//14;bordea(o,np.repeat(sua(np.linspace(0,1,n),.72,.95),14)[:len(o.data.vertices)])
        s.pieza('anillac%d'%k,tubo([(k*.36,1.678,-.025),(k*.395,1.685,-.024)],[.082,.080],16,arr=(0,0,1)),or_,H,90)
    cu=T('cuero','#6c3c1c','#4c2810','#d8a048',rug=.5,rel=.4);s.falda_('faldon',T('lino','#c83c2c','#a42c20','#f8cc50',rel=.5,esc=.05),.52,.27,.055,.020,9,.014,.013,480);s.cinto(cu,or_,.54,.050);P=[]
    for a in np.linspace(0,2*pi,40,endpoint=False):y=.78-.22*np.sin(a);r=s.radio(y,a)+.024;P.append((r*np.sin(a),y,r*np.cos(a)))
    s.pieza('correa',tubo(P,.034,8,True,arr=(-.7,.7,0),plano=.45),cu,s.rig('body'),320);[s.aro2('br'+q,cu,s.m-s.dm*.06,s.dm,.096,.050,'arm_'+q,k,or_) for q,k in(('L',1),('R',-1))]
    k=1;s.pieza('hombrera',torneado([(.150,.0),(.158,.012),(.145,.06),(.100,.105),(.001,.125)],30),ACE(s),s.rig('arm_L'),240);o=s.pr[-1][0];V=verts(o);d=A_([.62,.78,0]);V=pon((V,None,None),A_([.245,.835,0]),d)[0];o.data.vertices.foreach_set('co',b2(V).ravel());s.pieza('pinchosh',une(*[tubo([A_([.245,.835,0])+d*.09+e*.06,A_([.245,.835,0])+d*.20+e*.11],[.026,.001],8,arr=(0,0,1)) for e in(A_([0,0,1.]),A_([0,0,-1.]),A_([.78,-.62,0])*.9)]),or_,s.rig('arm_L'),90)
    s.hacha_('R',MAD(s),ACE(s),or_);s.fin()
if __name__=='__main__':globals()['f_'+sys.argv[1]]()
