# Motor de los demonios animales: anatomía real del animal + piel, pelaje, huesos, cuernos, alas y adornos hechos en Blender.
# La forma y los pesos salen de `volcado/<animal>.json` (ver vuelca.mjs); el esqueleto y las animaciones, del diseño clásico.
from demonios import *
import json,fiera as fi
from demonios import _m,_q
from fiera import _malla as _malla_,_caja as _caja_
from pelos import _hex
from demonios import Demonio,Fiera
from fiera import tubo,vetas,ruido,corta
VOL=os.environ.get('VOLCADO',os.path.dirname(os.path.abspath(__file__))+'/../obra/volcado')+'/'
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/((b-a) or 1e-9),0,1))
mezcla=lambda a,b,t:'#%02x%02x%02x'%tuple(int(round(x)) for x in np.clip(np.array(_hex(a),float)*(1-t)+np.array(_hex(b),float)*t,0,255))
claro=lambda c,t:mezcla(c,'#ffffff',t)
oscuro=lambda c,t:mezcla(c,'#060405',t)
def craneo_c():
    """Calavera de carnívoro: arcos anchos, hocico corto y mandíbula fuerte."""
    q=[E((0,.26,-.12),(.50,.46,.60),.2),C((0,.12,.25),(0,-.16,1.30),.40,.21,.22,(.95,.92,1)),C((.24,.44,.40),(.50,.26,.24),.09,.12,.09,m=1),C((.56,-.02,-.25),(.52,-.04,.45),.10,.09,.08,m=1),C((.52,-.04,.42),(.26,-.16,1.0),.10,.09,.10,m=1),C((0,.62,-.55),(0,.60,.05),.07,.06,.10),
       E((.40,.14,.44),(.19,.18,.20),.05,1,1),E((0,.0,1.42),(.13,.13,.18),.05,0,1),E((.46,.08,-.10),(.14,.20,.24),.06,1,1),E((0,-.46,.75),(.17,.18,.65),.06,0,1)]
    return q,[C((.44,-.12,-.10),(.40,-.56,.0),.11,.12,.08,m=1),C((.40,-.56,.0),(.10,-.62,1.08),.13,.09,.08,m=1),E((0,-.62,1.10),(.18,.10,.14),.08)],[((.34,.14,.44),.085)]
def craneo_r():
    """Calavera de roedor: redonda, de hocico fino."""
    q=[E((0,.24,-.10),(.52,.46,.60),.2),C((0,.14,.30),(0,-.12,1.35),.38,.15,.22,(.90,.95,1)),C((.52,-.04,-.20),(.48,-.06,.45),.09,.08,.08,m=1),C((.48,-.06,.42),(.20,-.12,.95),.09,.08,.10,m=1),C((.24,.42,.40),(.46,.26,.26),.08,.10,.09,m=1),
       E((.40,.14,.40),(.19,.18,.20),.05,1,1),E((0,.0,1.42),(.10,.10,.14),.05,0,1),E((0,-.40,.75),(.14,.14,.5),.06,0,1)]
    return q,[C((.42,-.12,-.08),(.36,-.48,.0),.10,.11,.08,m=1),C((.36,-.48,.0),(.07,-.50,1.02),.12,.085,.08,m=1)],[((.34,.14,.40),.09)]
def craneo_a():
    """Calavera de ave: cuencas enormes y pico aparte."""
    q=[E((0,.20,-.10),(.52,.48,.58),.2),C((0,.10,.25),(0,.02,.75),.40,.26,.2,(.95,1,1)),C((.20,.46,.38),(.46,.32,.20),.08,.11,.09,m=1),E((.42,.14,.34),(.20,.20,.21),.05,1,1)]
    return q,[C((.34,-.16,.0),(.12,-.24,.72),.09,.08,.08,m=1)],[((.35,.14,.34),.10)]
for f in(craneo_c,craneo_r,craneo_a):setattr(cz,f.__name__,f)
NAR={'craneo_':(-.42,2.05),'craneo_c':(-.14,1.48),'craneo_r':(-.12,1.48),'craneo_a':(.02,.98)}
g2=lambda P:np.stack([P[:,0],P[:,2],-P[:,1]],1)
def densa(V,F,lm,cb):
    """Parte cada triángulo en cuatro curvando el punto medio según las normales."""
    n=np.zeros_like(V);c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);[np.add.at(n,F[:,i],c) for i in range(3)];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);u,iv=np.unique(e,axis=0,return_inverse=True);iv=iv.ravel();a,b=u[:,0],u[:,1];d=V[b]-V[a];ok=((n[a]*n[b]).sum(1)>.5)[:,None];M=(V[a]+V[b])/2+ok*(n[a]*(d*n[a]).sum(1,keepdims=True)-n[b]*(d*n[b]).sum(1,keepdims=True))/-8*-1;k=len(F);m=iv.reshape(3,k).T+len(V)
    return np.r_[V,M],np.r_[np.c_[F[:,0],m[:,0],m[:,2]],np.c_[F[:,1],m[:,1],m[:,0]],np.c_[F[:,2],m[:,2],m[:,1]],m],np.r_[lm,(lm[a]+lm[b])/2],np.r_[cb,cb[a]&cb[b]]
