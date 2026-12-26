# Taller de sastrería en Blender: patrones sobre el cuerpo, simulación de tela y horneado.
import bpy,bmesh,math,os,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from humano import *
AQUI=os.path.dirname(os.path.abspath(__file__))
b2=lambda P:np.stack([P[:,0],-P[:,2],P[:,1]],1)   # juego -> Blender
a2=lambda P:np.stack([P[:,0],P[:,2],-P[:,1]],1)   # Blender -> juego
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(n,V,F,mat=None,uv=None,liso=True):
    m=bpy.data.meshes.new(n);m.from_pydata(b2(np.asarray(V,float)).tolist(),[],[list(map(int,f)) for f in F]);m.update()
    if uv is not None:
        l=m.uv_layers.new(name='cil')
        for i,q in enumerate(q for u in uv for q in u):l.data[i].uv=q
    o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o)
    if liso:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    if mat:m.materials.append(mat)
    return o
def verts(o,eva=False):
    m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh() if eva else o.data;a=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',a);return a2(a.reshape(-1,3))
def aplica(o):
    d=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(o.evaluated_get(d),preserve_all_data_layers=True,depsgraph=d);o.modifiers.clear();old=o.data;o.data=m;bpy.data.meshes.remove(old);return o
def modif(o,t,**k):
    m=o.modifiers.new(t,t)
    for a,v in k.items():setattr(m,a,v)
    return m
def grupo(o,n,w):
    g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
    for i,x in enumerate(w):
        if x>0:g.add([i],float(x),'REPLACE')
    return n
