# cola.py id... : al morir de espaldas, la cola se aparta a un lado o hacia los pies para no atravesar el suelo (n_<id>.glb y n_<id>_2.glb).
import sys,json,struct,numpy as np
from glb import G
from salida import _q
from muerte import carga
def eje(k,a):q=np.zeros(4);q[k]=np.sin(a/2);q[3]=np.cos(a/2);return q
def mul(a,b):x,y,z,w=a;X,Y,Z,W=b;return np.array([w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z])
def pose(g,t):
    j=g.j;N=j['nodes'];pa={c:i for i,n in enumerate(N) for c in n.get('children',[])};P={i:{k:np.array(n.get(k,d),float) for k,d in(('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1]))} for i,n in enumerate(N)}
    for c in next(a for a in j['animations'] if a['name']=='Death')['channels']:
        s=next(a for a in j['animations'] if a['name']=='Death')['samplers'][c['sampler']];T=g.acc(s['input']).ravel();v=g.acc(s['output']);k=c['target']['path'];x=np.array([np.interp(t*T[-1],T,v[:,m]) for m in range(v.shape[1])]);P[c['target']['node']][k]=x/np.linalg.norm(x) if k=='rotation' else x
    def w(i):p=P[i];m=np.eye(4);m[:3,:3]=_q(p['rotation'])*p['scale'];m[:3,3]=p['translation'];return w(pa[i])@m if i in pa else m
    return P,w,pa
def haz(id):
    g=G(f'n_{id}.glb');j=g.j;N=j['nodes'];sk=j['skins'][0];L=[N[k]['name'] for k in sk['joints']]
    if 'tail' not in L:return
    it=L.index('tail');nt=sk['joints'][it];ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)[it];V=[]
    for me in j['meshes']:
        for p in me['primitives']:a=p['attributes'];w_=g.acc(a['WEIGHTS_0']);V.append(g.acc(a['POSITION'])[(w_*(g.acc(a['JOINTS_0'])==it)).sum(1)>.7])
    V=np.concatenate(V);V=np.c_[V,np.ones(len(V))]@ib.T;P,w,pa=pose(g,.98);M=w(pa[nt]);t0=P[nt];q0=t0['rotation']
    y=lambda q:((np.c_[V[:,:3]@(_q(q)*t0['scale']).T+t0['translation'],np.ones(len(V))]@M.T)[:,1]).min()
    ini=y(q0)
    if ini>-.12:print(id,'cola bien',round(ini,2));return
    C=[(max(0,-.03-y(mul(mul(eje(1,b),eje(0,a)),q0)))*8+.12*(abs(a)+abs(b)),a,b) for a in np.radians(np.arange(-100,101,20)) for b in np.radians(np.arange(-100,101,20))];_,a,b=min(C);fin=y(mul(mul(eje(1,b),eje(0,a)),q0));print(id,'cola',round(ini,2),'->',round(fin,2),np.degrees([a,b]).round())
    for f in(f'n_{id}.glb',f'n_{id}_2.glb'):
        j,B=carga(f);g=G(f);A=next(x for x in j['animations'] if x['name']=='Death');n=next(i for i,x in enumerate(j['nodes']) if x.get('name')=='tail');c=next((c for c in A['channels'] if c['target']['node']==n and c['target']['path']=='rotation'),None)
        if c:s=A['samplers'][c['sampler']];v=g.acc(s['output'])
        else:
            r=next(c for c in A['channels'] if j['nodes'][c['target']['node']].get('name')=='body' and c['target']['path']=='rotation') if any(j['nodes'][c['target']['node']].get('name')=='body' for c in A['channels']) else next(c for c in A['channels'] if c['target']['path']=='rotation');s={'input':A['samplers'][r['sampler']]['input'],'interpolation':'LINEAR'};A['samplers'].append(s);A['channels'].append({'sampler':len(A['samplers'])-1,'target':{'node':n,'path':'rotation'}});v=np.tile(q0,(len(g.acc(s['input'])),1))
        T=g.acc(s['input']).ravel();up=[]
        for t in T:P,w,pa=pose(G(f),t/T[-1]);m=w(pa[n]);up.append(m[1,1]/np.linalg.norm(m[:3,1]))
        u=np.clip(1-np.array(up),0,1);v=np.array([(lambda r:r/np.linalg.norm(r))(mul(mul(eje(1,b*e),eje(0,a*e)),q)) for q,e in zip(v,u)])
        B+=b'\0'*(-len(B)%4);o=len(B)-8;d=v.astype('<f4').tobytes();B+=d;j['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':len(d)});j['accessors'].append({'bufferView':len(j['bufferViews'])-1,'componentType':5126,'count':len(v),'type':'VEC4'});s['output']=len(j['accessors'])-1;j['buffers'][0]['byteLength']=len(B)-8;B[:4]=struct.pack('<I',len(B)-8)
        t=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();t+=b' '*(-len(t)%4);open(f,'wb').write(b'glTF'+struct.pack('<II',2,20+len(t)+len(B))+struct.pack('<I',len(t))+b'JSON'+t+B)
for i in sys.argv[1:]:haz(i)
