from humano import *
def macro(g,edad,musc,peso,alt,raza='caucasian',**x):
    f={f'macrodetails/{raza}-{g}-{edad}':1.}
    for m,a in musc.items():
        for p,b in peso.items():
            f[f'macrodetails/universal-{g}-{edad}-{m}muscle-{p}weight']=a*b;h=f'macrodetails/height/{g}-{edad}-{m}muscle-{p}weight-{"max" if alt>0 else "min"}height'
            if h in TM['targets']:f[h]=a*b*abs(alt)
            i=f'macrodetails/proportions/{g}-{edad}-{m}muscle-{p}weight-{"ideal" if x.get("prop",1)>0 else "uncommon"}proportions'
            if i in TM['targets']:f[i]=a*b*abs(x.get('prop',1))
    return f
def cara(d,raza='caucasian'):
    o={}
    for k,v in d.items():
        if k.startswith('x:'):
            n=k[2:];L=[n.replace('*',s) for s in(('left','right') if '*' in n else ('',))]
            for q in L:o[f'expression/units/{raza}/{q}']=v
        elif '/*' in k:
            for s in'lr':o[k.replace('*',s)]=v
        else:o[k]=v
    return o
P={
'ragnvald':dict(alto=2.02,piel='skin_middleage_caucasian_male.jpg',ojos='eyes_blue.png',macro=macro('male','young',{'max':.85,'average':.15},{'average':.55,'max':.45},.5),
 cara=cara({'macrodetails/caucasian-male-old':.35,'macrodetails/caucasian-male-young':.65,'head/head-square':.5,'chin/chin-width-incr':.6,'chin/chin-bones-incr':.5,'chin/chin-prominent-incr':.35,'eyebrows/eyebrows-trans-down':.55,'eyebrows/eyebrows-trans-forward':.8,'eyebrows/eyebrows-angle-down':.4,'cheek/*-cheek-bones-incr':.6,'nose/nose-hump-incr':.55,'nose/nose-width2-incr':.5,'nose/nose-scale-horiz-incr':.35,'neck/neck-scale-horiz-incr':.5,'mouth/mouth-laugh-lines-in':.5,'eyes/*-eye-scale-decr':.25,'x:eyebrows-*-down':.75,'x:nose-compression':.3,'x:mouth-depression':.25})),
'brunhild':dict(alto=1.9,piel='skin_young_caucasian_female.jpg',ojos='eyes_lightblue.png',macro=macro('female','young',{'max':.55,'average':.45},{'average':1.},.7),
 cara=cara({'head/head-oval':.35,'chin/chin-prominent-incr':.2,'chin/chin-bones-incr':.25,'cheek/*-cheek-bones-incr':.55,'eyebrows/eyebrows-angle-up':.25,'nose/nose-greek-incr':.4,'nose/nose-scale-horiz-decr':.3,'mouth/mouth-upperlip-volume-incr':.35,'mouth/mouth-lowerlip-volume-incr':.4,'eyes/*-eye-corner2-up':.3,'x:eyebrows-*-down':.35})),
'morgath':dict(alto=1.72,piel='skin_old_caucasian_female.jpg',ojos='eyes_green.png',macro=macro('female','old',{'min':.7,'average':.3},{'min':.75,'average':.25},.1),
 cara=cara({'head/head-triangular':.5,'chin/chin-prominent-incr':1.,'chin/chin-prognathism-incr':.6,'chin/chin-width-decr':.6,'chin/chin-height-incr':.5,'cheek/*-cheek-bones-incr':.9,'cheek/*-cheek-inner-decr':.8,'cheek/*-cheek-volume-decr':.7,'nose/nose-hump-incr':1.,'nose/nose-scale-vert-incr':.6,'nose/nose-scale-depth-incr':.8,'nose/nose-point-down':1.,'nose/nose-curve-convex':1.,'nose/nose-base-down':.4,'ears/*-ear-shape-pointed':1.,'ears/*-ear-scale-incr':.4,'eyebrows/eyebrows-angle-down':.6,'eyebrows/eyebrows-trans-forward':.5,'eyes/*-eye-bag-incr':.8,'mouth/mouth-laugh-lines-in':.8,'mouth/mouth-lowerlip-volume-decr':.5,'mouth/mouth-upperlip-volume-decr':.6,'x:eyebrows-*-down':.6,'x:mouth-retraction':.5,'x:mouth-corner-puller':.45})),
}
class Barro:
    """Escultura de cabezas de monstruo. Unidad: distancia del centro a un ojo; origen, entre los ojos."""
    def __init__(s,h):
        s.h=h;a,b=h.H[h.b('eye.L')],h.H[h.b('eye.R')];s.o=(a+b)/2;s.e=abs(a[0]-b[0])/2;w=pesos(W);s.m=np.clip((w[:,3]+w[:,4]-.3)/.5,0,1);s.or_={q:target('ears/%s-ear-scale-incr'%q)[0] for q in'lr'}
    def _g(s,c,r):
        q=(s.h.V-s.o)/s.e-np.array(c,float);return np.exp(-(q**2/np.array(r,float)**2).sum(1))*s.m
    def _c(s,c):return [c] if abs(c[0])<1e-6 else [c,[-c[0],c[1],c[2]]]
    def mueve(s,c,r,d):
        V=s.h.V.copy()
        for q in s._c(c):k=1 if q[0]>=0 else -1;V+=s._g(q,r)[:,None]*np.array([d[0]*k,d[1],d[2]])*s.e
        s.h.V=V;return s
    def escala(s,c,r,k):
        V=s.h.V.copy()
        for q in s._c(c):V+=s._g(q,r)[:,None]*(s.h.V-s.o-np.array(q)*s.e)*(np.array(k,float)-1)
        s.h.V=V;return s
    def orejas(s,L,d=(.9,.35,-.25),gordo=1.):
        """Estira la punta de la oreja; el peso sale del objetivo «oreja puntiaguda», que solo mueve la punta. gordo<1 encoge la oreja entera."""
        for q,k in(('l',1),('r',-1)):
            i,D=target('ears/%s-ear-scale-incr'%q);s.h.V[i]+=D*s.h.k*(gordo-1)*4
            i,D=target('ears/%s-ear-shape-pointed'%q);h=np.linalg.norm(D,axis=1);h=h/h.max();u=np.array([d[0]*k,d[1],d[2]]);u/=np.linalg.norm(u);V=s.h.V[i];c=V[h>.6].mean(0);e=V-c;e-=np.outer(e@u,u)
            s.h.V[i]=V-e*(.6*h**1.5)[:,None]+u*(max(L,0)*s.e*h**1.15)[:,None]
        return s
    def alisa(s,c,r,n=150):
        """Borra el relieve (por ejemplo, las cuencas de los ojos) relajando la malla."""
        F=FV[(FV<13380).all(1)];e=np.concatenate([F[:,[k,(k+1)%4]] for k in range(4)]);e=np.concatenate([e,e[:,::-1]]);X=s.h.V[:13380];ct=np.maximum(np.bincount(e[:,0],minlength=13380),1)[:,None]
        z=np.zeros(13380)
        for q in s._c(c):d=np.linalg.norm(((X-s.o)/s.e-np.array(q,float))/np.array(r,float),axis=1);z=np.maximum(z,np.clip((1-d)*4,0,1))
        z=z[:,None]*s.m[:13380,None]
        for _ in range(n):Y=np.zeros_like(X);np.add.at(Y,e[:,0],X[e[:,1]]);X=X*(1-z)+Y/ct*z
        s.h.V[:13380]=X;return s