# ---------------------------------------------------------------- cuerpo
class Cuerpo:
    """Envuelve al humano: selección por zonas, contornos y rayos."""
    def __init__(s,h):
        s.h=h;s.V=h.V[:13380];s.F=FV[:];s.F=s.F[(s.F<13380).all(1)];s.P=pesos(W)[:13380];s.dom=s.P.argmax(1);J=lambda b:h.H[h.b(b)]
        s.J=J;s.brazo={q:(J('upperarm01.'+q),J('lowerarm01.'+q),J('wrist.'+q)) for q in'LR'};s.pierna={q:(J('upperleg01.'+q),J('lowerleg01.'+q),J('foot.'+q)) for q in'LR'}
        n=JUEGO.index;s.tr=np.isin(s.dom,[n('Pelvis_Chassis'),n('Torso_Main')]);s.pi=np.isin(s.dom,[n('Leg_L'),n('Leg_R'),n('Knee_Hock_L'),n('Knee_Hock_R')])
        ft=[f for f in s.F if s.tr[f].all() or (s.pi[f].any() and s.V[f,1].max()>h.H[h.b('upperleg01.L')][1]-.12)]
        s.bt=BVHTree.FromPolygons([Vector(v) for v in s.V],[list(map(int,f)) for f in ft]);s.b=BVHTree.FromPolygons([Vector(v) for v in s.V],[list(map(int,f)) for f in s.F])
        s.kd=KDTree(len(s.V));[s.kd.insert(Vector(v),i) for i,v in enumerate(s.V)];s.kd.balance()
        s.N=np.zeros_like(s.V);from salida import normales;s.N=normales(s.V,s.F)
        s.cuello=J('neck01')[1];s.hombro=J('upperarm01.L')[1];s.cintura=J('spine04')[1]+.04*h.V[:13380,1].max()/1.8;s.cadera=J('upperleg01.L')[1];s.alto=s.V[:,1].max()
    def t_brazo(s,V):
        """0 hombro, 1 codo, 2 muñeca, y a qué lado; -1 si no es brazo"""
        o=np.full(len(V),-1.)
        for q in'LR':
            a,b,c=s.brazo[q];m=(V[:,0]>0)==(q=='L');u=np.einsum('ij,j',V-a,b-a)/((b-a)@(b-a));w=np.einsum('ij,j',V-b,c-b)/((c-b)@(c-b));t=np.where(w>0,1+w,np.minimum(u,1));o[m]=t[m]
        return o
    def radio(s,y,th,bvh=None,z0=0):
        d=Vector((math.sin(th),0,math.cos(th)));p=Vector((0,y,z0))+d*2;r=(bvh or s.bt).ray_cast(p,-d);return 2-r[3] if r[0] is not None else .12
    def concha(s,sel,off,suave=6,nombre='concha',uvk=1,holgura=None,fin=1):
        """Prenda ceñida: caras del cuerpo con todos sus vértices en sel, separadas off metros y alisadas."""
        F=np.array([f for f in s.F if sel[f].all()]);u,inv=np.unique(F,return_inverse=True);F=inv.reshape(F.shape);V=s.V[u].copy();o_=off[u] if hasattr(off,'__len__') else np.full(len(u),off)
        ady=[set() for _ in u]
        for f in F:
            for k in range(4):
                a,b=f[k],f[(k+1)%4]
                if a!=b:ady[a].add(b);ady[b].add(a)
        cu=np.zeros(len(u),int);ar={}
        for f in F:
            for k in range(4):
                e=tuple(sorted((f[k],f[(k+1)%4])));ar[e]=ar.get(e,0)+1
        bord=np.zeros(len(u),bool)
        for e,c in ar.items():
            if c==1:bord[list(e)]=True
        N=s.N[u];M=[np.array(list(a)) for a in ady]
        for _ in range(suave):
            V2=np.array([V[m[bord[m]]].mean(0) if bord[i] and bord[m].any() else V[m].mean(0) for i,m in enumerate(M)]);V=V*.45+V2*.55
        for _ in range(4):N=np.array([N[m].mean(0)+N[i] for i,m in enumerate(M)]);N/=np.linalg.norm(N,axis=1,keepdims=True)
        # nunca por dentro del cuerpo
        for i,v in enumerate(V):
            q,n,_,_=s.b.find_nearest(Vector(v));n=np.array(n);d=(v-np.array(q))@n
            if n@N[i]<0:n=N[i];
            if d<o_[i]:V[i]=v+n*(o_[i]-d)
        for _ in range(fin):V=np.array([V[i] if bord[i] else V[i]*.4+V[m].mean(0)*.6 for i,m in enumerate(M)])
        P=s.P[u];
        return dict(V=V,F=F,N=N,P=P,bord=bord,u=u)
    def cil(s,V,F,k=1):
        """UV cilíndricas en metros: alrededor del tronco, de cada brazo o de cada pierna."""
        t=s.t_brazo(V);out=np.zeros((len(F),len(F[0]),2));C=np.array([V[f].mean(0) for f in F])
        idx=[s.kd.find(Vector(c))[1] for c in C];dm=s.dom[idx];n=JUEGO.index
        for i,f in enumerate(F):
            v=V[f];q='L' if C[i,0]>0 else 'R'
            if dm[i] in(n('Arm_Or_Foreleg_L'),n('Arm_Or_Foreleg_R'),n('Elbow_Joint_L'),n('Elbow_Joint_R')):a,b=s.brazo[q][0],s.brazo[q][2];r=.055
            elif s.pi[idx[i]]:a,b=s.pierna[q][0],s.pierna[q][2];r=.075
            else:a,b=np.array([0,0,0.]),np.array([0,1.,0]);r=.17
            d=(b-a)/np.linalg.norm(b-a);w=v-a;y=w@d;e1=np.cross(d,[0,0,1.]);e1/=np.linalg.norm(e1);e2=np.cross(d,e1);an=np.arctan2(w@e1,w@e2);an=np.where(an-an[0]>math.pi,an-2*math.pi,np.where(an-an[0]<-math.pi,an+2*math.pi,an));out[i,:,0]=an*r;out[i,:,1]=y
        return out*k
    def pesa(s,V,k=8):
        o=np.zeros((len(V),13))
        for i,v in enumerate(V):
            for _,j,d in s.kd.find_n(Vector(v),k):o[i]+=s.P[j]/(d+.01)
        return o/o.sum(1,keepdims=True)
def choca(o,gros=.004):
    o.modifiers.new('c','COLLISION');o.collision.thickness_outer=gros;o.collision.cloth_friction=8
def colisionador(c,gros=.004):
    o=obj('cuerpo',c.V,c.F);o.modifiers.new('c','COLLISION');o.collision.thickness_outer=gros;o.collision.cloth_friction=12;o.hide_render=True;return o
