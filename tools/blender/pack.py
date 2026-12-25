import gzip,json,struct,numpy as np,os
A=os.path.dirname(os.path.abspath(__file__))+'/dl/ara3d-data/package/assets/'
def pack(f):
    b=open(A+f,'rb').read()
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    n=struct.unpack('<I',b[4:8])[0]; h=json.loads(b[8:8+n]); o=8+n
    T={'Float32Array':'f4','Uint32Array':'u4','Uint16Array':'u2','Uint8Array':'u1','Int16Array':'i2','Int32Array':'i4','f32':'f4','u32':'u4','u16':'u2','u8':'u1','i16':'i2','i32':'i4'}
    return h['meta'],{a['name']:np.frombuffer(b,T.get(a['type'],a['type']),a['length'],o+a['offset']).copy() for a in h['arrays']}
