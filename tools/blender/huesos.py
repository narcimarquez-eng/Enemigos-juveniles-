# Comprueba (y con --arregla corrige) que cada hueso en reposo coincida con su postura de unión.
import json,struct,sys,numpy as np
fix='--arregla' in sys.argv;malos=[];cz=0;fs=[a for a in sys.argv[1:] if a[0]!='-']
for f in fs:
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    if not j.get('skins'):continue
    s=j['skins'][0];q=j['accessors'][s['inverseBindMatrices']];v=j['bufferViews'][q['bufferView']]
    if 'EXT_meshopt_compression' in v.get('extensions',{}):cz+=1;continue
    o=v.get('byteOffset',0)+q.get('byteOffset',0);M=np.frombuffer(B[o:o+q['count']*64],'<f4').reshape(-1,4,4)
    W={i:np.linalg.inv(M[k].T.astype(float)) for k,i in enumerate(s['joints'])};pa={c:i for i,x in enumerate(j['nodes']) for c in x.get('children',[])};e=0
    for i in s['joints']:
        p=pa.get(i)
        if p in W:L=np.linalg.inv(W[p])@W[i]
        elif p is not None and j['nodes'][p].get('name')=='root' and not {'translation','rotation','scale','matrix'}&set(j['nodes'][p]):L=W[i]
        else:continue
        t=np.array(j['nodes'][i].get('translation',[0,0,0]));d=np.abs(L[:3,3]-t).max()
        if d>.002:e=max(e,d);j['nodes'][i]['translation']=[round(float(x),6) for x in L[:3,3]]
    if e:
        malos.append((f.split('/')[-1],round(float(e),3)))
        if fix:
            J=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();J+=b' '*(-len(J)%4);R=b[20+n:];open(f,'wb').write(b[:8]+struct.pack('<I',20+len(J)+len(R))+struct.pack('<I',len(J))+b'JSON'+J+R)
print(len(fs),'archivos',cz,'comprimidos',len(malos),'mal',malos)