import time
def simula(o,pin,n=45,masa=.35,rig=12,flex=.8,encoge=0.,calidad=7,auto=False,aire=1.5,grav=1.):
    t0=time.time();m=o.modifiers.new('tela','CLOTH');s=m.settings;s.quality=calidad;s.mass=masa;s.tension_stiffness=s.compression_stiffness=rig;s.shear_stiffness=rig*.5;s.bending_stiffness=flex;s.air_damping=aire;s.vertex_group_mass=grupo(o,'pin',pin);s.shrink_min=encoge;s.effector_weights.gravity=grav
    m.collision_settings.use_collision=True;m.collision_settings.distance_min=.004;m.collision_settings.collision_quality=3;m.collision_settings.use_self_collision=auto;m.collision_settings.self_distance_min=.004
    m.point_cache.frame_start=1;m.point_cache.frame_end=n;sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=n
    for f in range(1,n+1):sc.frame_set(f)
    aplica(o);sc.frame_set(1);print('    tela',o.name,n,'%.1f s'%(time.time()-t0),flush=True);return o
def subdiv(o,k=1):
    modif(o,'SUBSURF',levels=k,render_levels=k);return aplica(o)
# ---------------------------------------------------------------- piezas
def anillos(L,cerrado=True,uvk=1,tapa=False):
    """L: lista de anillos [[x,y,z]...] iguales. Devuelve V,F,UV"""
    L=np.array(L);m,n=L.shape[:2];V=L.reshape(-1,3);F=[];U=[];u=np.zeros((m,n+1));v=np.zeros((m,n+1));med=np.linalg.norm(np.diff(np.concatenate([L,L[:,:1]],1),axis=1),axis=2).mean(0);u[:]=np.concatenate([[0],np.cumsum(med)]);al=np.linalg.norm(np.diff(L,axis=0),axis=2).mean(1);v[:]=np.concatenate([[0],-np.cumsum(al)])[:,None]
    for i in range(m-1):
        for k in range(n if cerrado else n-1):
            a,b=k,(k+1)%n;F.append([i*n+a,(i+1)*n+a,(i+1)*n+b,i*n+b]);U.append([[u[i,k],v[i,k]],[u[i+1,k],v[i+1,k]],[u[i+1,k+1],v[i+1,k+1]],[u[i,k+1],v[i,k+1]]])
    return V,F,[np.array(u)*uvk for u in U]
def gira(g):
    """Da la vuelta a las caras: las piezas deben mirar hacia fuera para hornearse bien."""
    return g[0],[list(f)[::-1] for f in g[1]],[np.asarray(u)[::-1] for u in g[2]]
def falda(c,y0,y1,vuelo,pliegues=18,amp=.012,off=.014,n=128,m=22,seed=1,bajo=None,rasga=0,angs=(0,2*math.pi),bvh=None,z0=0):
    rg=np.random.default_rng(seed);cer=angs[1]-angs[0]>6.2;th=np.linspace(*angs,n+(0 if cer else 1),endpoint=not cer);R0=np.array([c.radio(y0,t,bvh,z0) for t in th]);R0=np.convolve(np.concatenate([R0[-3:],R0,R0[:3]]),np.ones(7)/7,'valid') if cer else R0
    f1,f2=rg.uniform(0,6,2);L=[]
    corte=0 if not rasga else rasga*np.interp(th,np.linspace(*angs,37),rg.uniform(0,1,37))
    for j in range(m):
        t=j/(m-1);y=y0+(y1+corte-y0)*t;w=np.sin(pliegues*th+f1+1.2*np.sin(3*th+f2))*.7+np.sin(pliegues*.47*th+f2)*.5;r=R0+off+vuelo*t**.8+amp*w*(.25+t)
        L.append(np.stack([r*np.sin(th),np.broadcast_to(y,th.shape),z0+r*np.cos(th)],1))
    return anillos(L,cer)
