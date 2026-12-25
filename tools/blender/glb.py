import json,struct,numpy as np
CT={5126:'f4',5125:'u4',5123:'u2',5121:'u1',5122:'i2',5120:'i1'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:]
    def acc(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];d=np.dtype(CT[a['componentType']]);n=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride') or d.itemsize*n
        r=np.lib.stride_tricks.as_strided(np.frombuffer(s.b,d,offset=o,count=(st*(a['count']-1)+d.itemsize*n)//d.itemsize),(a['count'],n),(st,d.itemsize)).astype('f8')
        if a.get('normalized'): r=np.maximum(r/{'u1':255,'u2':65535,'i2':32767,'i1':127}[CT[a['componentType']]],-1)
        return r
    def img(s,i):
        v=s.j['bufferViews'][s.j['images'][i]['bufferView']];o=v.get('byteOffset',0);return s.b[o:o+v['byteLength']]
