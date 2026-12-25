# Suaviza el giro de la mandíbula: con un rostro humano, el del modelo antiguo dejaba la boca abierta en reposo.
import json,struct,sys,numpy as np
K={'Idle':.08,'Walk':.08}
for f in sys.argv[1:]:
    b=bytearray(open(f,'rb').read());n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o=28+n;hecho=set();r=[]
    assert not j.get('asset',{}).get('extras',{}).get('boca'),f+' ya corregido'
    for a in j['animations']:
        for c in a['channels']:
            if j['nodes'][c['target']['node']].get('name')=='Articulated_Lower_Jaw' and c['target']['path']=='rotation':
                i=a['samplers'][c['sampler']]['output']
                assert i not in hecho;hecho.add(i)
                x=j['accessors'][i];dt,es={5126:('<f4',1),5122:('<i2',32767)}[x['componentType']];v=j['bufferViews'][x['bufferView']];p=o+v.get('byteOffset',0)+x.get('byteOffset',0);q=np.frombuffer(b,dt,x['count']*4,p).reshape(-1,4).astype(float)/es;q*=np.sign(q[:,3:]+1e-9)
                g=2*np.arccos(np.clip(q[:,3],-1,1));e=q[:,:3]/np.maximum(np.linalg.norm(q[:,:3],axis=1,keepdims=True),1e-9);h=g*K.get(a['name'],.6);q=np.concatenate([e*np.sin(h/2)[:,None],np.cos(h/2)[:,None]],1);q=(np.round(q*es) if es>1 else q).astype(dt);b[p:p+q.nbytes]=q.tobytes();r.append((a['name'],round(float(np.degrees(g.max()))),round(float(np.degrees(h.max())))))
    j['asset'].setdefault('extras',{})['boca']=1;t=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();t+=b' '*(-len(t)%4);z=bytes(b[20+n:]);open(f,'wb').write(b'glTF'+struct.pack('<II',2,20+len(t)+len(z))+struct.pack('<I',len(t))+b'JSON'+t+z);print(f,r)