def pesa_falda(c,V,y0,rod=.0):
    """Falda: pelvis arriba, piernas abajo, y algo de rodilla si es larga."""
    o=np.zeros((len(V),13));n=JUEGO.index;t=np.clip((y0-V[:,1])/(y0-c.cadera+.18),0,1);t=t*t*(3-2*t)*.88;l=np.clip(V[:,0]/.22+.5,0,1);l=l*l*(3-2*l);k=np.clip((c.J('lowerleg01.L')[1]+.1-V[:,1])/.4,0,1)*rod
    o[:,n('Pelvis_Chassis')]=1-t;o[:,n('Leg_L')]=t*l*(1-k);o[:,n('Leg_R')]=t*(1-l)*(1-k);o[:,n('Knee_Hock_L')]=t*l*k;o[:,n('Knee_Hock_R')]=t*(1-l)*k;return o
def capa(c,y_top,y1,ancho,pliegues=9,amp=.03,n=80,m=40,off=.03,seed=2,rasga=0,abre=.0):
    """Paño de hombro a hombro por la espalda."""
    rg=np.random.default_rng(seed);hw=c.brazo['L'][0][0]*.9;L=[];f=rg.uniform(0,6);s=np.linspace(-1,1,n);corte=rasga*np.interp(s,np.linspace(-1,1,23),rg.uniform(0,1,23)) if rasga else 0
    top=[]
    for q in s:
        x=q*hw;y=y_top+.03;
        r=c.b.ray_cast(Vector((x,c.alto+.0,-.035-.02*(1-q*q))),Vector((0,-1,0)))
        # el borde de arriba descansa en los hombros y la nuca
        z=-.05-.03*(1-q*q);yy=min((r[0][1] if r[0] is not None else y_top),y_top+.02);top.append([x,yy+off*.6,z])
    top=np.array(top);k=np.ones(9)/9;top[:,1]=np.convolve(np.pad(top[:,1],4,'edge'),k,'valid')
    for j in range(m):
        t=j/(m-1);w=np.sin(pliegues*s*3+f+np.sin(s*4))*amp*(.15+t);x=top[:,0]*(1+(ancho/hw-1)*t**.7);y=top[:,1]*(1-t)+(y1+corte)*t;z=top[:,2]-off-.06*min(1,t*5)-.17*t+w;L.append(np.stack([x,y,z],1))
    return gira(anillos(L,False))
def cinturon(c,y,alto,gros,off,bvh=None,n=96,inclina=0,z0=0):
    th=np.linspace(0,2*math.pi,n,endpoint=False);R=np.array([c.radio(y,t,bvh,z0) for t in th]);R=np.convolve(np.concatenate([R[-4:],R,R[:4]]),np.ones(9)/9,'valid')+off;L=[]
    for dy,dr in((-.5,-.004),(-.5,.75*gros),(-.42,gros),(.42,gros),(.5,.75*gros),(.5,-.004)):L.append(np.stack([(R+dr)*np.sin(th),y-dy*-alto*-1+inclina*np.sin(th),z0+(R+dr)*np.cos(th)],1))
    return anillos(L)
def bota(c,q,off=.012,punta=.02,n=26):
    """Zapato de cuero: secciones convexas del pie, sin marcar los dedos, y su suela."""
    i=JUEGO.index('Knee_Hock_'+q);pie=c.J('foot.'+q);P=c.V[(c.dom==i)&(c.V[:,1]<pie[1]+.05)];ej=c.h.T[c.h.b('foot.'+q)]-pie;ej=np.array([ej[0],0,ej[2]]);ej/=np.linalg.norm(ej);la=np.array([ej[2],0,-ej[0]]);z=P@ej;x=P@la;y=P[:,1];a,b=z.min()-off,z.max()+punta;L=[];Su=[];th=np.linspace(0,2*np.pi,n,endpoint=False);D=[]
    for t in np.linspace(0,1,17):
        zz=a+(b-a)*t;k=np.abs(z-np.clip(zz,z.min()+.012,z.max()-.012))<.02;D.append((zz,(x[k].min()+x[k].max())/2,(x[k].max()-x[k].min())/2,min(y[k].max(),pie[1]+.03)))
    D=np.array(D);k=np.array([1,2,3,2,1])/9
    for j in(1,2,3):D[:,j]=np.convolve(np.pad(D[:,j],2,'edge'),k,'valid')
    for t,(zz,cx,w,h) in zip(np.linspace(0,1,17),D):
        r=min(1,(1-(1-min(t/.14,1))**2.2)**.5*1.,(1-(1-min((1-t)/.2,1))**2.2)**.5);r=max(r,.04);w=(w+off)*(.25+.75*r);h=(h+off)*(.35+.65*r)*1.
        L.append([la*(cx+w*np.sign(np.sin(f))*abs(np.sin(f))**.8)+ej*zz+[0,max(.006,h/2+h/2*np.sign(np.cos(f))*abs(np.cos(f))**.75),0] for f in th])
        Su.append([la*(cx+(w+.006)*np.sign(np.sin(f))*abs(np.sin(f))**.6)+ej*(a+(b-a)*(t*1.03-.015))+[0,.009+.009*np.sign(np.cos(f))*abs(np.cos(f))**.3,0] for f in th])
    return anillos(L),anillos(Su)
