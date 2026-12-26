# muerte.py id... : sube la animación de muerte lo que el tronco se hunda en el suelo (n_<id>.glb y n_<id>_2.glb). Se puede repetir sin acumular.
import sys,json,struct,numpy as np
from glb import G
from salida import _q
TR=('Pelvis','Torso','Neck','Head','Tail','Leg_','Arm_')
def carga(f):b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),bytearray(b[20+n:])
def hunde(f,t):
    g=G(f);j=g.j;N=j['nodes'];pa={c:i for i,n in enumerate(N) for c in n.get('children',[])};P={i:{k:np.array(n.get(k,d),float) for k,d in(('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1]))} for i,n in enumerate(N)}
    a=next(a for a in j['animations'] if a['name']=='Death')
    for c in a['channels']:
        s=a['samplers'][c['sampler']];T=g.acc(s['input']).ravel();v=g.acc(s['output']);k=c['target']['path'];x=np.array([np.interp(t*T[-1],T,v[:,m]) for m in range(v.shape[1])]);P[c['target']['node']][k]=x/np.linalg.norm(x) if k=='rotation' else x
    W={}
    def w(i):
        if i not in W:p=P[i];m=np.eye(4);m[:3,:3]=_q(p['rotation'])*p['scale'];m[:3,3]=p['translation'];W[i]=w(pa[i])@m if i in pa else m
        return W[i]
    sk=j['skins'][0];ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);M=np.stack([w(k)@ib[i] for i,k in enumerate(sk['joints'])]);ok=np.array([N[k]['name'].startswith(TR) for k in sk['joints']]);Y=[]
    for me in j['meshes']:
        for p in me['primitives']:
            at=p['attributes'];V=g.acc(at['POSITION']);J=g.acc(at['JOINTS_0']).astype(int);w_=g.acc(at['WEIGHTS_0']);w_=w_/w_.sum(1,keepdims=True);y=np.einsum('nk,nkj,nj->n',w_,M[J][:,:,1,:],np.c_[V,np.ones(len(V))]);Y.append(y[(w_*ok[J]).sum(1)>.6])
    return np.percentile(np.concatenate(Y),4)
for id in sys.argv[1:] if __name__=="__main__" else []:
    f=f'n_{id}.glb';h=min(hunde(f,t) for t in(.35,.65,.98));dy=max(0,-.03-h);print(id,round(float(h),2),'sube',round(float(dy),2))
    if dy<.02:continue
    for f in(f,f'n_{id}_2.glb'):
        j,b=carga(f);g=G(f);a=next(a for a in j['animations'] if a['name']=='Death');c=next(c for c in a['channels'] if c['target']['path']=='translation' and j['nodes'][c['target']['node']]['name']=='Pelvis_Chassis');s=a['samplers'][c['sampler']];k=s['output'];A=j['accessors'][k];assert A['componentType']==5126
        assert sum(x['output']==k for q in j['animations'] for x in q['samplers'])==1
        o=8+j['bufferViews'][A['bufferView']].get('byteOffset',0)+A.get('byteOffset',0);v=np.frombuffer(bytes(b[o:o+12*A['count']]),'<f4').reshape(-1,3).copy();assert np.allclose(v,g.acc(k));v[:,1]+=dy;b[o:o+12*A['count']]=v.astype('<f4').tobytes()
        if 'min' in A:A['min']=v.min(0).tolist();A['max']=v.max(0).tolist()
        t=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();t+=b' '*(-len(t)%4);open(f,'wb').write(b'glTF'+struct.pack('<II',2,20+len(t)+len(b))+struct.pack('<I',len(t))+b'JSON'+t+b)
