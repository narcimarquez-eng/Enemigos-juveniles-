# Adelanta el golpe de SpecialSkill de los protagonistas al 42 % de la animación, que es cuando estallan las partículas. Uso: python golpe.py n_nico.glb n_nico_2.glb
import json,struct,sys,numpy as np
for f in sys.argv[1:]:
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    a=next(x for x in j['animations'] if x['name']=='SpecialSkill')
    if a.get('extras',{}).get('golpe'):print(f,'ya estaba');continue
    dur=max(j['accessors'][s['input']]['max'][0] for s in a['samplers']);N={}
    for s in a['samplers']:
        i=s['input']
        if i not in N:
            q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];o=v.get('byteOffset',0)+q.get('byteOffset',0);t=np.frombuffer(B[o:o+4*q['count']],'<f4')/dur
            t=np.interp(t,[0,.30,.56,1],[0,.23,.42,1]).astype('<f4')*np.float32(dur);B+=b'\0'*(-len(B)%4);j['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=t.nbytes));B+=t.tobytes()
            j['accessors'].append(dict(bufferView=len(j['bufferViews'])-1,componentType=5126,count=len(t),type='SCALAR',min=[float(t.min())],max=[float(t.max())]));N[i]=len(j['accessors'])-1
        s['input']=N[i]
    a['extras']={'golpe':.42};j['buffers'][0]['byteLength']=len(B);J=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
    open(f,'wb').write(b'glTF'+struct.pack('<II',2,28+len(J)+len(B))+struct.pack('<I',len(J))+b'JSON'+J+struct.pack('<I',len(B))+b'BIN\0'+B);print(f,'ok',round(dur,2))