def tubo(P,r,n=10,cerrado=False,plano=1,arr=(0,1,0)):
    P=np.asarray(P,float);T=np.gradient(P,axis=0) if not cerrado else np.roll(P,-1,0)-np.roll(P,1,0);L=[]
    r=np.broadcast_to(r,len(P))
    for p,t,q in zip(P,T,r):
        t=t/np.linalg.norm(t);u=np.cross(t,arr);u/=max(np.linalg.norm(u),1e-6);w=np.cross(u,t);a=np.linspace(0,2*math.pi,n,endpoint=False);L.append(p+q*(np.cos(a)[:,None]*u+plano*np.sin(a)[:,None]*w))
    if cerrado:L.append(L[0])
    return anillos(L)
def bola(p,r,n=12,m=8):
    r=np.broadcast_to(r,3);L=[]
    for j in range(m+1):
        f=math.pi*j/m;a=np.linspace(0,2*math.pi,n,endpoint=False);L.append(np.stack([p[0]+r[0]*(math.sin(f)+1e-3)*np.sin(a),np.full(n,p[1]+r[1]*math.cos(f)),p[2]+r[2]*(math.sin(f)+1e-3)*np.cos(a)],1))
    return anillos(L)
def une(*G):
    V=[];F=[];U=[];o=0
    for g in G:
        V.append(np.asarray(g[0]));F+=[[i+o for i in f] for f in g[1]];U+=[np.asarray(x) for x in g[2]];o+=len(g[0])
    return np.concatenate(V),F,U
# ---------------------------------------------------------------- telas (relieve repetido + color por nodos)
def losetas():
    S=256;y,x=np.mgrid[0:S,0:S]/S;D={}
    # malla de anillas
    h=np.zeros((S,S))
    for fy in range(-1,5):
        for fx in range(-1,5):
            for (ox,s) in((0,1),(.5,-1)):
                cx=(fx+ox)/4;cy=(fy+(.5 if ox else 0))/4;d=np.hypot(x-cx,(y-cy)*1.05);t=np.clip(1-((d-.105)/.03)**2,0,1);inc=.6+.4*s*np.clip((x-cx)/.13,-1,1);h=np.maximum(h,np.sqrt(t)*inc)
    D['malla']=h
    h=np.zeros((S,S));
    for fy in range(5,-2,-1):
        for fx in range(-1,6):
            cx=(fx+(.5 if fy%2 else 0))/4;cy=fy/4;dx=(x-cx)/.135;dy=(y-cy)/.30;m=(np.abs(dx)**2.4+np.clip(-dy,0,9)**2.4<1)&(dy<.9);e=1-(np.abs(dx)**2.4+np.clip(-dy,0,9)**2.4);v=.35+.4*(1-np.abs(dx)**2)*.6-dy*.45+.12*np.clip(1-np.abs(dx)/.12,0,1);h=np.where(m,np.clip(v,0,1)*np.clip(e*6,0,1)+.05,h)
    D['escamas']=h
    a=(x*24)%1;b=(y*24)%1;q=((np.floor(x*24)+np.floor(y*24))%4)<2;D['sarga']=np.where(q,np.sin(a*np.pi),np.sin(b*np.pi))
    rg=np.random.default_rng(4);f=np.fft.fftfreq(S)*S;fx,fy=np.meshgrid(f,f);
    def ruido(ax,ay,e):
        g=np.fft.fft2(rg.normal(size=(S,S)));r=np.fft.ifft2(g/(1+(np.hypot(fx*ax,fy*ay))**e)).real;return (r-r.min())/np.ptp(r)
    D['pelo']=ruido(.1,2.5,1.3);D['cuero']=1-np.abs(ruido(.35,.35,1.5)*2-1)
    r={}
    for k,h in D.items():
        im=bpy.data.images.new('l_'+k,S,S,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color';p=np.ones((S,S,4),'f4');p[...,:3]=h[::-1][...,None].astype('f4') if k=='escamas' else h[...,None];im.pixels.foreach_set(p.ravel());im.update();im.pack();r[k]=im
    return r
def srgb(h):
    c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255;return tuple(np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4))+(1,)