def humano(id):
    p=P[id];f=dict(p['macro']);f.update({k:v for k,v in p['cara'].items()});h=Humano(f,p['alto'])
    if p.get('bruto'):h.bruto(p['bruto'],p['alto'],p.get('marca',0))
    if p.get('esculpe'):p['esculpe'](Barro(h))
    # puños cerrados para empuñar y pies algo separados
    g={}
    for s,q in(('L',1),('R',-1)):
        n=lambda b:h.H[h.b(b+'.'+s)];pal=n('finger3-1')-n('wrist');lat=n('finger2-1')-n('finger5-1');lat/=np.linalg.norm(lat)
        ab=.32 if p.get('abierta')==s else 1
        for d,a in(('2',1),('3',1.03),('4',1.08),('5',1.15)):
            for k,t in(('1',.95),('2',1.35),('3',.75)):g[f'finger{d}-{k}.{s}']=eje(lat,-q*t*a*ab)
        u=lambda v:v/np.linalg.norm(v);pa=u(pal);la=u(lat);m=eje(lat,-q*1.5)@pa;m=u(m-pa*(m@pa));R=np.eye(3)
        for k,t in(('1',pa*.75+m*.55+la*.35),('2',pa*.45+m*.6-la*.55),('3',pa*.15+m*.1-la*.95)) if ab==1 else (('1',pa*.8+m*.35+la*.7),('2',pa*.8+m*.45+la*.45),('3',pa*.8+m*.6+la*.2)):
            b='finger1-'+k+'.'+s;d=u(h.T[h.b(b)]-h.H[h.b(b)]);G_=rot(R@d,u(t));g[b]=G_;R=G_@R
    h.posa(g);return h,p
