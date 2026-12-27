import sys,json,numpy as np,subprocess,os
out=sys.argv[1];ids=sys.argv[2].split(',');V=sys.argv[3:] or ['Idle@.1:3q','Attack@.5:cara'];B=os.path.dirname(os.path.abspath(__file__));a=[]
for v in V:
    for i in ids:
        d=json.load(open(f'{B}/../obra/volcado/{i}.json'));k=d['k0'];P=np.array(d['P']).reshape(-1,3);P=np.stack([-P[:,2],P[:,1]-d['suelo'],P[:,0]],1)*k;lo,hi=P.min(0),P.max(0);c=(lo+hi)/2;R=np.linalg.norm(hi-lo);cl,q=v.split(':');A=d['a'];f=lambda p:np.stack([-np.array(p)[...,2],np.array(p)[...,1]-d['suelo'],np.array(p)[...,0]],-1)*k;h=(f(A['head'])+f(A['nose']))/2;hc=1.25*np.linalg.norm(f(A['head'])-f(A['nose']))
        if q=='cara':t=h+[0,hc*.35,0];o=t+np.array([.75,.18,1.])*hc*4.2
        else:
            u={'3q':[.95,.35,1.],'lado':[1.6,.15,.1],'atras':[-.9,.5,-1.],'frente':[.1,.1,1.6]}[q];u=np.array(u)/np.linalg.norm(u);t=c+[0,R*.05,0];o=t+u*R*1.55
        n=f'n_demonio_{i}.glb' if not q.startswith('_') else ''
        a.append(f"{B}/{n}:{cl}:"+','.join('%.3f'%x for x in [*o,*t])+',38')
print(subprocess.run(['node','ver4.cjs',out,*a],cwd=B,capture_output=True,text=True).stderr[-500:])
from PIL import Image
i=Image.open(out if out[0]=='/' else B+'/'+out);i.resize((i.width//2,i.height//2)).save(out if out[0]=='/' else B+'/'+out)