RUIDO=[1.,6]  # cuánto se nota el grano fino de los materiales y muestras del horneado; los protagonistas usan muy poco
def material(n,tile,col,col2,rug,metal=0,esc=.05,rel=.5,borde=None,desgaste=.12,mugre=.4,img=None,hueco=1.,borde2=None,luz=None,borde3=None):
    """Colores y relieve de una tela. Todo sale por emisión en el horneado: color, rugosidad/metal y normal."""
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear()
    def nd(t,**k):
        x=N.new(t)
        for a,v in k.items():setattr(x,a,v)
        return x
    geo=nd('ShaderNodeNewGeometry');uv=nd('ShaderNodeUVMap',uv_map='cil');mp=nd('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/esc,1/esc,1);L.new(uv.outputs[0],mp.inputs[0]);t=nd('ShaderNodeTexImage',image=img[tile]);L.new(mp.outputs[0],t.inputs[0])
    r1=nd('ShaderNodeTexNoise');r1.inputs['Scale'].default_value=7;r1.inputs['Detail'].default_value=6;L.new(geo.outputs['Position'],r1.inputs['Vector']);r2=nd('ShaderNodeTexNoise');r2.inputs['Scale'].default_value=60;r2.inputs['Detail'].default_value=5;L.new(geo.outputs['Position'],r2.inputs['Vector'])
    def mr(src,a,b,c,d):
        x=nd('ShaderNodeMapRange');[setattr(x.inputs[i],'default_value',v) for i,v in zip((1,2,3,4),(a,b,c,d))];L.new(src,x.inputs[0]);return x.outputs[0]
    def mez(f,a,b,modo='MIX'):
        x=nd('ShaderNodeMix',data_type='RGBA',blend_type=modo)
        if isinstance(f,(int,float)):x.inputs[0].default_value=f
        else:L.new(f,x.inputs[0])
        for i,q in((6,a),(7,b)):
            if isinstance(q,tuple):x.inputs[i].default_value=q
            else:L.new(q,x.inputs[i])
        return x.outputs[2]
    c=mez(mr(r1.outputs[0],.35,.65,0,1),srgb(col),srgb(col2))
    if borde:
        at=nd('ShaderNodeAttribute',attribute_name='borde');bc=mez(at.outputs['Fac'],c,srgb(borde));c=bc
    if borde2:at2=nd('ShaderNodeAttribute',attribute_name='borde2');c=mez(at2.outputs['Fac'],c,srgb(borde2))
    if borde3:at4=nd('ShaderNodeAttribute',attribute_name='borde3');c=mez(at4.outputs['Fac'],c,srgb(borde3))
    e3=nd('ShaderNodeEmission');e3.name='eluz';e3.inputs[0].default_value=(0,0,0,1)
    if luz:at3=nd('ShaderNodeAttribute',attribute_name='luz');lc=mez(at3.outputs['Fac'],(0,0,0,1),srgb(luz));L.new(lc,e3.inputs[0]);c=mez(at3.outputs['Fac'],c,srgb(luz))
    c=mez(mr(t.outputs[0],.0,.8,(.55 if metal else .32)*hueco,0),c,(0.01,.008,.006,1)); # hueco oscuro
    ao=nd('ShaderNodeAmbientOcclusion',samples=12);ao.inputs['Distance'].default_value=.07;aov=mr(ao.outputs['AO'],.1,.9,.42,1)
    pn=mr(geo.outputs['Pointiness'],.5,.56,0,1);dz=nd('ShaderNodeMath',operation='MULTIPLY');L.new(pn,dz.inputs[0]);L.new(mr(r2.outputs[0],.35,.65,0,1),dz.inputs[1]);dz2=nd('ShaderNodeMath',operation='MULTIPLY');L.new(dz.outputs[0],dz2.inputs[0]);dz2.inputs[1].default_value=desgaste;c=mez(dz2.outputs[0],c,(.62,.56,.46,1) if not metal else (.95,.93,.9,1))
    sep=nd('ShaderNodeSeparateXYZ');L.new(geo.outputs['Position'],sep.inputs[0]);mu=nd('ShaderNodeMath',operation='MULTIPLY');L.new(mr(sep.outputs[2],.75,.0,0,1),mu.inputs[0]);L.new(mr(r1.outputs[0],.3,.7,.2,1),mu.inputs[1]);mu2=nd('ShaderNodeMath',operation='MULTIPLY');L.new(mu.outputs[0],mu2.inputs[0]);mu2.inputs[1].default_value=mugre;c=mez(mu2.outputs[0],c,srgb('#4a3a28'))
    c=mez(mr(r2.outputs[0],.3,.7,.14*RUIDO[0],0),c,(0,0,0,1));gr=nd('ShaderNodeCombineColor');[L.new(aov,gr.inputs[i]) for i in range(3)];c=mez(1.,c,gr.outputs[0],'MULTIPLY')
    e=nd('ShaderNodeEmission');L.new(c,e.inputs[0]);e.name='ecolor'
    ru=mr(r2.outputs[0],.3,.7,max(rug-.1*RUIDO[0],.05),min(rug+.1*RUIDO[0],1));cc=nd('ShaderNodeCombineColor');cc.inputs[0].default_value=1;L.new(ru,cc.inputs[1]);cc.inputs[2].default_value=metal;e2=nd('ShaderNodeEmission');L.new(cc.outputs[0],e2.inputs[0]);e2.name='eorm'
    su=nd('ShaderNodeMath',operation='ADD');L.new(t.outputs[0],su.inputs[0]);x=nd('ShaderNodeMath',operation='MULTIPLY');L.new(r2.outputs[0],x.inputs[0]);x.inputs[1].default_value=.5*RUIDO[0];L.new(x.outputs[0],su.inputs[1]);bu=nd('ShaderNodeBump');bu.inputs['Strength'].default_value=rel;bu.inputs['Distance'].default_value=esc*.09;L.new(su.outputs[0],bu.inputs['Height']);bs=nd('ShaderNodeBsdfDiffuse');bs.name='bnor';L.new(bu.outputs[0],bs.inputs['Normal']);nd('ShaderNodeOutputMaterial',name='sal',is_active_output=True);return m
def usa(paso):
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.nodes.get('sal') and m.node_tree.nodes.get(paso):m.node_tree.links.new(m.node_tree.nodes[paso].outputs[0],m.node_tree.nodes['sal'].inputs[0])
LUZ=[]  # con algo dentro, hornea también el mapa de luz propia
def bordea(o,w,n='borde'):
    a=o.data.attributes.get(n)
    if a:o.data.attributes.remove(a)
    a=o.data.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',np.asarray(w,'f4'))
def capas_uv(o,n='final'):
    if n not in o.data.uv_layers:o.data.uv_layers.new(name=n)
    o.data.uv_layers.active=o.data.uv_layers[n];return o
def activa(L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
def edita(L,f):
    activa(L);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');f();bpy.ops.object.mode_set(mode='OBJECT')
def baja(o,tris,nombre=None):
    """Copia reducida a unos `tris` triángulos."""
    n=o.copy();n.data=o.data.copy();n.name=nombre or o.name+'_b';bpy.context.scene.collection.objects.link(n);t=sum(len(p.vertices)-2 for p in n.data.polygons)
    if t>tris:modif(n,'DECIMATE',ratio=tris/t,use_collapse_triangulate=True)
    else:modif(n,'TRIANGULATE')
    return aplica(n)
def sangra(f,fondo):
    """Extiende cada isla hacia fuera: así no se mezclan colores de prendas vecinas."""
    from PIL import Image
    q=np.asarray(Image.open(f).convert('RGBA')).astype('f4');m=q[...,3]>127;c=np.where(m[...,None],q[...,:3],0).astype('f4')
    for _ in range(24):
        w=np.zeros(m.shape,'f4');t=np.zeros_like(c)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
            r=np.roll(m,(dy,dx),(0,1));t+=np.roll(c,(dy,dx),(0,1))*r[...,None];w+=r
        n=~m&(w>0);c[n]=(t[n]/w[n][:,None]);m=m|n
    c[~m]=fondo;Image.fromarray(c.clip(0,255).astype('u1'),'RGB').save(f)
def hornea(pares,S,archivo,extr=.012,muestras=6,grupos=None):
    """pares: [(alta, baja)]. Todas las bajas comparten la UV 'final'. Devuelve rutas color, normal, orm."""
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=muestras;sc.cycles.use_denoising=False;sc.render.threads_mode='AUTO';sc.render.bake.margin=0;out=[]
    ims={}
    mb=bpy.data.materials.new('destino');mb.use_nodes=True;nt=mb.node_tree.nodes.new('ShaderNodeTexImage');mb.node_tree.nodes.active=nt
    for k,b in pares:
        b.data.materials.clear();b.data.materials.append(mb);b.data.uv_layers.active=b.data.uv_layers['final'];b.data.uv_layers['final'].active_render=True;b.hide_render=True;k.hide_render=False
    unidas=[];altas=[k for k,_ in pares]
    for g in grupos or [[i] for i in range(len(pares))]:
        cs=[]
        for i in g:
            c=pares[i][1].copy();c.data=pares[i][1].data.copy();bpy.context.scene.collection.objects.link(c);cs.append(c)
        activa(cs)
        if len(cs)>1:bpy.ops.object.join()
        cs[0].data.uv_layers.active=cs[0].data.uv_layers['final'];cs[0].hide_render=True;unidas.append((cs[0],[pares[i][0] for i in g]))
    for paso,tipo,cs in(('ecolor','EMIT','sRGB'),('eorm','EMIT','Non-Color'),('bnor','NORMAL','Non-Color'))+((('eluz','EMIT','sRGB'),) if LUZ else ()):
        sc.cycles.samples=(2 if os.environ.get('RAPIDO') else max(muestras,RUIDO[1]) if paso=='ecolor' else muestras) if paso not in('eorm','eluz') else 1
        usa(paso);im=bpy.data.images.new(paso,S,S,alpha=True);im.colorspace_settings.name=cs;im.generated_color=(0,0,0,0);nt.image=im
        for b,ks in unidas:
            tb=time.time()
            if paso!='ecolor':
                for q in altas:q.hide_render=q not in ks
            activa([b]);[k.select_set(True) for k in ks];b.hide_render=False;bpy.context.view_layer.objects.active=b
            bpy.ops.object.bake(type=tipo,use_selected_to_active=True,cage_extrusion=extr,max_ray_distance=extr*2.5,use_clear=False,margin=0);b.hide_render=True;print('    horno',paso,len(ks),sum(len(q.data.polygons) for q in ks),'%.1f s'%(time.time()-tb),flush=True)
        f=f'{AQUI}/{archivo}_{paso}.png';im.filepath_raw=f;im.file_format='PNG';im.save();sangra(f,(128,128,255) if paso=='bnor' else (0,0,0) if paso=='eluz' else (90,80,72));out.append(f)
    return out
def saca(o,W=None):
    """Malla final para el GLB: vértices por esquina única con normal, UV y pesos."""
    from salida import cuatro
    m=o.data;m.calc_loop_triangles();n=len(m.loops);li=np.empty(n,int);m.loops.foreach_get('vertex_index',li);uv=np.empty(n*2);m.uv_layers['final'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);nn=np.empty(n*3);m.corner_normals.foreach_get('vector',nn);nn=a2(nn.reshape(-1,3));T=np.empty(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('loops',T);V=verts(o)
    k=np.concatenate([li[:,None],np.round(uv*8192),np.round(nn*50)],1);u,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);j,w=cuatro(W[li[ix]]);q=uv[ix].copy();q[:,1]=1-q[:,1];return dict(V=V[li[ix]],N=nn[ix],UV=q,J=j,W=w,I=inv.ravel()[T].reshape(-1,3))
