import sys,io
from sastre import *;from cuerpos import *;from salida import *;from pelos import *;from pelos import _hex
from PIL import Image,ImageFilter
import time,os;T0=time.time();RAP=bool(os.environ.get('RAPIDO'))
def reloj(x):print('  %5.1f s'%(time.time()-T0),x,flush=True)
KIT=os.environ.get('ORIGEN',os.path.dirname(os.path.abspath(__file__))+'/origen')+'/';n_=JUEGO.index
OREJAS=np.unique(np.concatenate([i[np.linalg.norm(d,axis=1)>.045] for i,d in(target('ears/%s-ear-scale-incr'%q) for q in'lr')]))
class Taller:
    def __init__(s,id):
        s.id=id;s.g=G(KIT+id+'_LOD1.glb');s.h,s.p=humano(id);N,old,B=nuevo_bind(s.g,s.h);s.rg=np.random.default_rng(5)
        s.dir={q:(lambda v,q=q:B['Elbow_Joint_'+q][:3,:3]@old['Elbow_Joint_'+q][:3,:3].T@(np.array(v,float)/np.linalg.norm(v))) for q in'LR'}
        gi={}
        for q,v in s.p.get('empuna',{}).items():
            f=lambda b:s.h.H[s.h.b(b+'.'+q)];lat=f('finger2-1')-f('finger5-1');d=s.dir[q](v);d=d if d@lat>0 else -d;gi['wrist.'+q]=rot(lat,d)
        if gi:s.h.posa(gi)
        s.N,s.old,s.B=nuevo_bind(s.g,s.h);s.C=[s.N.index(n if n in s.N else 'Pelvis_Chassis' if n[:3] in('Leg','Kne') else 'Head_Helm_Assembly') for n in JUEGO];limpia();s.img=losetas();s.c=Cuerpo(s.h);s.pr=[];s.puno={}
        for q in'LR':
            f=lambda b:s.h.H[s.h.b(b+'.'+q)];s.puno[q]=(f('finger3-1')+f('finger3-2')+f('finger3-3')+f('wrist')*.0+s.h.T[s.h.b('finger3-3.'+q)])/4
        s.at=Atlas();s.ca=Cartas(s.at);s.cabeza()
    def cabeza(s):
        c=s.c;m=(c.dom==n_('Head_Helm_Assembly'))|(c.dom==n_('Articulated_Lower_Jaw'));v=c.V[m];s.coro=v[:,1].max();s.menton=c.V[c.dom==n_('Articulated_Lower_Jaw'),1].min();s.cc=np.array([0,(s.coro+s.menton)/2+.02,(v[:,2].max()-.02+v[:,2].min())/2]);s.hh=s.coro-s.menton;s.cabV=m
        cr=v[v[:,1]>s.menton+.62*s.hh];s.rx=cr[:,0].max();s.zf=cr[:,2].max();s.zb=cr[:,2].min()
    def mat(s,n,tile,*a,**k):return material(n,tile,*a,img=s.img,**k)
    def pon(s,o,W,tris,escala=1.):
        """Registra una prenda (alta resolución) con su función de pesos o hueso rígido."""
        o['tris']=tris;s.pr.append((o,W,escala));return o
    def rig(s,hueso):
        w=np.zeros(13);w[n_(hueso)]=1;return lambda V:np.tile(w,(len(V),1))
    def pieza(s,nom,g,mat,W,tris,escala=1.,**k):return s.pon(obj(nom,g[0],g[1],mat,g[2],**k),W,tris,escala)
    def concha(s,nom,sel,off,mat,suave=6,sub=1,fin=1):
        q=s.c.concha(sel,off,suave,fin=fin);o=obj(nom,q['V'],q['F'],mat,s.c.cil(q['V'],q['F']));o['bord']=0;s.ult=q
        if sub:subdiv(o,sub)
        return o
    # ------------------------------------------------------------ piel visible
    def piel(s,vis,tris,color=(1,1,1,1),mezcla=0.,arr=.5,extra=None,cabeza=2.1):
        c=s.c;F=np.array([f for f in FV if vis[f].all()]);ix=np.array([i for i,f in enumerate(FV) if vis[f].all()]);u,inv=np.unique(F,return_inverse=True);F2=inv.reshape(F.shape);V=c.V[u];o=obj('piel',V,F2,None,UV[FU[ix]])
        im=Image.open(AS+'web/textures/'+s.p['piel']).convert('RGB');a=np.asarray(im).astype(float)/255;l=a.mean(2);suave=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(9))).astype(float)/255;hp=((l-suave)*2.2+.5).clip(0,1)
        def img(n,q,cs):
            i=bpy.data.images.new(n,1024,1024,alpha=False,float_buffer=True) if cs!='sRGB' else bpy.data.images.new(n,1024,1024,alpha=False);i.colorspace_settings.name=cs;p=np.ones((1024,1024,4),'f4');p[...,:3]=q if q.ndim==3 else q[...,None];i.pixels.foreach_set(p[::-1].ravel());i.update();i.pack();return i
        m=bpy.data.materials.new('piel');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();uvn=N.new('ShaderNodeUVMap');uvn.uv_map='cil';t=N.new('ShaderNodeTexImage');t.image=img('sk',a,'sRGB');L.new(uvn.outputs[0],t.inputs[0]);t2=N.new('ShaderNodeTexImage');t2.image=img('hp',hp,'Non-Color');L.new(uvn.outputs[0],t2.inputs[0])
        def mez(f,a_,b_,modo):
            x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=modo
            if isinstance(f,(int,float)):x.inputs[0].default_value=f
            else:L.new(f,x.inputs[0])
            for i,q in((6,a_),(7,b_)):
                if isinstance(q,tuple):x.inputs[i].default_value=q
                else:L.new(q,x.inputs[i])
            return x.outputs[2]
        def mr(src,*v):
            x=N.new('ShaderNodeMapRange');[setattr(x.inputs[i+1],'default_value',q) for i,q in enumerate(v)];L.new(src,x.inputs[0]);return x.outputs[0]
        geo=N.new('ShaderNodeNewGeometry');n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=14;n1.inputs['Detail'].default_value=8;L.new(geo.outputs['Position'],n1.inputs['Vector']);n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=420;n2.inputs['Detail'].default_value=3;L.new(geo.outputs['Position'],n2.inputs['Vector'])
        q=t.outputs[0]
        if mezcla:q=mez(mezcla,q,color,'COLOR')
        q=mez(1.,q,color if not mezcla else tuple(x*s.p.get('luzpiel',1.) for x in(.36,.37,.33))+(1,),'MULTIPLY');q=mez(mr(n1.outputs[0],.42,.75,0,.3),q,(.45,.2,.14,1) if not mezcla else (.05,.07,.02,1),'MULTIPLY')
        at=N.new('ShaderNodeAttribute');at.attribute_name='pint';atc=N.new('ShaderNodeAttribute');atc.attribute_name='pintc';q=mez(at.outputs['Fac'],q,atc.outputs['Color'],'MIX')
        ao=N.new('ShaderNodeAmbientOcclusion');ao.samples=16;ao.inputs['Distance'].default_value=.06;gr=N.new('ShaderNodeCombineColor');z=mr(ao.outputs['AO'],.1,.95,.25,1)
        for i in range(3):
            if i==0:L.new(mr(ao.outputs['AO'],.1,.9,.42,1),gr.inputs[0])
            else:L.new(z,gr.inputs[i])
        q=mez(1.,q,gr.outputs[0],'MULTIPLY');e=N.new('ShaderNodeEmission');e.name='ecolor';L.new(q,e.inputs[0]);cc=N.new('ShaderNodeCombineColor');cc.inputs[0].default_value=1;cc.inputs[2].default_value=0;L.new(mr(n1.outputs[0],.3,.7,.42,.62),cc.inputs[1]);e2=N.new('ShaderNodeEmission');e2.name='eorm';L.new(cc.outputs[0],e2.inputs[0])
        su=N.new('ShaderNodeMath');su.operation='MULTIPLY_ADD';L.new(n2.outputs[0],su.inputs[0]);su.inputs[1].default_value=.35;L.new(t2.outputs[0],su.inputs[2]);bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=arr;bu.inputs['Distance'].default_value=.0035;L.new(su.outputs[0],bu.inputs['Height']);bs=N.new('ShaderNodeBsdfDiffuse');bs.name='bnor';L.new(bu.outputs[0],bs.inputs['Normal']);sa=N.new('ShaderNodeOutputMaterial');sa.name='sal'
        o.data.materials.append(m);pt=np.zeros(len(V));pc=np.tile(srgb(s.p.get('pintura','#1a2a3a')),(len(V),1)).astype(float)
        if callable(extra):pt=extra(V)
        elif extra:
            for f_,col_ in extra:
                k_=f_(V)*1.;n_a=k_+pt*(1-k_);q_=np.where(n_a>1e-6,k_/np.maximum(n_a,1e-6),0)[:,None];pc[:,:3]=pc[:,:3]*(1-q_)+np.array(srgb(col_)[:3])*q_;pt=n_a
        aa=o.data.attributes.new('pint','FLOAT','POINT');aa.data.foreach_set('value',pt.astype('f4'));ab_=o.data.attributes.new('pintc','FLOAT_COLOR','POINT');pc[:,3]=1;ab_.data.foreach_set('color',pc.astype('f4').ravel());alta=o;subdiv(alta,1)
        # baja: conserva las costuras de MakeHuman y da más sitio a la cabeza
        def trozo(sel,tr):
            fk=[k for k,f in enumerate(F2) if sel(V[f].mean(0))];ff=F2[fk];uu,iv=np.unique(ff,return_inverse=True);o2=obj('piel_b',V[uu],iv.reshape(ff.shape),None,UV[FU[ix[fk]]]);modif(o2,'DECIMATE',ratio=min(1,tr/(2*len(ff))),use_collapse_triangulate=True);return aplica(o2)
        arriba=lambda p:abs(p[0])<.21 and p[1]>s.menton-.14;esc=lambda p:arriba(p) and p[2]>s.cc[2]+.01 and p[1]>s.menton-.02
        hay=lambda f:any(f(V[q_].mean(0)) for q_ in F2);LL=[trozo(f_,n_t) for f_,n_t in((esc,tris*.5),(lambda p:arriba(p) and not esc(p),tris*.17),(lambda p:not arriba(p),tris*.33)) if hay(f_)];activa(LL);(bpy.ops.object.join() if len(LL)>1 else None);lo=LL[0]
        capas_uv(lo);d=lo.data.uv_layers['cil'].data;f=lo.data.uv_layers['final'].data;me=lo.data;Vb=verts(lo)
        for p in me.polygons:
            k=cabeza if Vb[list(p.vertices)].mean(0)[1]>s.menton-.1 and abs(Vb[list(p.vertices)].mean(0)[0])<.2 else 1.
            for l in p.loop_indices:f[l].uv=(d[l].uv[0]*k,d[l].uv[1]*k)
        edita([lo],lambda:bpy.ops.uv.pack_islands(margin=.006,rotate=True,scale=True));alta.hide_render=False;P=s.c.P[u]
        kd=KDTree(len(V));[kd.insert(Vector(v),i) for i,v in enumerate(V)];kd.balance();s.lp=lo;s.lpW=np.array([P[kd.find(Vector(v))[1]] for v in Vb]);s.alta=alta
    # ------------------------------------------------------------ ojos, cejas, dientes
    def rostro(s,cejas='eyebrow004',tono=('#2a1a10','#6a4a2a'),pest=True,brillo=None,ojos=None,oculto=False,dientes=True):
        if cejas:
            T=Image.open(AS+'textures/eyebrows_'+cejas+'.png').convert('RGBA');s.at.pon('ceja',tinte(T,*tono).resize((256,256),Image.LANCZOS),0,768);e=s.h.proxy('eyebrows_'+cejas);s.ca.malla(e['V'],e['F'],e['FU'],e['UV'],pesos(e['W']),'ceja')
        if pest:
            s.at.pon('pest',Image.open(AS+'textures/eyelashes_eyelashes01.png').convert('RGBA').resize((256,256),Image.LANCZOS),256,768);e=s.h.proxy('eyelashes_eyelashes01');s.ca.malla(e['V'],e['F'],e['FU'],e['UV'],pesos(e['W']),'pest')
        e=s.h.proxy('eyes_high-poly');s.ojo=desdobla(e['V'],e['F'],e['FU'],e['UV'],pesos(e['W']));im=Image.open(AS+'textures/'+s.p['ojos']).convert('RGBA');fo=Image.new('RGBA',im.size,(235,228,220,255));fo.alpha_composite(im);s.ojoim=fo.convert('RGB').resize((256,256),Image.LANCZOS)
        if ojos:s.ojoim=Image.fromarray((np.asarray(s.ojoim)*(np.array(_hex(ojos))/255)).clip(0,255).astype('u1'))
        # solo la mitad que se ve, sin la córnea transparente repetida
        V=s.ojo['V'];I=s.ojo['I'];Nn=s.ojo['N'];al=np.asarray(im)[...,3];uu=s.ojo['UV'][I].mean(1);tr_=al[(uu[:,1]*im.height).astype(int).clip(0,im.height-1),(uu[:,0]*im.width).astype(int).clip(0,im.width-1)]>128;k=(Nn[I].mean(1)[:,2]>.1)&tr_;s.ojo['I']=I[k];s.compacta(s.ojo)
        e=s.h.proxy('eyes_low-poly');s.ojo2=desdobla(e['V'],e['F'],e['FU'],e['UV'],pesos(e['W']));q_=s.ojo2;q_['I']=q_['I'][q_['N'][q_['I']].mean(1)[:,2]>.1];s.compacta(q_)
        if not dientes:return
        d=s.h.proxy('teeth_teeth_base');d['V']=d['V'].copy();cx_=d['V'].mean(0);d['V']=cx_+(d['V']-cx_)*[.86,.92,.92]-[0,0,.003];o=obj('dientes',d['V'],d['F'],s.mat('dientes','cuero','#cabd98','#9a8658',.3,0,esc=.03,rel=.15,mugre=0),d['UV'][d['FU']]*.05);w=pesos(d['W']);kd=KDTree(len(w));[kd.insert(Vector(v),i) for i,v in enumerate(d['V'])];kd.balance();s.pon(o,lambda V:np.array([w[kd.find(Vector(v))[1]] for v in V]),260,.6)
    def compacta(s,m):
        u,i=np.unique(m['I'],return_inverse=True);m['I']=i.reshape(-1,3)
        for k in('V','N','UV','J','W'):m[k]=m[k][u]
    def cerca(s,V):return s.c.pesa(np.atleast_2d(V),6)
    def grupos(s,d=.055):
        """Prendas que no se tocan se hornean a la vez."""
        K=[];G_=[]
        for o,b,_ in s.bajas:
            v=verts(o);v=v[::max(1,len(v)//1500)];k=KDTree(len(v));[k.insert(Vector(x),i) for i,x in enumerate(v)];k.balance();K.append((k,v[::max(1,len(v)//300)]))
        for i,(k,v) in enumerate(K):
            for g in G_:
                if all(min(K[j][0].find(Vector(x))[2] for x in v)>d and min(k.find(Vector(x))[2] for x in K[j][1])>d for j in g):g.append(i);break
            else:G_.append([i])
        return G_
    def raices(s,f,n):
        c=s.c;V=c.V;q=[i for i in np.setdiff1d(np.where(s.cabV)[0],OREJAS) if f((V[i,1]-s.menton)/s.hh,V[i,0]/s.rx,(V[i,2]-s.cc[2])/(s.zf-s.cc[2]),c.N[i])];s.rg.shuffle(q);return q[:n]
    def tira(s,i,L,dirs,an,nom,seg=5,caida=.6,fuera=.35,w=None,onda=0.,cae=0.):
        c=s.c;V=c.V;cen=s.cc-[0,0,.02];p=V[i]-c.N[i]*.004;d=np.array(dirs,float)+c.N[i]*fuera;d/=np.linalg.norm(d);P_=[p];pg=c.P[i] if w is None else w;f=s.rg.uniform(0,6)
        for k in range(seg-1):
            d=d+np.array([0,-1,0])*caida/seg*1.6+onda*np.array([np.sin(k*1.7+f),0,np.cos(k*2.1+f)]);d/=np.linalg.norm(d);q=P_[-1]+d*L/(seg-1);h=c.b.find_nearest(Vector(q),.12)
            if h[0] is not None:
                v=q-np.array(h[0]);e=v@np.array(h[1])
                if e<.022+cae:q=q+np.array(h[1])*(.022+cae-e)
            P_.append(q)
        P_=np.array(P_);la=np.cross(c.N[i],P_[1]-P_[0]);la=la/np.linalg.norm(la) if np.linalg.norm(la)>.002 else np.array([1,0,0]);t=np.linspace(0,1,seg)[:,None]
        # al bajar pasa de seguir a la cabeza a descansar en el tronco
        k=np.clip((s.menton+.02-P_[:,1])/.16,0,.85)[:,None];to=np.zeros(13);to[1]=1;s.ca.carta(P_,la,np.interp(t[:,0],[0,.25,.75,1],[.8,1,1,.8])*an,nom,pg*(1-k)+to*k if w is None else pg,cen)
    def trenza(s,P_,r,mat,tris=420,vueltas=7,nom='trenza'):
        """Tres cabos que se cruzan a lo largo de una curva."""
        P_=np.array(P_,float);t=np.linspace(0,1,64);Q=np.stack([np.interp(t,np.linspace(0,1,len(P_)),P_[:,k]) for k in range(3)],1);k_=np.ones(9)/9
        for _ in range(2):Q=np.stack([np.convolve(np.pad(Q[:,k],4,'edge'),k_,'valid') for k in range(3)],1)
        T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);A=np.cross(T,[0,0,1.]);A/=np.linalg.norm(A,axis=1,keepdims=True);B_=np.cross(A,T);e=np.interp(t,[0,.1,.85,1],[.9,1,.75,.35])[:,None];gs=[]
        for j in range(3):
            f=t*vueltas*2*np.pi+j*2.094;gs.append(tubo(Q+r*e*(np.sin(f)[:,None]*A+.55*np.sin(2*f)[:,None]*B_),r*.72*e[:,0],8,plano=.85))
        def w(V):
            o=np.zeros((len(V),13));k=np.clip((s.menton+.05-V[:,1])/.18,0,1);o[:,3]=1-k;o[:,1]=k;return o
        return s.pieza(nom,une(*gs),mat,w,tris),Q
    def poncho(s,nom,r1,mat,tris,y0=None,rasga=.0,n=96,m=26,seed=3,r0=.085,cuadros=34,flex=.4,off=.0,pico=0.,sobre=(),fin=1):
        """Paño redondo que cae sobre los hombros: lo resuelve la simulación."""
        rg=np.random.default_rng(seed);c=s.c;th=np.linspace(0,2*np.pi,n,endpoint=False);z0=c.J('neck01')[2];y0=y0 or c.cuello+.035;L=[];co=np.interp(th,np.linspace(0,2*np.pi,41),np.r_[rg.uniform(0,1,40),0])*rasga
        for t in np.linspace(0,1,m):
            r=r0+(r1*(1-co)+pico*np.maximum(0,np.cos(th))**3-r0)*t;L.append(np.stack([r*np.sin(th),np.full(n,y0+.012-.03*t)+.012*np.sin(9*th)*t,z0+r*np.cos(th)],1))
        for x in sobre:choca(x,.004)
        g=anillos(L);o=obj(nom,g[0],g[1],mat,g[2]);f=np.arange(len(g[0]))//n;simula(o,(f<=1)*1.,cuadros,.3,12,flex,0);bordea(o,(f>=m-2)*1.);subdiv(o,fin)
        def w(V):
            p=c.pesa(V,14);to=np.zeros(13);to[1]=1;return p*.65+to*.35
        return s.pon(o,w,tris)
    # ------------------------------------------------------------ remate
    def acaba(s,S=1024,extr=.012):
        reloj('modelado')
        if os.environ.get('SECO'):reloj('fin seco %d'%sum(o['tris'] for o,_,_ in s.pr));os._exit(0)
        if RAP:S=512
        usa('ecolor');s.bajas=[];col=bpy.data.objects.get('cuerpo')
        if col:bpy.data.objects.remove(col)
        for o,_,_ in s.pr:o.modifiers.clear()
        for o,W,k in s.pr:
            b=baja(o,o['tris']);capas_uv(b);edita([b],lambda:bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0,area_weight=.3,scale_to_bounds=False));
            # misma densidad de textura para todas, con el factor de cada prenda
            m=b.data;V=verts(b);ar=sum(p.area for p in m.polygons);uv=np.empty(len(m.loops)*2);m.uv_layers['final'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);au=0
            for p in m.polygons:
                q=uv[list(p.loop_indices)];x,y=q[:,0],q[:,1];au+=abs(x@np.roll(y,1)-y@np.roll(x,1))/2
            m.uv_layers['final'].data.foreach_set('uv',(uv*math.sqrt(ar/max(au,1e-9))*k).ravel());s.bajas.append((o,b,W))
        edita([b for _,b,_ in s.bajas],lambda:bpy.ops.uv.pack_islands(margin=.004,rotate=True,scale=True))
        gr=s.grupos();reloj('uv y %d grupos de %d'%(len(gr),len(s.bajas)))
        s.tr=hornea([(o,b) for o,b,_ in s.bajas],S,'t_'+s.id,extr,grupos=gr)
        for o,_ in [(o,b) for o,b,_ in s.bajas]:o.hide_render=False
        reloj('ropa horneada');s.tp=hornea([(s.alta,s.lp)],S,'tp_'+s.id,.006);reloj('piel horneada')
    def glb(s,out,brillo=0.,extra=(),emis=None):
        s._glb(out,brillo,extra);s._glb(out.replace('.glb','_2.glb'),brillo,extra,.2)
    def _glb(s,out,brillo,extra,red=0):
        J=lambda im,q=90,**k:(lambda b:(im.save(b,'JPEG',quality=q,**k),('image/jpeg',b.getvalue()))[1])(io.BytesIO());ab=lambda f:(lambda i:i.resize((i.width//2,i.height//2),Image.LANCZOS) if red else i)(Image.open(f).convert('RGB'));X=lambda w:w
        im=[J(ab(s.tp[0])),J(ab(s.tp[2]),88),J(ab(s.tr[0])),J(ab(s.tr[2]),88),J(ab(s.tr[1]),82),J(s.ojoim),('image/png',s.at.png(512 if red else 0))]
        T=lambda i:{'index':i}
        M=[dict(name=s.id+'_piel',pbrMetallicRoughness=dict(baseColorTexture=T(0),metallicFactor=0,roughnessFactor=.52),normalTexture=T(1)),dict(name=s.id+'_ropa',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=T(2),metallicRoughnessTexture=T(4),metallicFactor=1,roughnessFactor=1),normalTexture=T(3)),dict(name=s.id+'_ojos',pbrMetallicRoughness=dict(baseColorTexture=T(5),metallicFactor=0,roughnessFactor=.08)),dict(name=s.id+'_pelo',doubleSided=True,alphaMode='MASK',alphaCutoff=.42,pbrMetallicRoughness=dict(baseColorTexture=T(6),metallicFactor=0,roughnessFactor=.62))]
        if brillo:M[2].update(emissiveTexture=T(5),emissiveFactor=[brillo]*3)
        bj=s.bajas;lp,lw,ca=s.lp,s.lpW,s.ca
        if red:
            nt=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
            Vb=verts(lp);lp=baja(lp,nt(lp)*.27);kd=KDTree(len(Vb));[kd.insert(Vector(v),i) for i,v in enumerate(Vb)];kd.balance();lw=np.array([lw[kd.find(Vector(v))[1]] for v in verts(lp)]);bj=[(o,baja(b,max(12,nt(b)*red)),W) for o,b,W in bj if nt(b)>30];ca=ca.poda()
        L=[dict(saca(lp,lw),mat=0)]
        P=[saca(b,W(verts(b))) for _,b,W in bj];L.append(dict(s.junta(P),mat=1));oo=s.ojo2 if red else s.ojo;L.append(dict(oo,mat=2,J=oo['J'].copy()));L.append(dict(ca.saca(),mat=3));L+=[dict(x[0],mat=len(M)+i,J=x[0]['J'].copy()) for i,x in enumerate(extra)];M+=[x[1] for x in extra];im+=getattr(s,'mas',[]);L=[q for q in L if len(q['I']) and not(getattr(s,'tapado',False) and q['mat'] in(2,3) and not(q['mat']==3 and s.ca.L))]
        for q in L:q['J']=np.array(s.C+list(range(13,len(s.N))) if len(s.N)==13 else s.C+[i for i in range(len(s.N)) if i not in s.C])[q['J'].astype(int)]
        escribe(out,s.g,s.N,s.B,L,M,im,s.id);import os;print(out,{M[q['mat']]['name']:len(q['I']) for q in L},sum(len(q['I']) for q in L),os.path.getsize(out)>>10,'KB')
    def junta(s,P):
        o=0;I=[]
        for p in P:I.append(p['I']+o);o+=len(p['V'])
        return {**{k:np.concatenate([p[k] for p in P]) for k in('V','N','UV','J','W')},'I':np.concatenate(I)}
def hacha(p,d,f,L=.62,filo=.2):
    """Hacha barbada: mango por p en la dirección d, filo hacia f. Devuelve (mango, hoja)."""
    d=d/np.linalg.norm(d);f=f-d*(f@d);f/=np.linalg.norm(f);l=np.cross(d,f);t=np.linspace(0,1,14);P=[p+d*(-.17+q*(L+.17))+f*.015*np.sin(q*3) for q in t];ma=tubo(P,(.0155 if L<.8 else .023)*(1+.12*np.cos(t*9)),10,arr=f,plano=.75);c=p+d*(L-.06)
    per=np.array([[-.03,.045],[.02,.05],[.07,.075],[.13,.135],[filo,.17],[filo+.022,.04],[filo+.015,-.08],[filo-.015,-.2],[.13,-.105],[.08,-.05],[.02,-.045],[-.03,-.04]]);an=[];
    pts=[];ny=10
    for w in(-1,1):
        for s_ in(1.,.93):
            pass
    V=[];F=[];n=len(per);gr=lambda x:.017*max(0.03,1-(max(x,0)/(filo+.02))**1.3)
    dens=np.concatenate([np.linspace(per[i],per[(i+1)%n],5)[:-1] for i in range(n)]);n=len(dens);ce=np.array([.09,0]);an=[1,.86,.6,.3]
    for w in(1,-1):
        for k in an:
            for q in dens:
                x,y=ce+(q-ce)*k;V.append(c+f*x+d*y+l*w*(gr(x) if k<1 else .0012))
        V.append(c+f*ce[0]+d*ce[1]+l*w*gr(ce[0]))
    M=len(an)*n+1
    for w in(0,1):
        for a in range(len(an)-1):
            for i in range(n):q=[w*M+a*n+i,w*M+a*n+(i+1)%n,w*M+(a+1)*n+(i+1)%n,w*M+(a+1)*n+i];F.append(q if w==0 else q[::-1])
        for i in range(n):q=[w*M+(len(an)-1)*n+i,w*M+(len(an)-1)*n+(i+1)%n,w*M+M-1,w*M+M-1];F.append(q[:3] if w==0 else q[:3][::-1])
    for i in range(n):F.append([i,M+i,M+(i+1)%n,(i+1)%n])
    V=np.array(V);U=[[((V[i]-c)@f,(V[i]-c)@d) for i in (q+[q[-1]])[:4]] for q in F];T=[];Q=[]
    for q,u in zip(F,U):T.append(q);Q.append(u[:len(q)])
    return ma,(V,T,Q)
def plano_uv(U):return [np.asarray(u) for u in U]
