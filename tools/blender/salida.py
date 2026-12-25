# Escribe el GLB de juego: malla nueva + esqueleto y animaciones del modelo anterior, con proporciones humanas.
import json,struct,numpy as np
from glb import G
from humano import JUEGO,rot
def _q(q):x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def bind(g):
    ib=g.acc(g.j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    return [g.j['nodes'][k].get('name') for k in g.j['skins'][0]['joints']],ib
def nuevo_bind(g,h):
    """Matrices de reposo nuevas de cada hueso del juego a partir del humano h (ya en su pose)."""
    N,ib=bind(g);old={n:np.linalg.inv(m) for n,m in zip(N,ib)};J=lambda b:h.H[h.b(b)]
    P={'Pelvis_Chassis':J('root')*[0,1,1],'Torso_Main':J('spine04')*[0,1,1],'Neck_Assembly':J('neck01')*[0,1,1],'Head_Helm_Assembly':J('head')*[0,1,1],'Articulated_Lower_Jaw':J('jaw')*[0,1,1]}
    for s in'LR':P.update({'Arm_Or_Foreleg_'+s:J('upperarm01.'+s),'Elbow_Joint_'+s:J('lowerarm01.'+s),'Leg_'+s:J('upperleg01.'+s),'Knee_Hock_'+s:J('lowerleg01.'+s)})
    B={}
    for n in N:
        m=np.eye(4)
        if n in P:m[:3,3]=P[n]
        else: # alas y demás: pegadas a la espalda, algo más juntas
            m=old[n].copy();m[:3,3]=[np.sign(m[0,3])*.07,J('spine01')[1]-.02,J('spine01')[2]-.10]
        for s in'LR':
            if n=='Arm_Or_Foreleg_'+s or n=='Elbow_Joint_'+s:
                hu,co,mu=J('upperarm01.'+s),J('lowerarm01.'+s),J('wrist.'+s);oa=old['Arm_Or_Foreleg_'+s];oe=old['Elbow_Joint_'+s]
                if n[0]=='A':m[:3,:3]=rot((oe-oa)[:3,3],co-hu)@oa[:3,:3]
                else:m[:3,:3]=rot(oe[:3,:3]@np.array([.27 if s=='L' else -.27,-.93,.18]),mu-co)@oe[:3,:3]
        B[n]=m
    return N,old,B
def escribe(f,g,N,B,mallas,mats,imgs,nombre,esc=1.0):
    """mallas: [{V,N,UV,J,W,I,mat}]; imgs: [(mime,bytes)]"""
    j=g.j;bufs=[];acc=[];views=[]
    def A(a,ct,ty,tgt=None,norm=False,mm=False):
        a=np.ascontiguousarray(a);b=a.tobytes();o=sum(len(x) for x in bufs);bufs.append(b+b'\0'*(-len(b)%4));v={'buffer':0,'byteOffset':o,'byteLength':len(b)}
        if tgt:v['target']=tgt
        views.append(v);d={'bufferView':len(views)-1,'componentType':ct,'count':len(a),'type':ty}
        if norm:d['normalized']=True
        if mm:d['min']=a.reshape(len(a),-1).min(0).tolist();d['max']=a.reshape(len(a),-1).max(0).tolist()
        acc.append(d);return len(acc)-1
    nod=j['nodes'];nm=[n.get('name') for n in nod];sk=j['skins'][0]['joints'];par={c:i for i,n in enumerate(nod) for c in n.get('children',[])}
    viejo={nm[k]:np.array(nod[k].get('translation',[0,0,0]),float) for k in sk};nuevo={}
    for k in sk:
        n,q=nm[k],par[k];M=np.eye(4)  # nodos intermedios sin hueso: pueden traer escala (las alas cuelgan de uno a la mitad)
        def loc(i):
            x=nod[i];m=np.eye(4)
            if 'rotation' in x:m[:3,:3]=_q(x['rotation'])
            m[:3,:3]=m[:3,:3]*np.array(x.get('scale',[1,1,1]),float);m[:3,3]=x.get('translation',[0,0,0]);return m
        while nm[q] not in B and q in par:M=loc(q)@M;q=par[q]
        p=nm[q];M=(B[p] if p in B else loc(q))@M;t=(np.linalg.inv(M)@np.append(B[n][:3,3],1))[:3]
        nuevo[n]=t
    nodes=[];mapa={};
    quita=[i for i,n in enumerate(nod) if 'mesh' in n]
    for i,n in enumerate(nod):
        if i in quita:continue
        mapa[i]=len(nodes);nodes.append(dict(n))
    for n in nodes:
        if 'children' in n:n['children']=[mapa[c] for c in n['children'] if c in mapa]
        if n.get('name') in nuevo:n['translation']=nuevo[n['name']].tolist()
    k0=nuevo['Pelvis_Chassis'][1]/max(viejo['Pelvis_Chassis'][1],1e-6) if 'Pelvis_Chassis' in nuevo else 1.;anims=[];ts={}
    for a in j['animations']:
        ss=[];cs=[]
        for c in a['channels']:
            s=a['samplers'][c['sampler']];n=nm[c['target']['node']]
            if c['target']['node'] not in mapa:continue
            if s['input'] not in ts:
                ts[s['input']]=A(g.acc(s['input']).astype('f4').ravel(),5126,'SCALAR',mm=True)
            v=g.acc(s['output'])
            if c['target']['path']=='translation':
                if n in nuevo:v=(v-viejo[n])*k0+nuevo[n]
                o=A(v.astype('f4'),5126,'VEC3')
            elif c['target']['path']=='rotation':o=A(np.round(v*32767).astype('i2'),5122,'VEC4',norm=True)
            else:o=A(v.astype('f4'),5126,'VEC3')
            ss.append({'input':ts[s['input']],'output':o,'interpolation':s.get('interpolation','LINEAR')});cs.append({'sampler':len(ss)-1,'target':{'node':mapa[c['target']['node']],'path':c['target']['path']}})
        anims.append({'name':a['name'],'samplers':ss,'channels':cs})
    ib=np.stack([np.linalg.inv(B[n]).T for n in N]).astype('f4').reshape(-1,16)
    sib=A(ib,5126,'MAT4');ms=[];raiz=par.get(j['skins'][0]['joints'][0]);sc=j['scenes'][j.get('scene',0)]['nodes'];dentro=next(i for i,n in enumerate(nod) if any(c in quita for c in n.get('children',[]))) if any(c in quita for n in nod for c in n.get('children',[])) else None
    for q in mallas:
        J_,W_=q['J'].copy(),q['W'].copy()  # un hueso no puede repetirse en el mismo vértice
        for i in range(4):
            for k in range(i+1,4):r=(J_[:,i]==J_[:,k])&(W_[:,k]>0);W_[r,i]+=W_[r,k];W_[r,k]=0
        J_[W_<=0]=0;q['J'],q['W']=J_,W_
        nz=np.linalg.norm(q['N'],axis=1)<.5;q['N']=np.where(nz[:,None],[0.,1.,0.],q['N'])  # esquirlas sin área: normal válida
        at={'POSITION':A(q['V'].astype('f4'),5126,'VEC3',34962,mm=True),'NORMAL':A(q['N'].astype('f4'),5126,'VEC3',34962),'JOINTS_0':A(q['J'].astype('u1'),5121,'VEC4',34962)}
        w=np.round(q['W']*65535).astype('i8');w[:,0]+=65535-w.sum(1);at['WEIGHTS_0']=A(w.astype('u2'),5123,'VEC4',34962,norm=True)
        if q.get('UV') is not None:at['TEXCOORD_0']=A(q['UV'].astype('f4'),5126,'VEC2',34962)
        if q.get('C') is not None:at['COLOR_0']=A(np.round(np.clip(q['C'],0,1)*65535).astype('u2'),5123,'VEC4' if q['C'].shape[1]==4 else 'VEC3',34962,norm=True) if q['C'].shape[1]==4 else A(q['C'].astype('f4'),5126,'VEC3',34962)
        ms.append({'name':nombre+'_'+mats[q['mat']]['name'].split('_')[-1],'primitives':[{'attributes':at,'indices':A(q['I'].ravel().astype('u4' if len(q['V'])>65535 else 'u2'),5125 if len(q['V'])>65535 else 5123,'SCALAR',34963),'material':q['mat']}]})
        nodes.append({'name':ms[-1]['name'],'mesh':len(ms)-1,'skin':0})
        if dentro is not None:nodes[mapa[dentro]].setdefault('children',[]).append(len(nodes)-1)
    im=[]
    for mime,b in imgs:
        o=sum(len(x) for x in bufs);bufs.append(b+b'\0'*(-len(b)%4));views.append({'buffer':0,'byteOffset':o,'byteLength':len(b)});im.append({'bufferView':len(views)-1,'mimeType':mime})
    out={'asset':{'version':'2.0','generator':'taller Blender'},'scene':0,'scenes':[{'nodes':[mapa[i] for i in sc if i in mapa]+([] if dentro is not None else [i for i,n in enumerate(nodes) if 'mesh' in n])}],'nodes':nodes,'meshes':ms,'materials':mats,'skins':[{'inverseBindMatrices':sib,'joints':[mapa[k] for k in sk]}],'animations':anims,'accessors':acc,'images':im,'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],'textures':[{'source':i,'sampler':0} for i in range(len(im))]}
    B0=b''.join(bufs);out['bufferViews']=views;out['buffers']=[{'byteLength':len(B0)}];J=json.dumps(out,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
    open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(B0))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(B0),0x004E4942)+B0)
def cuatro(W):
    i=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,i,1);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);w[w<2e-3]=0;w/=np.maximum(w.sum(1,keepdims=True),1e-9);i[w==0]=0;return i,w
def normales(V,F):
    N=np.zeros_like(V)
    for t in ([[0,1,2],[0,2,3]] if F.shape[1]==4 else [[0,1,2]]):
        a,b,c=[V[F[:,k]] for k in t];n=np.cross(b-a,c-a)
        for k in t:np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def desdobla(V,F,FU,UV,W,N=None):
    """Vértices por esquina única (posición, uv) y triángulos."""
    N=normales(V,F) if N is None else N;c=np.stack([F.ravel(),FU.ravel()],1);u,inv=np.unique(c,axis=0,return_inverse=True);q=inv.reshape(F.shape);T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]) if F.shape[1]==4 else q
    j,w=cuatro(W[u[:,0]]);uv=UV[u[:,1]].copy();uv[:,1]=1-uv[:,1];return dict(V=V[u[:,0]],N=N[u[:,0]],UV=uv,J=j,W=w,I=T)