RAP_=bool(os.environ.get('RAPIDO'))
BOLA_=np.asarray(bola([0,0,0],[1,1,1],18,12)[0])
ROEDORES='conejo liebre ardilla marmota liron raton musarana castor coipu almizclera hamster gigante'.split()
PICOS={**dict.fromkeys('buho lechuza busardo halcon milano gaviota'.split(),'gancho'),**dict.fromkeys('ciguena garza martin carpintero'.split(),'daga'),**dict.fromkeys('urraca paloma gallo gallina pavo pintada urogallo'.split(),'corto'),**dict.fromkeys('cisne oca pato'.split(),'pala')}
class Bestia(Demonio):
    def __init__(s,id):
        s.v=d=json.load(open(VOL+id+'.json'));s.A=d['A'];d['a']['roedor']=id in ROEDORES;Fiera.__init__(s,'demonio_'+id);g=s.g;s.H_={};s.Hj={n:s.B[n][:3,3].copy() for n in s.N};s.lado=None;s.nom=id;s.gato=s.A['base'][1] in('cat','lynx') or id in('gato','persa','siames','noruego','montes','lince','zorro','vibora','culebra','rana','ranita','lagarto','boer','cabra','salamandra');s.k0=k=d['k0'];s.y00=d['suelo'];s.H=d['H']*k;s.hd=HD
        f=s.f=lambda p:(lambda q:np.stack([-q[...,2],q[...,1]-s.y00,q[...,0]],-1)*k)(np.asarray(p,float));a=d['a']
        s.a={n:f(a[n]) for n in('eyes','ears','head','nose','nape','hips','chest','jaw','neck','tail','feet') if a.get(n) and np.size(a[n])%3==0};A_=s.a;s.a.setdefault('ears',np.zeros((0,3)));s.patas=[f(l) for l in a.get('legs',[]) if np.ndim(l)==2]
        s.hc=np.linalg.norm(A_['head']-A_['nose']);s.U=s.hc;s.up=max([p[1] for p in A_['ears']]+[A_['eyes'][0][1]])
        # soldar, y quitar las láminas de pelo sueltas
        P=f(np.array(d['P']).reshape(-1,3));J=np.array(d['J']).reshape(-1,4);W=np.array(d['W'],float).reshape(-1,4);W/=np.maximum(W.sum(1,keepdims=True),1e-9);C_l=np.array(d['col']).reshape(len(P),-1)[:,:3]@[.35,.5,.15];F=np.array(d['I']).reshape(-1,3);key=np.round(P/k*2e4).astype(np.int64);dom=J[np.arange(len(J)),W.argmax(1)];key=np.c_[key,dom*(1 if d['exotico'] else 0)];s.abanico=[];s.rigido=bool(d['exotico']) and not d['vuela']
        if d['exotico']:
            cj={}
            for j_ in range(len(d['piv'])):
                q=P[dom==j_]
                if len(q):cj.setdefault((len(q),*np.round(np.r_[q.min(0),q.max(0)]/k*50).astype(int)),[]).append(j_)
            pl_=[g_ for g_ in cj.values() if len(g_)>7]
            if pl_:
                s.abanico=[(j_,P[dom==j_]) for j_ in pl_[0]];F=F[~np.isin(dom[F],pl_[0]).any(1)]
        _,pr,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();F=inv[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];P,J,W,C_l=P[pr],J[pr],W[pr],C_l[pr];cs=np.array(d['cosas'])[pr]>0;cb=np.array(d['cab'])[pr]>0
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
        if s.abanico:
            u_,iv_=np.unique(F,return_inverse=True);P,J,W,C_l,cs,cb=P[u_],J[u_],W[u_],C_l[u_],cs[u_],cb[u_];F=iv_.reshape(-1,3)
        n=len(P);e=np.r_[F[:,[0,1]],F[:,[1,2]]];_,co=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);cu=np.bincount(co[F[:,0]],minlength=co.max()+1);s.comp=co;s.cuenta=cu;F=F[cu[co[F[:,0]]]>=(40 if not d['exotico'] else 0)]
        
        T_=P[F];ar=np.linalg.norm(np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]),axis=1)/2;s.bigo=[];fuera=np.zeros(co.max()+1,bool);act=np.unique(co[F[:,0]])
        for c_ in (act if not d['exotico'] and id!='murcielago' and len(act)<900 else []):
            v=np.where(co==c_)[0]
            if len(v)>1500 or cs[v].any():continue
            Q=P[v];o_=Q.mean(0);a_=Q[np.argmax(((Q-o_)**2).sum(1))];b_=Q[np.argmax(((Q-a_)**2).sum(1))];L=np.linalg.norm(a_-b_)
            if ar[co[F[:,0]]==c_].sum()<.16*L*L and L>.02*s.H*0+1e-6:
                fuera[c_]=True
                if cb[v].mean()>.6:s.bigo.append((a_,b_) if abs(a_[0])<abs(b_[0]) else (b_,a_))
        F=F[~fuera[co[F[:,0]]]];s.X0=P;s.F0=F;s.lum=C_l;s.W0=np.zeros((n,s.M));np.add.at(s.W0,(np.arange(n)[:,None],J),W);s.cosas=cs;s.cabv=cb
        s.kd=KD_(n);[s.kd.insert(Vector(x),i) for i,x in enumerate(P)];s.kd.balance()
        s.cab='H%d'%int(np.argmax(s.W0[[i for e_ in A_['eyes'] for _,i,_ in s.kd.find_n(Vector(e_),30)]].sum(0)))
        dq=[np.linalg.norm(s.Hj[h]-A_['jaw'])+(9 if h==s.cab or abs(s.Hj[h][0])>.02*s.H or s.Hj[h][1]>s.Hj[s.cab][1] else 0) for h in s.N];s.qj=s.N[int(np.argmin(dq))] if min(dq)<s.hc*.7 and not d['exotico'] else None
        s.J.update({NK:A_['chest']*.45+A_['nape']*.55,TM:(A_['chest']+A_['hips'])/2,PV:A_['hips'],HD:A_['head']});s.O=A_['head'].copy();u=A_['nose']-A_['head'];th=math.atan2(-u[1],u[2]);c_,s_=np.cos(th),np.sin(th);s.RG=np.array([[1,0,0],[0,c_,-s_],[0,s_,c_]]);s.P=lambda x,y,z:s.O+s.RG@np.array([x,y,z],float)*s.U
        s.yc=A_['chest'][1];s.py=.2*s.H;s.hx=.12*s.H;s.adj=.2*s.H;fi.YK[0]=.45*s.H;s.ojos_=[];nd=A_['nape'];ax=(A_['head']-nd);ax=ax/np.linalg.norm(ax);s.lado=lambda X:(X-nd)@ax;s.dir_=ax;s.dat=(.06*s.H,.04*s.H,.08*s.H,3)
    def pesa(s,V,tau=.035,quita=()):
        V=np.asarray(V,float);W=np.zeros((len(V),s.M));e2=(.012*s.H)**2
        for i,x in enumerate(V):
            if s.rigido:W[i]=s.W0[s.kd.find(Vector(x))[1]];continue
            for _,k,d in s.kd.find_n(Vector(x),8):W[i]+=s.W0[k]/(d*d+e2)*(.02 if x[0]*s.X0[k,0]<0 and abs(x[0])>.02*s.H else 1)
        W/=W.sum(1,keepdims=True);W[W<.02]=0;return W/W.sum(1,keepdims=True)
    def fijo(s,p):
        """Pesos de un solo punto para que una pieza dura se mueva entera."""
        w=s.pesa(np.array([p]))[0];return lambda V:np.tile(w,(len(V),1))
    def toca(s,o,d):
        d=np.array(d,float);d/=np.linalg.norm(d);h=s.b.ray_cast(Vector(o),Vector(d));return (np.array(h[0]),np.array(h[1])) if h[0] is not None else (None,None)
    def lomo(s,z,x=0.):p,n=s.toca([x,9.,z],[0,-1,0]);return p
    def linea(s,z0,z1,n,x=0.):return [p for z in np.linspace(z0,z1,n) for p in[s.lomo(z,x)] if p is not None]
    # ---------------------------------------------------- piel
    def cuerpo(s,mat,pat=None,pat2=None,luz=None,tris=(6600,3600),forma=None,quita=None):
        X=s.X0.copy()
        if forma:X=forma(X)
        s.X=X;F=s.F0;fc=s.cabv[F].all(1);cs=s.cosas[F].any(1);q=(quita(X)[F].any(1) if quita else np.zeros(len(F),bool));out=[]
        for nom,m,t,e in(('cuerpo',~fc&~cs&~q,tris[0],1.),('cabeza',fc&~cs&~q,tris[1],1.7)):
            if m.sum()<20:continue
            u,iv=np.unique(F[m],return_inverse=True);V,G_=X[u],iv.reshape(-1,3);lm=s.lum[u];cb_=s.cabv[u];nf=len(G_);V,G_,lm,cb_=densa(V,G_,lm,cb_);V,G_,lm,cb_=densa(V,G_,lm,cb_) if nf<28000 and nom=='cuerpo' and not RAP_ else (V,G_,lm,cb_);o=s.pieza(nom,(V,G_.tolist(),_caja_(V,G_)),mat,lambda Y:s.pesa(Y),min(t,int(m.sum()*.8)),e);nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);nn=nn.reshape(-1,3);nn=g2(nn);s.l_=lm
            for f_,k in((pat,'borde'),(pat2,'borde2'),(luz,'luz')):
                if f_:bordea(o,np.clip(f_(V,nn),0,1),k)
            out.append((V,nn,G_,cb_))
        if luz:LUZ.append(1)
        s.V=np.concatenate([o[0] for o in out]);s.NV=np.concatenate([o[1] for o in out]);s.Cb=np.concatenate([o[3] for o in out]);b0=0;Fs=[]
        for V,_,G_,_ in out:Fs+=(G_+b0).tolist();b0+=len(V)
        s.b=s.bt=BVHTree.FromPolygons([Vector(x) for x in s.V],Fs);s.mat_=mat;s.y0t=s.V[:,1].min();s.alt=min(1.,np.percentile(s.V[:,1],97)/(.95*s.H))
        m=s.cosas[F].any(1)
        if m.sum()>20:
            u,iv=np.unique(F[m],return_inverse=True);s.astas=(X[u],iv.reshape(-1,3))
    def _nada(s,V):return V[:,1]/s.H
    def asta(s,mat,luz=None,tris=1500):
        if not hasattr(s,'astas'):return
        V,G_=s.astas;s.pieza('astas',(V,G_.tolist(),_caja_(V,G_)),mat,s.rig(HD),min(tris,int(len(G_)*.8)),1.2)
        if hasattr(s,'cz') and s.ojos_:
            for k in(1,-1):
                m=V[:,0]*k>0
                if m.any():
                    b=s.P(k*.24,.50,-.05);q=V[m];d_=np.linalg.norm(q-b,axis=1);c=q[d_<d_.min()+.05*s.H].mean(0);s.pieza('raiz%d'%k,tubo(corta([b-(c-b)*.25,b,(b+c)/2+[0,.01*s.H,0],c,c+(c-b)*.12],9),.030*s.H,9,arr=(0,0,1)),mat,s.rig(HD),110)
        if luz:
            t=V[:,1]+np.abs(V[:,0])*.3;I=[]
            for i in np.argsort(-t):
                d=np.linalg.norm(V-V[i],axis=1)<.10*s.H
                if t[i]>=t[d].max()-1e-6 and all(np.linalg.norm(V[i]-V[j])>.11*s.H for j in I):I.append(i)
                if len(I)>=12:break
            for i in I[:12]:s.llama(V[i]-[0,.01*s.H,0],HD,2,(.05*s.H,.10*s.H),.012*s.H,luz)
    # ---------------------------------------------------- calavera
    def calavera(s,tipo,hu,di,luz,colm=.0,gr=None,abre=True):
        gr=gr or dict(craneo_r=.86,craneo_c=.98).get(tipo,1.06)
        q,j,o=getattr(cz,tipo)();E_=s.a['eyes'];ey=np.abs(E_[0][0]);e=np.array([E_[:,1].mean(),E_[:,2].mean()]);n=s.a['nose'][1:];lo=o[0][0];le=np.array([lo[1],lo[2]]);ln=np.array(NAR[tipo]);U=np.linalg.norm(n-e)/np.linalg.norm(ln-le);U=(max(U,ey/lo[0]*.80) if tipo!='craneo_a' else ey/lo[0]*1.0)*gr;ph=(lambda a,b:math.atan2(a[1],a[0])-math.atan2(b[1],b[0]))(n-e,ln-le);c_,s_=np.cos(ph),np.sin(ph);O=e-np.array([c_*le[0]-s_*le[1],s_*le[0]+c_*le[1]])*U
        s.J[HD]=np.array([0,O[0],O[1]]);s.cara(tipo,U,0,0,ph);s.ojos_=o;F=_malla_;V,G_=F(s.cz,U*.026);s.HV=V;ob=s.pieza('calavera',(V,G_.tolist(),_caja_(V,G_)),hu,s.rig(HD),2600,1.6);Q=(V-s.O)@s.RG/U;(ex,ey_,ez),_=o[0];hd_=np.exp(-(((np.abs(Q[:,0])-ex-.03)/.16)**2+((Q[:,1]-ey_)/.16)**2+((Q[:,2]-ez)/.18)**2)**2);bordea(ob,np.clip(hd_+np.exp(-((Q[:,0]/.11)**2+((Q[:,1]-ln[0]-.1)/.14)**2+((Q[:,2]-ln[1]+.12)/.26)**2)**2)*(tipo!='craneo_a'),0,1),'borde2');bordea(ob,np.clip(ruido(V/s.H*1.6,2.)*.5+.2,0,1))
        na=s.a['nape'];b=s.P(0,.12,-.30);d=b-na;s.pieza('cerviz',tubo(corta([na-d*.55,na,(na+b)/2,b],10),np.interp(np.linspace(0,1,10),[0,.45,1],[.52,.50,.34])*U*(1 if tipo!='craneo_a' else .8),14,arr=(1,0,0)),s.mat_,lambda V:s.pesa(V)*(1-ss((V-na)@d/(d@d),.2,.9))[:,None]+s.hueso(s.cab)*ss((V-na)@d/(d@d),.2,.9)[:,None],420)
        V,G_=F(s.mj,U*.026);s.pieza('quijada',(V,G_.tolist(),_caja_(V,G_)),hu,s.rig(MAND),900,1.4)
        for k in(1,-1):s.luz(bola(s.P(k*(ex-.03),ey_,ez-.05),[.075*U]*3,10,7),HD,luz,1.)
        G_=[];J_=[];sg=1
        if tipo=='craneo_':
            for k in(1,-1):G_+=[tubo([s.P(k*(.245-.013*i),-.13-.045*i,.62+i*.125),s.P(k*(.250-.013*i),-.285-.045*i,.62+i*.125)],[.064*U,.05*U],6) for i in range(6)]
            J_=[tubo([s.P(x*.055,-.60,1.90),s.P(x*.07,-.50,2.03)],[.04*U,.022*U],5) for x in(-1.5,-.5,.5,1.5)]
            if colm:G_+=[tubo([s.P(k*.10,-.36,1.75),s.P(k*.13,-.62,1.86),s.P(k*.11,-.85-colm,1.80)],np.array([.06,.05,.003])*U,7) for k in(1,-1)]
        elif tipo=='craneo_c':
            for k in(1,-1):G_+=[tubo([s.P(k*x,y,z),s.P(k*x*1.02,y-h,z+.02)],[r*U,.003],6) for x,y,z,h,r in((.17,-.26,1.28,.42+colm,.075),(.27,-.28,1.02,.16,.06),(.31,-.27,.82,.20,.07),(.34,-.25,.60,.16,.07))];J_+=[tubo([s.P(k*x,y,z),s.P(k*x*1.02,y+h,z+.02)],[r*U,.003],6) for x,y,z,h,r in((.15,-.54,1.14,.32,.065),(.24,-.53,.90,.14,.055),(.30,-.52,.66,.16,.06))]
            G_+=[tubo([s.P(x*.06,-.30,1.42),s.P(x*.06,-.42,1.44)],[.03*U,.004],5) for x in(-1,1)]
        elif tipo=='craneo_r':
            for k in(1,-1):G_.append(tubo([s.P(k*.055,-.20,1.36),s.P(k*.06,-.36,1.45),s.P(k*.05,-.50,1.38) if s.nom=='castor' else s.P(k*.05,-.74-colm,1.36)],np.array([.075,.07,.02])*U,8,plano=.7,arr=(1,0,0)));J_.append(tubo([s.P(k*.05,-.50,1.0),s.P(k*.05,-.30,1.16),s.P(k*.045,-.16,1.18)],np.array([.06,.055,.015])*U,7))
        if G_:s.pieza('dsup',une(*G_),di,s.rig(HD),len(G_)*22)
        if J_:s.pieza('dinf',une(*J_),di,s.rig(MAND),len(J_)*22)
        if abre and s.qj:s.muerde(s.P(.0,-.12,-.05),**MORDE)
    # ---------------------------------------------------- cara viva
    def miradas(s,luz,n=2,r=None,ceja=None):
        E_=s.a['eyes'];hc=s.hc;d=s.v['a'];r=r or max((d.get('radioOjo') or 0)*s.k0*1.1,hc*.075);r=min(r,hc*.10) if s.nom not in PICOS else max((d.get('radioOjo') or 0)*s.k0*1.13,abs(E_[0][0])*.24);L=[];s.r_ojo=r
        ps=[(E_[0]*[0,1,1]+[abs(E_[0][0]),0,0],1.)]
        for e in range(1,n//2):p0=ps[0][0];ps.append((p0+np.array([-p0[0]*.13*e,hc*(.06+.17*e if e%2 else -.02-.13*e),hc*(.20-.17*e)]),.70-.04*e))
        for p,w in ps:
            dos={}
            for k in(1,-1):
                q,nn=s.toca(p*[k,1,1]+np.array([k*hc*1.5,hc*.04,hc*.10]),[-k,-.02,-.06])
                if q is None or abs(q[0])<abs(p[0])*.35 or np.linalg.norm(q-p*[k,1,1])>hc*.3:h_=s.b.find_nearest(Vector(p*[k,1,1]));q,nn=np.array(h_[0]),np.array(h_[1]);nn=nn*(1 if nn@(q-s.a['head'])>0 else -1)
                dos[k]=(q,nn*(1 if nn[0]*k>=-.05 else -1))
            if np.abs(dos[1][1]-dos[-1][1]*[-1,1,1]).max()>.25:  # un lado mal medido: se copia el otro en espejo
                k=1 if dos[1][1][2]>dos[-1][1][2] else -1;dos[-k]=tuple(v*[-1,1,1] for v in dos[k])
            for k in(1,-1):
                q,nn=dos[k];R=r*w;c_=q-nn*R*.66
                hu=HD
                if s.nom in('babosa','caracol') and w==1.:c0=np.array([k*.209,.49,1.025 if s.nom=='babosa' else .759])*s.H;hu=s.fijo(c0);nn=np.array([k*.30,.12,.94]);R=.046*s.H;c_=c0+[0,.008*s.H,.008*s.H];q=c_+nn*R  # en la punta de la antena, y se mueve con ella
                if s.nom in PICOS and w==1.:c_=p*[k,1,1];q=c_+nn*R
                s.luz(bola(c_,[R]*3,12,8),hu,luz,.95);gz=nn*.75+np.array([0,-.10,.70]);gz/=np.linalg.norm(gz);s.luz(bola(c_+gz*R*.80,[R*.20 if s.gato else R*.36,R*.70 if s.gato else R*.36,R*.32],8,6),hu,'#140406',.05)
                f=np.array([0,0,1.])-nn*nn[2];f/=np.linalg.norm(f)+1e-9;u=np.cross(nn,f)*(1 if np.cross(nn,f)[1]>0 else -1)
                for sg,g_,mt in((1,.62,ceja),(-1,.40,ceja)):
                    P_=[c_+f*R*1.25*np.cos(t)*(1.12)+u*sg*R*(.92*np.sin(t)+(.12 if sg<0 else -.10))+u*sg*R*(-.42*np.cos(t) if sg>0 else 0)+nn*R*(.62+.30*np.sin(t)) for t in np.linspace(.0,pi,9)];s.pieza('parp%d'%len(s.pr),tubo(P_,np.interp(np.linspace(0,1,9),[0,.5,1],[.12,.30,.12])*R*(1.2 if sg>0 else .7),7),mt or s.mat_,s.rig(hu),90,1.3)
        if n%2:
            p=s.lomo(E_[0][2]*.8+s.a['head'][2]*.2)
            if p is not None:q,nn=s.toca(p+[0,hc,hc*.5],[0,-1,-.5]);q,nn=(p,np.array([0,1,.2])) if q is None else (q,nn);s.luz(bola(q,[r*1.25,r*.8,r*.8],12,8),HD,luz,1.);s.pieza('aro3',tubo([q+nn*r*.12+np.array([np.cos(t)*r*1.5,0,0])+np.cross(nn,[1,0,0])*np.sin(t)*r*1.05 for t in np.linspace(0,2*pi,14,endpoint=False)],r*.32,6,True),ceja or s.mat_,s.rig(HD),120)
    def bigotes(s,mat):
        B=sorted(s.bigo,key=lambda q:-np.linalg.norm(q[0]-q[1]))[:14]
        if B and s.hc:s.pieza('bigotes',une(*[tubo([a,(a+b)/2+[0,.01*s.H,0],b],[.0022*s.H,.0018*s.H,.0005*s.H],3,arr=(0,1,.1)) for a,b in B]),mat,s.rig(HD),14*len(B))
    def pico(s,tipo,mat,calv):
        """Vaina del pico: sigue el pico del animal, con gancho, filo o espátula según la especie."""
        gan,an,al,lar={'gancho':(.62,1.05,1.25,1.12),'daga':(.05,.95,1.,1.18),'corto':(.28,1.1,1.15,1.15),'pala':(-.05,1.25,.95,1.10)}[tipo];E_=np.abs(s.a['eyes'][0]);tip=s.a['nose'].copy();c=s.cabv&(s.X0[:,2]>E_[2]);Q=s.X0[c];tip=Q[np.argmax(Q[:,2])]*[0,1,1]
        if calv:b=s.P(0,.04,.80);w0,h0=.27*s.U,.21*s.U;tip=np.array([0,b[1]+(tip[1]-b[1])*.7,max(tip[2],b[2]+.75*s.U)])
        else:
            z0=E_[2]+.25*E_[0]
            for z in np.linspace(E_[2],tip[2],24):
                m=np.abs(Q[:,2]-z)<.03*s.H
                if m.sum()>4 and np.abs(Q[m][:,0]).max()<E_[0]*.80:z0=z;break
            m=np.abs(Q[:,2]-z0)<.04*s.H;w0=min(np.abs(Q[m][:,0]).max(),E_[0]*.8);y=Q[m][:,1];w0=min(w0,E_[0]*.55);h0=min(np.ptp(y)/2,w0*1.05);b=np.array([0,np.median(y),z0-.02*s.H])
        d=tip-b;L=d*lar;n=12;up=[];lo=[]
        for t in np.linspace(0,1,n):
            f=(1-t)**(.62 if tipo!='pala' else .30)*(1-.0*t)+.02;c_=b+L*t+[0,h0*.35*np.sin(pi*t)*(tipo=='gancho')-gan*h0*1.6*max(0,t-.55)**1.5*3.2,0];up.append([c_+np.array([np.sin(a)*w0*an*f,np.cos(a)*h0*al*f*(1. if np.cos(a)>0 else .30),0]) for a in np.linspace(0,2*pi,16,endpoint=False)])
            c2=b+L*t*.86-[0,h0*(.42+.10*t),0];lo.append([c2+np.array([np.sin(a)*w0*an*.86*f,np.cos(a)*h0*f*(.22 if np.cos(a)>0 else .62),0]) for a in np.linspace(0,2*pi,16,endpoint=False)])
        g=lambda A:anillos(A[::-1]);s.pieza('pico',g(up),mat,s.rig(HD),420,1.5);s.pieza('picob',g(lo),mat,s.rig(MAND if s.qj else HD),260,1.3);p=b+L*.22+[0,h0*al*.45,0]
        for k in(1,-1):s.pieza('nariz%d'%k,bola(p+[k*w0*an*.62,0,0],[w0*.10,h0*.09,abs(L[2])*.05+1e-3],8,6),s.T('goma','#0c0808',mugre=0),s.rig(HD),30)
    def colmillos(s,di,c):
        hc=s.hc;qu,ho=s.a['jaw'],s.a['nose'];l=min(c*hc*1.3+hc*.08,hc*.5);df=c>.25 and not s.v['a'].get('roedor');G_=[]
        if s.v['a'].get('roedor'):
            for k in(1,-1):
                p,_=s.toca(ho+[k*hc*.055,-hc*.26,hc*2],[0,0,-1])
                if p is None or abs(p[2]-ho[2])>hc*.12:p,_=s.toca(ho+[k*hc*.045,-hc*2,-hc*.13],[0,1,0])
                if p is None or abs(p[1]-ho[1])>hc*.6:p=np.array(s.b.find_nearest(Vector(ho+[k*hc*.045,-hc*.2,-hc*.1]))[0])
                p=p-[0,-hc*.03,hc*.03];G_.append(tubo(corta([p,p+[0,-l*.5,l*.10],p+[-k*hc*.01,-l*1.05,-l*.02]],8),np.interp(np.linspace(0,1,8),[0,.6,1],[1,.9,.25])*hc*.055,8,plano=.6,arr=(1,0,0)))
            s.pieza('colmillos',une(*G_),di,s.rig(HD),44*len(G_));return
        for f_,w,arr in(((.72,1.,0),(.5,.6,0),(.88,.55,0)) if df else ((.84,1.,1),(.62,.6,1),(.46,.45,1),(.72,.75,0),(.52,.45,0))):
            b=qu+(ho-qu)*f_;b=b-[0,hc*(.10 if arr else .20),0]
            for k in(1,-1):
                p=None
                for e in(0,.08,.16,.24):
                    p,_=s.toca(b+[k*hc*2,e*hc,0],[-k,0,0])
                    if p is not None and abs(p[0])<abs(s.a['eyes'][0][0])*1.2:break
                    p=None
                if p is None:continue
                p=p-[k*hc*.055,0,0];sg=-1 if arr else 1;G_.append(tubo(corta([p,p+[k*l*(.34 if df else .10),sg*l*.5*w,l*(.06 if arr else .2)],p+[k*l*(.40 if df else .03),sg*l*w*1.05,l*(-.10 if arr else .22)]],7),np.interp(np.linspace(0,1,7),[0,.5,1],[1,.8,.03])*hc*.042*(.6+.5*w)*(1+c*1.6)*(.8 if not df else 1),8))
        if G_:s.pieza('colmillos',une(*G_),di,s.rig(HD),44*len(G_))
    def sienes(s,k):
        E_=s.a['eyes'][0];O_=s.a['ears'];z=E_[2]+((O_[0][2] if len(O_) else s.a['head'][2])-E_[2])*.72;x=k*abs(E_[0])*.62;p,_=s.toca([x,s.up+s.hc*3,z],[0,-1,0]);return p if p is not None and p[1]<s.up+s.hc*.45 else np.array([x,E_[1]+s.hc*.22,z])
    def cuernos(s,tipo,mat,luz=None,g=1.,calv=False):
        K=s.hc*1.5*g;G_=[];pun=[]
        F_={'carnero':([(0,0,0),(-.14,.22,.12),(-.42,.16,.30),(-.50,-.16,.42),(-.26,-.36,.50),(.02,-.26,.58),(.06,-.04,.66),(-.10,.04,.72)],1.7,14),'toro':([(0,0,0),(-.04,.08,.34),(.06,.26,.70),(.28,.66,.74),(.40,.86,.62)],1.5,5),'cabra':([(0,0,0),(.02,.32,.06),(-.20,.68,.16),(-.62,.86,.26),(-.95,.76,.30)],1.25,11),'recto':([(0,0,0),(.10,.34,.08),(.04,.70,.12),(.16,1.08,.05)],1.05,8),'lira':([(0,0,0),(.0,.34,.26),(-.10,.70,.30),(-.02,1.05,.10),(.02,1.30,.16)],1.2,12)}
        L=[F_['cabra'],F_['toro']] if tipo=='corona' else [F_[tipo]]
        for k in(1,-1):
            o=s.sienes(k) if not calv else s.P(k*.26,.52,.02);o=o-[0,s.hc*.06,0]
            for j,(pts,r,an) in enumerate(L):
                q=corta([o+np.array([k*z*K+(k*j*.03*K),y*K,x*K-j*.12*K]) for x,y,z in pts],34);t=np.linspace(0,1,34);rr=np.interp(t,[0,.15,.6,1],[1.,.98,.62,.05])*K*.085*r*(1-.2*j)*(1+.12*np.abs(np.sin(t*an*pi)));G_.append(tubo(q,rr,11,arr=(0,0,1) if tipo in('toro',) or j else (1,0,0)));pun.append(q[-1])
        s.pieza('cuernos',une(*G_),mat,s.rig(HD),520*len(L),1.25)
        if luz:
            for p in pun:s.llama(p-[0,.01*s.H,0],HD,3,(.06*s.H,.12*s.H),.016*s.H,luz)
        s.puntas=pun
    # ---------------------------------------------------- fuego
    def llama(s,p,h,n,L,r,cols,sep=None,d=(0,1,-.35)):
        d=np.array(d,float);sep=sep or r*.6;W=s.rig(h) if isinstance(h,str) and h==HD else (h if callable(h) else s.fijo(p))
        for i,(c,k,f) in enumerate(cols):
            G_=[]
            for _ in range(max(1,int(round(n*(1.3-.3*i))))):
                l=s.rg.uniform(*L)*k;a=s.rg.normal(0,sep,3);b=np.array(p)+s.rg.uniform(-1,1,3)*[sep,0,sep];u=d+s.rg.normal(0,.12,3);u/=np.linalg.norm(u);G_.append(tubo([b,b+u*l*.35+a,b+u*l*.70-a*.8,b+u*l],np.array([.75,1,.55,.02])*r*(.55+.45*k),5,arr=(1,0,0)))
            if i==0 or i==2:s.lig.add(len(s.luces)) if i==2 else None
            s.luz(une(*G_),W,c,f)
    def crin(s,cols,z0=None,z1=None,n=15,L=.24,m=2):
        A_=s.a;z0=A_['chest'][2]-.10*s.H if z0 is None else z0;z1=A_['nape'][2]+s.hc*.3 if z1 is None else z1;P_=s.linea(z0,z1,n)
        for i,(c,k,f) in enumerate(cols):
            G_=[[],[]]
            for a,p in enumerate(P_):
                e=np.sin(pi*(a+.8)/(len(P_)+.6))
                for u in range(m):l=s.rg.uniform(.6,1.1)*L*s.H*k*(.55+.6*e);b=p+[s.rg.normal(0,.014*s.H),-.02*s.H,s.rg.normal(0,.012*s.H)];w=s.rg.normal(0,.022*s.H,3);G_[(a+u)%2].append(tubo([b,b+[w[0],l*.32,-l*.10],b+[-w[0]*.6,l*.60,-l*.34],b+[w[1]*.6,l*.98,-l*.80]],np.array([.7,1,.62,.02])*.030*s.H*(.5+.5*k),5,arr=(1,0,0)))
            for u in(0,1):
                if G_[u]:
                    if u:s.lig.add(len(s.luces))
                    s.luz(une(*G_[u]),lambda V:s.pesa(V),c,f)
    def zcola(s):
        t=s.a['tail'];m=(s.V[:,2]<t[2]-.02*s.H)&(s.V[:,1]>.18*s.H);return np.where(m)[0]
    def cola_fuego(s,cols,n=26,L=.22):
        I=s.zcola()
        if not len(I):return
        for i,(c,k,f) in enumerate(cols):
            G_=[[],[]]
            for a,j in enumerate(s.rg.choice(I,int(n*(1.1-.2*i)))):p=s.V[j]-s.NV[j]*.01*s.H;l=s.rg.uniform(.6,1.1)*L*s.H*k;w=s.rg.normal(0,.02*s.H,3);u=s.NV[j]*.45+[0,.45,-.80];u/=np.linalg.norm(u);G_[a%2].append(tubo([p,p+u*l*.35+w,p+u*l*.7-w,p+u*l],np.array([.7,1,.6,.02])*.028*s.H*(.5+.5*k),5,arr=(1,0,0)))
            for u in(0,1):
                if u:s.lig.add(len(s.luces))
                s.luz(une(*G_[u]),lambda V:s.pesa(V),c,f)
    def patas_fuego(s,cols):
        for p in s.a['feet'][:4]:s.llama(p*[1,0,1]+[0,.085*s.H,-.035*s.H],None,3,(.09*s.H,.17*s.H),.017*s.H,cols,.022*s.H)
    # ---------------------------------------------------- partes
    def garras_(s,mat,g=1.):
        for p in s.a['feet'][:4]:
            w=.032*s.H*g;G_=[]
            for d in(-1,0,1):
                q,_=s.toca(p*[1,0,1]+[d*w*.75,w*.75,.3*s.H],[0,0,-1]);b=(q if q is not None and abs(q[2]-p[2])<.14*s.H else p*[1,0,1]+[d*w*.75,w*.9,.045*s.H])-[0,0,w*.35];G_.append(tubo([b,b+[d*w*.2,w*.45,w*1.0],b+[d*w*.35,w*.1,w*1.9],[b[0]+d*w*.45,.002,b[2]+w*2.4]],np.array([.42,.42,.26,.02])*w,7))
            s.pieza('garra%d'%len(s.pr),une(*G_),mat,s.fijo(p+[0,.02*s.H,.02*s.H]),120)
    def puas_(s,n,mat,g=1.,luz=None):
        A_=s.a;G_=[];z0,z1=A_['hips'][2]-.12*s.H,A_['nape'][2]-s.hc*.15
        for e in range(n):
            u=e/max(1,n-1);al=s.H*(.09+.15*np.sin(pi*(.15+.75*u)))*s.rg.uniform(.8,1.2)*g
            for k in((0,1,-1) if e%2 or n<9 else (0,)):
                p=s.lomo(z0+(z1-z0)*u+k*.01*s.H,k*.055*s.H)
                if p is None or p[1]<.4*s.H*s.alt:continue
                q=.58 if k else 1.;G_.append(tubo([p-[0,.02*s.H,0],p+[k*al*.16,al*.5*q,-al*.14*q],p+[k*al*.42,al*q,-al*.60*q]],np.array([1,.72,.03])*.024*s.H*(.75 if k else 1.1),7))
        if not G_:return
        if luz:s.luz(une(*G_),lambda V:s.pesa(V),luz,.5)
        else:s.pieza('puas',une(*G_),mat,lambda V:s.pesa(V),26*len(G_),1.2)
    def costillar(s,hu,n=7,z=(.10,.62)):
        """Costillas a la vista sobre los flancos."""
        A_=s.a;a,b=A_['hips'],A_['chest'];G_=[];ph=[]
        for t in np.linspace(z[0]+.12,z[1]+.16,n):
            zc=a[2]+(b[2]-a[2])*t
            p0=s.lomo(zc)
            if p0 is None:continue
            yb,_=s.toca([0,-1,zc],[0,1,0]);yc=p0[1]*.55+(yb[1] if yb is not None else .5*s.H)*.45;h=p0[1]-yc
            for k in(1,-1):
                Q=[]
                for an in np.linspace(.42,2.35,9):
                    d=np.array([k*np.sin(an),np.cos(an),0]);q,nn=s.toca(np.array([0,yc,zc-.05*s.H*np.sin(an)])+d*3*s.H,-d)
                    if q is not None and np.linalg.norm(q[:2]-[0,yc])<.33*s.H:Q.append(q-d*.002*s.H)
                if len(Q)>5:G_.append(tubo(corta(Q,12),np.interp(np.linspace(0,1,12),[0,.5,1],[.017,.016,.007])*s.H,7));ph.append(Q)
        if G_:s.pieza('costillas',une(*G_),hu,lambda V:s.pesa(V),70*len(G_),1.2)
        c0=a[2]+(b[2]-a[2])*.18;c1=a[2]+(b[2]-a[2])*.80;return lambda V,N:ss(V[:,2],c0,c0+.08*s.H)*(1-ss(V[:,2],c1-.06*s.H,c1))*ss(np.abs(N[:,0]),.45,.8)*ss(V[:,1],.42*s.H,.55*s.H)
    def murcielago(s,mat,hu,K):
        """Alas de membrana sobre los dos huesos de cada lado."""
        hs=s.v['huesos'];n=len(s.v['piv']);K=K*s.H
        for i in range(0,len(hs),2):
            o=s.f(hs[i]['piv']);k=-hs[i]['s'];hb,hm='H%d'%(n+i),'H%d'%(n+i+1);w=lambda x,y,z:o+np.array([k*z,y,x])*K;co=w(-.06,.34,.42);pu=[w(-.12,.66,1.30),w(-.55,.30,1.28),w(-.86,-.04,.96),w(-.88,-.14,.50)];ra=w(-.55,-.06,.06)
            s.pieza('brazo%d'%k,tubo(corta([o,w(-.08,.20,.20),co],10),np.linspace(.045,.034,10)*K,9),mat,s.rig(hb),160);cur=[corta([co,(co+p)/2+[0,.09*K,0],p],14) for p in pu];s.pieza('dedos%d'%k,une(*[tubo(c,np.linspace(.024,.006,14)*K,7) for c in cur],bola(co,[.045*K]*3,10,7)),mat,s.rig(hm),420);s.pieza('uña%d'%k,tubo([co,co+[0,.10*K,.06*K],co+[0,.15*K,.15*K]],np.array([.026,.02,.002])*K,7),hu,s.rig(hm),50)
            bo=corta([co,(co+ra)/2-[0,0,.05*K],ra],14);T_=cur+[bo];L=[]
            for e in range(len(T_)-1):
                for f_ in np.linspace(0,1,7)[:-1] if e<len(T_)-2 else np.linspace(0,1,7):
                    hu_=4*f_*(1-f_);fila=[]
                    for t in np.linspace(0,1,12):u=t*(1-.17*hu_)*13;i0=int(min(12,u));g_=u-i0;pt=lambda c:c[i0]*(1-g_)+c[i0+1]*g_;p=pt(T_[e])*(1-f_)+pt(T_[e+1])*f_;fila.append(p-[0,.05*K*hu_*t,0]+[0,.006*K*np.sin(f_*40+t*9),0])
                    L.append(fila)
            wb,wm=s.hueso(hb),s.hueso(hm)
            def W(V,ra=ra,wb=wb,wm=wm):q=ss(np.linalg.norm(V-ra,axis=1),.62*K,.0)[:,None];return wm*(1-q)+wb*q
            o_=s.pieza('memb%d'%k,anillos(L,False),mat,W,900,1.1);t=np.tile(np.linspace(0,1,12),len(L));bordea(o_,np.clip(t*1.2-.3+.3*np.sin(np.arange(len(t))*.7),0,1));modif(o_,'SOLIDIFY',thickness=.006*K,offset=0);aplica(o_)
    def aleta_(s,mat,ra,g=.26):
        A_=s.a;P_=s.linea(A_['hips'][2]-.25*s.H,A_['nape'][2],27)
        if len(P_)<8:return
        n=len(P_);al=[g*s.H*np.sin(pi*(.05+.93*i/(n-1)))*(1 if i%3==0 else .80) for i in range(n)];o=s.pieza('aleta',anillos([[p+[0,-.02*s.H+(a+.02*s.H)*t,-a*.55*t] for t in np.linspace(0,1,6)] for p,a in zip(P_,al)],False),mat,lambda V:s.pesa(V*[1,.96,1]),420);bordea(o,np.tile(np.linspace(0,1,6),n));modif(o,'SOLIDIFY',thickness=.008*s.H,offset=0);aplica(o);s.pieza('radios',une(*[tubo([p-[0,.02*s.H,0],p+[0,a*1.08,-a*.60]],[.012*s.H,.001],6) for i,(p,a) in enumerate(zip(P_,al)) if i%3==0]),ra,lambda V:s.pesa(V*[1,.96,1]),240)
    def trozo(s,m):
        F=s.F0[m];u,iv=np.unique(F,return_inverse=True);return u,iv.reshape(-1,3)
    def cabezas_(s,n,mat,pat=None,pat2=None,luz=None):
        """Cabezas gemelas abiertas en abanico desde el cuello; devuelve las transformaciones."""
        hc=s.hc;na=s.a['nape'];bi=na+[0,-hc*.2,-hc*.55];L=[];fc=s.cabv[s.F0].all(1)&~s.cosas[s.F0].any(1);u,G_=s.trozo(fc);W=s.W0[u]
        for k in((1,-1) if n>2 else (1,)):
            a,b=-k*.12*0,k*.66;R=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]])@np.array([[np.cos(k*.0),-np.sin(k*.10),0],[np.sin(k*.10),np.cos(k*.10),0],[0,0,1]]);off=np.array([k*hc*.45,-hc*.06,0]);T_=lambda X,R=R,off=off:(np.asarray(X)-bi)@R.T*.93+bi+off;V=T_(s.X[u]);kd=KD_(len(u));[kd.insert(Vector(x),i) for i,x in enumerate(V)];kd.balance();o=s.pieza('cab%d'%k,(V,G_.tolist(),_caja_(V,G_)),mat,lambda Y,kd=kd:np.array([W[kd.find(Vector(y))[1]] for y in Y]),2400,1.5);nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);nn=g2(nn.reshape(-1,3));s.l_=s.lum[u]
            for f_,nm in((pat,'borde'),(pat2,'borde2'),(luz,'luz')):
                if f_:bordea(o,np.clip(f_(s.X[u],nn),0,1),nm)
            L.append((T_,R));s.gem=getattr(s,'gem',[])+[(V,nn,(lambda Y,kd=kd:np.array([W[kd.find(Vector(y))[1]] for y in Y])),T_)]
        return L
    def colas_(s,n,mat,pat=None,pat2=None):
        t=s.a['tail'];X=s.X;m=(X[:,2]<t[2]-.01*s.H)&(X[:,1]>.18*s.H);u,G_=s.trozo(m[s.F0].all(1));L=[]
        for e in range(n-1):
            k=1 if e%2 else -1;a=k*(.42+.40*(e//2));b=.35-.16*(e//2);R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]);V=(X[u]-t)@R.T+t;W=s.W0[u];kd=KD_(len(u));[kd.insert(Vector(x),i) for i,x in enumerate(V)];kd.balance();o=s.pieza('cola%d'%e,(V,G_.tolist(),_caja_(V,G_)),mat,lambda Y,kd=kd:np.array([W[kd.find(Vector(y))[1]] for y in Y]),600);nn=np.empty(len(V)*3);o.data.vertices.foreach_get('normal',nn);nn=g2(nn.reshape(-1,3));s.l_=s.lum[u]
            for f_,nm in((pat,'borde'),(pat2,'borde2')):
                if f_:bordea(o,np.clip(f_(V,nn),0,1),nm)
            s.V=np.concatenate([s.V,V]);s.NV=np.concatenate([s.NV,nn]);s.Cb=np.concatenate([s.Cb,np.zeros(len(V),bool)])
    def cola_diablo(s,mat,pu,luz=None):
        t=s.a['tail'];H=s.H;q=corta([t+[0,0,.03*H],t+[0,-.02*H,-.2*H],t+[.05*H,.04*H,-.42*H],t+[0,.28*H,-.62*H]],22);W=s.fijo(t);s.pieza('rabo',tubo(q,np.linspace(.034,.012,22)*H,9),mat,W,300);p=q[-1];s.pieza('lanza',une(anillos([[p+np.array([np.cos(a)*r,y,np.sin(a)*r*.35])*H for a in np.linspace(0,2*pi,10,endpoint=False)] for y,r in((-.03,.008),(-.035,.05),(.0,.058),(.06,.03),(.13,.001))][::-1])),pu,W,120)
    def collar_k(s,hi,cade=True,pin=True,campana=None):
        o_=(s.O,s.J[HD]);s.O=s.J[HD]=s.a['head'];P_,c,ax=s.collar_(hi,.42,.022*s.H,1.10,'collar',300,hi if pin else None,11,.09*s.H);s.O,s.J[HD]=o_;i=int(np.argmin(P_[:,1]));b=P_[i]
        if cade:s.pieza('cadena',eslabones(np.array([b+[0,-.012*s.H-.05*s.H*j,.01*s.H*j] for j in range(5)]),.022*s.H,.0065*s.H),hi,s.fijo(b),260)
        if campana:H=s.H;p=b-[0,.03*H,0];s.pieza('campana',anillos([[p+np.array([np.sin(a)*r,-y,np.cos(a)*r*.8])*H for a in np.linspace(0,2*pi,18,endpoint=False)] for y,r in((0,.01),(.005,.045),(.09,.062),(.12,.08),(.118,.068),(.02,.03))]),campana,s.fijo(b),200)
        return P_
    # ---------------------------------------------------- pelaje
    def pelo(s,modo,a,b,g=1.):
        """modo: melena, lomo, todo, largo, lana."""
        A_=s.a;H=s.H;na,ch,hi=A_['nape'],A_['chest'],A_['hips'];s.tonos(oscuro(a,.35),mezcla(a,b,.45),80);s.tonos(a,b,80,'c',4);le=ss;zc=ch[2]
        cue=lambda V,N:(V[:,2]>zc-.22*H)&(s.lado(V)<s.hc*(.25 if not s.sin_cab else .1))&(V[:,1]>.50*H)
        fl=lambda p,n:np.array([n[0]*.7,-.55+.4*max(0,n[1]),-1.])
        if modo in('melena','todo','largo'):s.manto(cue,int(620*g),(.12*H,.21*H),None,.058*H,.36,'m',fl=fl,cae=.18);s.manto(lambda V,N:cue(V,N)&(N[:,1]>-.35),int(240*g),(.13*H,.22*H),None,.042*H,.52,'c',fl=fl,cae=.12)
        if modo in('lomo','melena','todo'):s.manto(lambda V,N:(N[:,1]>.15)&(V[:,1]>.55*H)&(V[:,2]<zc-.1*H)&(V[:,2]>hi[2]-.2*H),int(330*g),(.08*H,.16*H),None,.050*H,.34,'m',fl=lambda p,n:np.array([n[0]*.7,-.4,-1]),cae=.12)
        if modo in('todo','largo'):s.manto(lambda V,N:(~s.Cb)&(V[:,1]>.40*H)&(V[:,2]<zc),int(560*g),((.16*H,.28*H) if modo=='largo' else (.07*H,.13*H)),None,.055*H,.22,'m',fl=lambda p,n:np.array([n[0]*.4,-1.1 if modo=='largo' else -.5,-.35 if modo=='largo' else -1]),cae=.2)
        if modo=='largo':s.manto(lambda V,N:(V[:,1]<.42*H)&(V[:,1]>.20*H),int(240*g),(.10*H,.17*H),None,.045*H,.2,'c',fl=lambda p,n:np.array([n[0]*.4,-1,n[2]*.3]),cae=.1)
        s.manto(lambda V,N:(V[:,1]<.34*H)&(V[:,1]>.12*H)&(N[:,2]<-.1),int(130*g),(.05*H,.09*H),None,.032*H,.3,'m',fl=lambda p,n:np.array([0,-1,-.6]))
        I=s.zcola()
        if len(I)>30:zt=set(I.tolist());s.manto(lambda V,N:np.isin(np.arange(len(V)),I),int(220*g),(.10*H,.18*H),None,.050*H,.40,'m',fl=lambda p,n:np.array([n[0]*.4,-.25,-1]),cae=.1);s.manto(lambda V,N:np.isin(np.arange(len(V)),I),int(90*g),(.10*H,.19*H),None,.040*H,.5,'c',fl=lambda p,n:np.array([n[0]*.4,-.1,-1]),cae=.05)
    def lana(s,mat,n=130,r=.058,sel=None):
        H=s.H;I=np.where((sel or (lambda V,N:(~s.Cb)&(V[:,1]>.42*H)))(s.V,s.NV))[0];s.rg.shuffle(I);K=[];G_=[]
        for i in I:
            p=s.V[i]
            if all((p-q)@(p-q)>(r*1.05*H)**2 for q in K):
                K.append(p);R=r*H*s.rg.uniform(.8,1.2);nn=s.NV[i];u=np.cross(nn,[.3,.8,.5]);u/=np.linalg.norm(u);v=np.cross(nn,u);t=np.linspace(0,1,15);b=BOLA_.copy();th=np.arctan2(b[:,2],b[:,0]);rr=1+.05*np.sin(th*2+b[:,1]*9);G_.append((p+nn*R*.25+R*1.25*rr[:,None]*(b[:,[0]]*u+b[:,[1]]*nn*.85+b[:,[2]]*v),bola([0,0,0],[1,1,1],18,12)[1],bola([0,0,0],[1,1,1],18,12)[2]))
            if len(K)>=n:break
        s.pieza('lana',une(*G_),mat,lambda V:s.pesa(V),84*len(G_),1.0)
    # ---------------------------------------------------- adornos
    def pun_lomo(s,n,ab=.10,z=None):
        A_=s.a;z0,z1=z or (A_['hips'][2]-.06*s.H,A_['chest'][2]+.02*s.H);o=[]
        for i in range(n):
            k=1 if i%2 else -1;p=s.lomo(z0+(z1-z0)*(i+.5)/n,k*s.rg.uniform(.15,1)*ab*s.H)
            if p is not None:o.append(p)
        return o
    def setas(s,ta,luz,n=8,g=1.):
        P_=s.pun_lomo(n);T_=[];S_=[]
        for p in P_:h=s.rg.uniform(.05,.10)*s.H*g;T_.append(tubo([p-[0,.01*s.H,0],p+[p[0]*.15,h*.6,0],p+[p[0]*.2,h,-h*.1]],[h*.16,h*.12,h*.12],6));S_.append(bola(p+[p[0]*.2,h,-h*.1],[h*.6,h*.36,h*.6],10,6))
        s.pieza('tallos',une(*T_),ta,lambda V:s.pesa(V),24*len(T_));s.luz(une(*S_),lambda V:s.pesa(V),luz,.75)
    def pustulas(s,luz,n=22,r=.022):
        I=np.where((s.V[:,1]>.35*s.H*s.alt)&(~s.Cb)&(s.NV[:,1]>-.4))[0];s.rg.shuffle(I);K=[]
        for i in I:
            if all(np.linalg.norm(s.V[i]-s.V[j])>.085*s.H for j in K):K.append(i)
            if len(K)>=n:break
        G_=[bola(s.V[i],[s.rg.uniform(.6,1.3)*r*s.H]*3,9,6) for i in K];s.luz(une(*G_),lambda V:s.pesa(V),luz,.7);s.pieza('rebordes',une(*[tubo([s.V[i]+s.NV[i]*r*.15*s.H+(u*np.cos(a)+v*np.sin(a))*r*1.2*s.H for a in np.linspace(0,2*pi,9,endpoint=False)],r*.38*s.H,5,True) for i in K for u in[(lambda q:q/np.linalg.norm(q))(np.cross(s.NV[i],[.2,.5,.8]))] for v in[np.cross(s.NV[i],u)]]),s.mat_,lambda V:s.pesa(V),36*len(K))
    def cristales(s,luz,n=12,L=(.10,.24),z=None,ab=.09):s.cristal([(p-[0,.02*s.H,0],[p[0]*6/s.H+s.rg.normal(0,.15),1,-.35+s.rg.normal(0,.2)],s.rg.uniform(*L)*s.H,s.rg.uniform(.018,.032)*s.H) for p in s.pun_lomo(n,ab,z)],lambda V:s.pesa(V),luz,.45)
    def cristal(s,ps,W,color,fuerza=.4):
        n=len(s.pr);super().cristal(ps,W,color,fuerza)
    def musgo(s,a,b,n=260):s.tonos(a,b,70,'g',4,ralo=.5);s.manto(lambda V,N:(N[:,1]>.30)&(V[:,1]>.5*s.H*s.alt)&(~s.Cb),n,(.07*s.H,.15*s.H),None,.040*s.H,.3,'g',fl=lambda p,n_:np.array([n_[0]*1.4,-.6,-.6]),cae=.35)
    def grilletes(s,hi,quien=(0,1,2,3)):
        for j in quien:
            if j>=len(s.a['feet']):continue
            p=s.a['feet'][j];H=s.H;y=.13*H;R=[]
            for a in np.linspace(0,2*pi,16,endpoint=False):
                d=np.array([np.sin(a),0,np.cos(a)])
                m=(np.abs(s.V[:,1]-y)<.03*H)&(np.hypot(s.V[:,0]-p[0],s.V[:,2]-p[2])<.12*H)
                c=s.V[m].mean(0) if m.any() else p;c=np.array([c[0],y,c[2]]);R.append(c+d*(np.percentile(np.hypot(*(s.V[m]-c)[:,[0,2]].T),85) if m.any() else .04*H)*1.25)
            
            if np.ptp(np.array(R)[:,0])>.15*H:continue
            W=s.fijo(c);s.pieza('aro%d'%j,tubo(R,.013*H,7,True),hi,W,120);b=R[4 if p[0]>0 else 12];sg=np.sign(p[0]);s.pieza('cad%d'%j,eslabones(np.array([b+[sg*(.012+.006*i)*H,-.006*H-.021*H*i,.002*H*i] for i in range(5)]),.0105*H,.0032*H),hi,W,200)
    def velas(s,ce,luz,n=6):
        P_=s.pun_lomo(n,.07);G_=[]
        for p in P_:h=s.rg.uniform(.05,.11)*s.H;r=.016*s.H;G_.append(anillos([[p+np.array([np.cos(a)*q,y,np.sin(a)*q]) for a in np.linspace(0,2*pi,10,endpoint=False)] for y,q in((h,.001),(h,r*.8),(h*.9,r),(h*.3,r*1.15),(.01*s.H,r*1.7),(-.02*s.H,r*1.9))]));s.llama(p+[0,h,0],None,1,(.05*s.H,.07*s.H),.011*s.H,luz,.001,d=(0,1,0))
        s.pieza('velas',une(*G_),ce,lambda V:s.pesa(V),70*len(G_))
    def corona(s,or_,luz=None,g=1.):
        O_=(s.sienes(1)+s.sienes(-1))/2;r=min(abs(s.sienes(1)[0])*1.35*g+.012*s.H,.16*s.H);c=O_+[0,.02*s.H,0];n=30
        if s.nom=='rana':  # cabeza plana: el aro se apoya en el punto más bajo de su contorno
            y=[q[1] for q in(s.toca([np.sin(t)*r,9.,c[2]+np.cos(t)*r],[0,-1,0])[0] for t in np.linspace(0,2*pi,12)) if q is not None];c[1]=min(y)+.004*s.H
        F_=[[c+np.array([np.sin(a)*r*(1+.1*t),t*(.05+.055*(.5+.5*np.cos(a*5)))*s.H*g*1.2,np.cos(a)*r*(1+.1*t)]) for a in np.linspace(0,2*pi,n,endpoint=False)] for t in np.linspace(1,0,5)];o=s.pieza('corona',anillos(F_),or_,s.rig(HD),320);modif(o,'SOLIDIFY',thickness=.010*s.H,offset=0);aplica(o)
        if luz:s.luz(une(*[bola(c+[np.sin(a)*r*1.06,.022*s.H,np.cos(a)*r*1.06],[.012*s.H]*3,7,5) for a in np.linspace(0,2*pi,5,endpoint=False)]),HD,luz,.9)
    def placas(s,mat,n=120,L=.10,sel=None):H=s.H;s.escudos(sel or (lambda V,N:(N[:,1]>-.1)&(V[:,1]>.52*H*s.alt)&(V[:,2]<s.a['nape'][2]-.05*H)&(~s.Cb)),mat,L*H,L*.62*H,L*.80*H,.16,.22,n=n,tris=12)
    def fluye(s,mat,z0,z1,ang=1.1,off=.016,nom='manta',borde=None):s.manta(nom,mat,z0,z1,ang,off*s.H,480,ondas=.006*s.H,vuelo=.06*s.H,borde=.05,gros=.009*s.H)
    def clava(s,n,ab=.09,z=None):
        for p in s.pun_lomo(n,ab,z):d=np.array([p[0]*5/s.H+s.rg.normal(0,.2),1.,-.45+s.rg.normal(0,.25)]);yield p,d/np.linalg.norm(d)
    def flechas(s,ma,hi,pl,n=5):
        A=[];B=[];C_=[];H=s.H
        for p,d in s.clava(n):
            L=.30*H;A.append(tubo([p-d*.05*H,p+d*L],[.0065*H]*2,6,arr=(1,0,.2)));u=np.cross(d,[.3,.1,1]);u/=np.linalg.norm(u);v=np.cross(d,u)
            for w in(u,v,-u,-v):C_.append(anillos([[p+d*(L*(.72+.26*t)),p+d*(L*(.72+.26*t))+w*.026*H*np.sin(pi*min(1,.25+t*.7))] for t in np.linspace(0,1,5)],False))
        s.pieza('astiles',une(*A),ma,lambda V:s.pesa(V),28*n);o=s.pieza('emplumado',une(*C_),pl,lambda V:s.pesa(V),64*n);modif(o,'SOLIDIFY',thickness=.003*H,offset=0);aplica(o)
    def espadas(s,hi,cu,n=3):
        A=[];B=[];H=s.H
        for p,d in s.clava(n):
            u=np.cross(d,[.2,.1,1]);u/=np.linalg.norm(u);v=np.cross(d,u);L=.26*H;A.append(anillos([[p+d*y*L+(u*np.cos(a)*.022+v*np.sin(a)*.005)*H for a in np.linspace(0,2*pi,8,endpoint=False)] for y in(-.2,.3,.7,.98)]));e=p+d*L;A.append(tubo([e-u*.055*H,e+d*.012*H,e+u*.055*H],[.007*H,.010*H,.007*H],7,arr=v));B.append(tubo([e,e+d*.085*H],[.009*H]*2,7,arr=v));A.append(bola(e+d*.095*H,[.014*H]*3,8,6))
        s.pieza('hojas',une(*A),hi,lambda V:s.pesa(V),110*n);s.pieza('puños',une(*B),cu,lambda V:s.pesa(V),30*n)
    def lapidas(s,pi_,n=3,luz=None,g=1.):
        G_=[];H=s.H*g
        for p,d in s.clava(n,.05):
            u=np.array([1.,0,.15]);v=np.cross(d,u);v/=np.linalg.norm(v);q=[(-.05,-.03),(-.055,.10),(-.045,.145),(0,.165),(.045,.145),(.055,.10),(.05,-.03)];G_.append(anillos([[p+(u*x*e+d*y+v*z)*H for x,y in q] for z,e in((-.018,.9),(-.012,1),(.012,1),(.018,.9))]))
            if luz:s.luz(une(tubo([p+(d*.05+v*k*.018)*H,p+(d*.12+v*k*.018)*H],[.005*H]*2,5,arr=(0,0,1)) if 0 else tubo([p+(d*.05+v*.018)*H,p+(d*.125+v*.018)*H],[.005*H]*2,5,arr=u),tubo([p+(d*.098-u*.024+v*.018)*H,p+(d*.098+u*.024+v*.018)*H],[.005*H]*2,5,arr=d)),lambda V:s.pesa(V),luz,.9)
        s.pieza('lapidas',une(*G_),pi_,lambda V:s.pesa(V),90*n,1.3)
    def huevos(s,ca,luz,n=6,g=1.):
        G_=[];L=[];H=s.H*g
        for p,d in s.clava(n,.07):
            r=s.rg.uniform(.032,.050)*H;G_.append(bola(p+d*r*.9,[r,r*1.3,r],12,9));L+=[bola(p+d*r*.9+np.array([np.cos(a)*r*.86,s.rg.uniform(-.4,.6)*r,np.sin(a)*r*.86]),[r*.26]*3,7,5) for a in np.linspace(0,2*pi,5,endpoint=False)]
        s.pieza('huevos',une(*G_),ca,lambda V:s.pesa(V),110*n);s.luz(une(*L),lambda V:s.pesa(V),luz,.9)
    def ojos_piel(s,luz,n=14,r=.03):
        I=np.where((s.V[:,1]>.45*s.H*s.alt)&(~s.Cb)&(np.abs(s.NV[:,0])>.35))[0];s.rg.shuffle(I);K=[];R=r*s.H
        for i in I:
            if all(np.linalg.norm(s.V[i]-s.V[j])>R*3.6 for j in K):K.append(i)
            if len(K)>=n:break
        a=[];b=[];c=[]
        for i in K:
            p,nn=s.V[i],s.NV[i];q=R*s.rg.uniform(.6,1.15);u=np.cross(nn,[0,1,.1]);u/=np.linalg.norm(u)+1e-9;v=np.cross(u,nn);a.append(bola(p-nn*q*.35,[q]*3,10,7));b.append(bola(p+nn*q*.48,[q*.34]*3,7,5));c.append(tubo([p+nn*q*.30+u*np.cos(t)*q*1.15+v*np.sin(t)*q*.80 for t in np.linspace(0,2*pi,12,endpoint=False)],q*.24,5,True))
        s.luz(une(*a),lambda V:s.pesa(V),luz,.85);s.luz(une(*b),lambda V:s.pesa(V),'#140406',.05);s.pieza('parpados',une(*c),s.mat_,lambda V:s.pesa(V),60*len(c),1.2)
    def tentaculos(s,mat,n=6,L=.45,luz=None,z=None):
        G_=[];H=s.H;N_=[]
        for i,p in enumerate(s.pun_lomo(n,.09,z)):k=1 if p[0]>0 else -1;l=L*H*s.rg.uniform(.7,1.1);w=s.rg.normal(0,.15,2);q=corta([p-[0,.02*H,0],p+[k*l*.18,l*.45,-l*.1],p+[k*l*(.45+w[0]),l*.60,-l*.35],p+[k*l*(.62+w[1]),l*.30,-l*.62],p+[k*l*.45,l*.42,-l*.92]],20);G_.append(tubo(q,np.linspace(.030,.004,20)*H,8,arr=(1,0,0)));N_.append(lambda V:s.pesa(V));L_=[bola(q[j]+[0,np.linspace(.030,.004,20)[j]*H*.9,0],[.008*H]*3,6,4) for j in range(4,18,3)];s.luz(une(*L_),s.fijo(p),luz,.9) if luz else None;s.pieza('tent%d'%i,G_[-1],mat,s.fijo(p),190)
    def rayos(s,luz,n=7,L=.28):
        A=[];B=[];H=s.H
        for p,d in s.clava(n,.05):
            l=L*H*s.rg.uniform(.6,1.1);u=np.cross(d,[0,.2,1]);u/=np.linalg.norm(u);Q=[p+d*l*t+u*l*.13*((-1)**j)*(1-t*.5) for j,t in enumerate(np.linspace(0,1,6))]
            for G_,r in((A,.012),(B,.005)):G_+=[tubo([a,b],[r*H*(1-j/7),r*H*(1-(j+1)/6.2)],4,arr=(1,0,.1)) for j,(a,b) in enumerate(zip(Q,Q[1:]))]
        s.luz(une(*A),lambda V:s.pesa(V),luz,.8);s.luz(une(*B),lambda V:s.pesa(V),'#fffbe0',1.)
    def farolillo(s,mat,luz):
        H=s.H;hc=s.hc;o=(s.sienes(1)+s.sienes(-1))/2;n=s.a['nose'];q=corta([o-[0,.02*H,0],o+[0,hc*.8,hc*.1],[0,o[1]+hc*1.0,(o[2]+n[2])/2+hc*.2],[0,o[1]+hc*.55,n[2]+hc*.35]],18);s.pieza('caña',tubo(q,np.linspace(.016,.006,18)*H,7,arr=(1,0,0)),mat,s.rig(HD),180);s.luz(bola(q[-1]-[0,.03*H,0],[.042*H]*3,12,8),HD,luz,1.);s.luz(bola(q[-1]-[0,.03*H,0],[.020*H,.055*H,.020*H],8,6),HD,claro(luz,.7),1.)
    def carambanos(s,luz,n=16):
        I=np.where((s.NV[:,1]<-.55)&(s.V[:,1]>.33*s.H)&(~s.Cb))[0];s.rg.shuffle(I);K=[]
        for i in I:
            if all(np.linalg.norm(s.V[i]-s.V[j])>.055*s.H for j in K):K.append(i)
            if len(K)>=n:break
        if K:s.luz(une(*[tubo([s.V[i]+[0,.01*s.H,0],s.V[i]-[0,s.rg.uniform(.05,.14)*s.H,0]],[.013*s.H,.001],6,arr=(1,0,0)) for i in K]),lambda V:s.pesa(V),claro(luz,.45),.35)
    def vendas(s,te,quien=(0,1,2,3),n=5):
        H=s.H
        for j in quien:
            if j>=len(s.a['feet']):continue
            p=s.a['feet'][j]
            for e in range(n):
                y=(.09+.045*e)*H;m=(np.abs(s.V[:,1]-y)<.018*H)&(np.hypot(s.V[:,0]-p[0],s.V[:,2]-p[2])<.14*H);m&=np.hypot(s.V[:,0]-np.median(s.V[m][:,0]) if m.any() else 0,s.V[:,2]-np.median(s.V[m][:,2]) if m.any() else 0)<.065*H
                if m.sum()<6:continue
                c=np.array([s.V[m][:,0].mean(),y,s.V[m][:,2].mean()]);r=np.percentile(np.hypot(*(s.V[m]-c)[:,[0,2]].T),75);t=s.rg.normal(0,.12,2);s.pieza('venda%d%d'%(j,e),tubo([c+np.array([np.sin(a)*r*1.12,(np.sin(a)*t[0]+np.cos(a)*t[1])*r,np.cos(a)*r*1.12]) for a in np.linspace(0,2*pi,14,endpoint=False)],.017*H,6,True,arr=(0,1,0),plano=.35),te,lambda V:s.pesa(V),60)
    def rueda(s,ma,hi,luz):
        H=s.H;c=(s.a['hips']+s.a['chest'])/2;y0=.02*H;R=max(1.02*H,(s.up-y0)*.60);c=np.array([0,y0+R,c[2]]);w=max(np.abs(s.V[:,0]).max()*1.25,.3*H);an=np.linspace(0,2*pi,40,endpoint=False);W=s.fijo((s.a['hips']+s.a['chest'])/2);an_=lambda k,r,g:tubo([c+[k*w,np.cos(a)*r,np.sin(a)*r] for a in an],g,7,True,arr=(1,0,0));s.pieza('rueda',une(*[an_(k,R,.022*H) for k in(1,-1)],*[tubo([c+[-w,np.cos(a)*R,np.sin(a)*R],c+[w,np.cos(a)*R,np.sin(a)*R]],[.012*H]*2,6,arr=(0,1,.1)) for a in an[::2]]),hi,W,1300)
        for k in(1,-1):s.llama(c+[k*w,-R*.0,-R],W,3,(.10*H,.18*H),.02*H,luz)
    def sombrero(s,pa,g=1.):
        H=s.H;c=(s.sienes(1)+s.sienes(-1))/2+[0,.015*H,-s.hc*.05];r=s.hc*.62*g
        if s.nom=='tanuki':c=s.P(0,.62,-.10);r=s.U*1.05
        s.pieza('sombrero',anillos([[c+np.array([np.sin(a)*q,y,np.cos(a)*q])*r for a in np.linspace(0,2*pi,26,endpoint=False)] for y,q in((.62,.02),(.52,.22),(.22,.70),(-.04,1.12),(-.08,1.12),(.10,.66),(.35,.2))]),pa,s.rig(HD),420)
    def alforjas(s,cu,hi,oro):
        H=s.H;z=(s.a['hips'][2]+s.a['chest'][2])/2
        for k in(1,-1):
            q,nn=s.toca([k*2*H,.66*H,z],[-k,0,0])
            if q is None:continue
            c=q+[k*.05*H,-.02*H,0];o=s.pieza('alforja%d'%k,bola(c,[.065*H,.10*H,.13*H],16,12),cu,s.fijo(q),260);s.pieza('oro%d'%k,une(*[bola(c+np.array([s.rg.uniform(-.04,.04),.075+s.rg.uniform(0,.035),s.rg.uniform(-.09,.09)])*H,[.022*H,.012*H,.022*H],8,5) for _ in range(9)]),oro,s.fijo(q),260)
        P_=[]
        for a in np.linspace(-1.9,1.9,17):
            h=s.toca([2*H*np.sin(a),.62*H+2*H*np.cos(a),z],[-np.sin(a),-np.cos(a),0])[0]
            if h is not None:P_.append(h)
        s.pieza('cincha',tubo(P_,.022*H,7,arr=(0,0,1),plano=1),cu,lambda V:s.pesa(V),220)
    def bufanda(s,te,t=.5):
        o_=(s.O,s.J[HD]);s.O=s.J[HD]=s.a['head'];P_,c,ax=s.collar_(te,t,.036*s.H,1.05,'bufanda',320);s.O,s.J[HD]=o_;b=P_[int(np.argmin(P_[:,1]))];H=s.H
        for k in(1,-1):o=s.pieza('punta%d'%k,anillos([[b+np.array([k*.03*H+x*.035*H,-.20*H*t_,.02*H+.015*H*np.sin(t_*5+k)]) for x in np.linspace(-1,1,5)] for t_ in np.linspace(0,1,9)],False),te,s.fijo(b),60);modif(o,'SOLIDIFY',thickness=.010*H,offset=0);aplica(o)
    def escombros(s,mat,n=26,r=(.03,.07),luz=None):
        G_=[]
        for p in s.pun_lomo(n,.11):
            b=bola([0,0,0],[1,1,1],7,5);v=b[0]*s.rg.uniform(*r)*s.H*s.rg.uniform(.7,1.25,(len(b[0]),1)) if 0 else b[0]*s.rg.uniform(*r)*s.H*(1+.35*np.sin(b[0]@s.rg.normal(0,3,3)))[:,None];G_.append((v+p,b[1],b[2]))
        s.pieza('rocas',une(*G_),mat,lambda V:s.pesa(V),40*n,1.2)
    def plumaje(s,a,b,luz,g=1.):
        H=s.H;V=s.V;pr=[(oscuro(a,.25),mezcla(a,b,.35)),(a,claro(a,.12)),(oscuro(a,.45),mezcla(a,luz,.45)),(mezcla(a,b,.6),claro(b,.05))]
        for i,(c,d) in enumerate(pr):s.at.pon('e%d'%i,pluma(128,384,c,d,s.rg),i*128,512)
        s.nk['e']=4;wx=np.percentile(np.abs(V[:,0]),99.5);xa=min(.16*H,wx*.35) if wx>.45*H else 9.;y1=.36*H
        ojo=lambda V:np.min([np.linalg.norm(V-e_,axis=1) for e_ in s.a['eyes']],0)<getattr(s,'r_ojo',0)*1.35;an=lambda f:(lambda V,N:f(V,N)&(~s.bico(V))&(~ojo(V)))
        s.manto(an(lambda V,N:(np.abs(V[:,0])<xa)&(V[:,1]>y1)&(~s.Cb)),int(900*g),(.10*H,.17*H),None,.088*H,.16,'e',fl=lambda p,n:np.array([n[0]*.25,-.35,-1]),sep=.003)
        s.manto(an(lambda V,N:s.Cb&(np.abs(V[:,0])<xa)),int(420*g),(.055*H,.10*H),None,.054*H,.18,'e',fl=lambda p,n:np.array([0,-.35,-1]),sep=.002)
        for V2,N2,W2,T2 in getattr(s,'gem',[]):
            ok=np.linalg.norm(V2-T2(s.a['eyes'][0]),axis=1)>s.r_ojo*2;ok&=np.linalg.norm(V2-T2(s.a['eyes'][1]),axis=1)>s.r_ojo*2;ok&=np.linalg.norm(V2-T2(s.a['nose']),axis=1)>s.hc*.55
            s.manto(lambda V,N:ok,300,(.07*H,.12*H),None,.050*H,.18,'e',fl=lambda p,n:np.array([0,-.7,-.7]),sep=.002,sobre=(V2,N2,W2))
        if s.abanico:
            for i,(a_,b_) in enumerate(((oscuro(a,.5),b),(a,claro(luz,.1)))):s.at.pon('f%d'%i,pluma(128,384,a_,b_,s.rg,None),i*128,0) if 0 else None
            for i,(j_,Q) in enumerate(s.abanico):
                lo,hi=Q.min(0),Q.max(0);w=np.zeros(s.M);w[j_]=1;ax_=int(np.argmax(hi-lo));c0=Q[Q[:,1]<lo[1]+.12*(hi[1]-lo[1])].mean(0);c1=Q[Q[:,1]>hi[1]-.12*(hi[1]-lo[1])].mean(0);d_=c1-c0
                for kk,l_ in((1.,'e%d'%(i%4)),(.72,'e%d'%((i+2)%4))):s.ca.carta(np.array([c0,c0+d_*.35*kk,c0+d_*.7*kk,c0+d_*1.06*kk])+[0,0,(1-kk)*.05*H],[1,0,0],[.05*H,.10*H,.13*H,.12*H],l_,w,c0-[0,0,H])
        if xa<9:
            s.manto(lambda V,N:(np.abs(V[:,0])>=xa)&(np.abs(N[:,1])>.35),int(900*g),(.17*H,.27*H),None,.115*H,.08,'e',fl=lambda p,n:np.array([np.sign(p[0])*.35*min(2.5,abs(p[0])/(.5*wx)),0,-1]),sep=.004);s.manto(lambda V,N:(np.abs(V[:,0])>=xa)&(np.abs(N[:,1])>.2)&(V[:,2]<np.interp(np.abs(V[:,0]),*s.borde_())+.03*H),int(240*g),(.24*H,.36*H),None,.11*H,.05,'e',fl=lambda p,n:np.array([np.sign(p[0])*.5*min(2.5,abs(p[0])/(.5*wx)),-.05,-1]),sep=.0)
        I=s.zcola()
        if len(I)>20:s.manto(lambda V,N:np.isin(np.arange(len(V)),I)&(np.abs(V[:,0])<min(xa,.25*H)),int(200*g),(.18*H,.30*H),None,.080*H,.12,'e',fl=lambda p,n:np.array([p[0]*4/H,-.05,-1]),sep=.002)
        s.manto(lambda V,N:s.Cb&(N[:,1]>.5)&(~s.bico(V))&(np.abs(V[:,0])<.08*H),30,(.10*H,.17*H),None,.038*H,.7,'e',fl=lambda p,n:np.array([n[0]*.4,.4,-1]))
    def bico(s,V):q=((V-s.O)@s.RG)/s.hc;return s.Cbx(V)*(q[:,2]>.52)*(np.hypot(q[:,0],q[:,1])<.42)>.3
    def borde_(s):
        x=np.abs(s.V[:,0]);t=np.linspace(0,x.max(),14);y=[s.V[(x>=a)&(x<b),2].min() if ((x>=a)&(x<b)).any() else 0 for a,b in zip(t,t[1:])];return (t[:-1]+t[1:])/2,np.array(y)
MORDE=dict(Idle=[(0,3),(.5,9),(1,3)],Walk=[(0,4),(.5,8),(1,4)],Run=[(0,10),(.5,17),(1,10)],Attack=[(0,5),(.3,36),(.5,38),(.62,3),(1,4)],Hit=[(0,4),(.3,24),(1,4)],Death=[(0,4),(.35,30),(1,18)],SpecialSkill=[(0,4),(.28,34),(.8,32),(1,4)])
TRES=lambda c:((oscuro(c,.12),1.,.9),(claro(c,.25),.68,1.),(claro(c,.70),.40,1.))
def cols_fuego(luz):
    r,g,b=np.array(_hex(luz),float);return FR if r>200 and g<200 and b<90 else TRES(luz)
