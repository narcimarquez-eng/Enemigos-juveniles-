# Pelo, barba, piel de animal y plumas: tarjetas con transparencia. Un solo atlas de 1024 por personaje.
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from pack import A as AS
def _hex(h):return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def mechon(w,h,raiz,punta,n,rg,ralo=.35,onda=6,fin=1.4):
    im=Image.new('RGBA',(w*2,h*2),(0,0,0,0));d=ImageDraw.Draw(im)
    for k in range(n):
        x0=rg.normal(.5,.17);x1=.5+(x0-.5)*rg.uniform(.15,1.1)+rg.normal(0,.05);L=rg.uniform(1-ralo,1);y0_=rg.uniform(0,.1);t=np.linspace(0,1,26);x=x0+(x1-x0)*t+np.sin(t*rg.uniform(2,onda)+rg.uniform(0,6))*.02*t;y=y0_+t*(L-y0_)
        c=raiz*(1-.0)+(punta-raiz)*rg.uniform(.2,1);v=rg.uniform(.62,1.22)
        for i in range(25):
            q=t[i];cc=(raiz+(c-raiz)*min(1,q*1.8))*v*(.72+.28*min(1,q*4));d.line([(x[i]*w*2,y[i]*h*2),(x[i+1]*w*2,y[i+1]*h*2)],fill=tuple(int(max(0,min(255,a))) for a in cc)+(255,),width=max(1,int(round(3.4*(1-q**fin*.75)))))
    return im.resize((w,h),Image.LANCZOS)
def pluma(w,h,a,b,rg,punta=None):
    S=2;im=Image.new('RGBA',(w*S,h*S),(0,0,0,0));p=im.load();W,H=w*S,h*S;y,x=np.mgrid[0:H,0:W];t=y/H;u=(x/W-.5)*2;an=np.where(t<.12,.05,np.minimum(1,((t-.1)/.18).clip(0,1)**.6))*np.sqrt(np.clip(1-((t-.55)/.46).clip(0,1)**2.6,0,1))*np.where(u>0,.92,.62)
    n=np.sin((t*1.0-np.abs(u)*.16)*H*.42)*.5+.5;corte=np.zeros(H);
    for c in rg.uniform(.35,.92,5):corte+=np.exp(-((np.arange(H)/H-c)/.006)**2)
    m=np.abs(u)<an*(1-.35*corte[(y-(np.abs(u)*.16*H)).clip(0,H-1).astype(int)]);r=np.abs(u)<.045*(1-t*.8);A_,B_=_hex(a),_hex(b);k=(.35*np.abs(u)+.65*t)[...,None];c=A_*(1-k)+B_*k
    if punta:c=c*(1-((t-.72)/.12).clip(0,1)[...,None])+_hex(punta)*((t-.72)/.12).clip(0,1)[...,None]
    c=c*(.86+.18*n)[...,None];c=np.where(r[...,None],_hex('#e6dcc4')*.8,c);o=np.dstack([c.clip(0,255),(m|r)*255]).astype('u1');return Image.fromarray(o,'RGBA').resize((w,h),Image.LANCZOS)
def tinte(im,a,b):
    im=im.convert('RGBA');q=np.asarray(im).astype(float);l=q[...,:3].mean(2)/255;s=l[q[...,3]>100];lo,hi=np.percentile(s,[3,97]);l=((l-lo)/(hi-lo+1e-6)).clip(0,1)[...,None];q[...,:3]=_hex(a)*(1-l)+_hex(b)*l;return Image.fromarray(q.astype('u1'),'RGBA')
def rellena(im):
    """Extiende el color bajo la transparencia para que no salgan halos."""
    q=np.asarray(im).astype(float);a=q[...,3:]/255;c=q[...,:3]*a;w=a.copy()
    for r in(2,4,8,16,32):
        f=lambda z:np.asarray(Image.fromarray(z.astype('f4'),'F').filter(ImageFilter.BoxBlur(r))) if 0 else z
    import numpy as _n
    def bl(z,r):
        z=np.pad(z,((r,r),(r,r),(0,0)),'edge');z=z.cumsum(0).cumsum(1);z=np.pad(z,((1,0),(1,0),(0,0)));k=2*r+1;return (z[k:,k:]-z[:-k,k:]-z[k:,:-k]+z[:-k,:-k])/(k*k)
    col=c/np.maximum(a,1e-3);ok=a[...,0]>.5;out=np.where(ok[...,None],col,0);m=ok.astype(float)[...,None]
    for r in(2,6,16,40):
        s=bl(out*m,r);k=bl(m,r);n=(m[...,0]<.5)&(k[...,0]>1e-4);out[n]=(s/np.maximum(k,1e-9))[n];m[n]=1
    return Image.fromarray(np.dstack([out.clip(0,255),q[...,3]]).astype('u1'),'RGBA')
class Atlas:
    """Rejilla 8x8 de casillas de 128 px. reg(nombre)->(u0,v0,u1,v1)."""
    def __init__(s):s.im=Image.new('RGBA',(1024,1024),(0,0,0,0));s.r={}
    def pon(s,n,im,x,y):s.im.paste(im,(x,y));s.r[n]=(x/1024+.001,y/1024+.001,(x+im.width)/1024-.001,(y+im.height)/1024-.001)
    def uv(s,n,U):
        a=s.r[n];U=np.asarray(U,float);return np.stack([a[0]+(a[2]-a[0])*U[:,0],a[1]+(a[3]-a[1])*U[:,1]],1)
    def png(s,t=0):
        import io;b=io.BytesIO();im=rellena(s.im);im=im.resize((t,t),Image.BOX) if t else im;im.quantize(256,method=Image.FASTOCTREE,dither=Image.Dither.NONE).save(b,'PNG',optimize=True);return b.getvalue()
class Cartas:
    def __init__(s,atlas):s.a=atlas;s.L=[];s.V=[];s.N=[];s.U=[];s.I=[];s.W=[];s.n=0
    def carta(s,P,lado,ancho,nom,w,centro=None,Nf=None,curva=0.):
        """P: puntos raíz->punta; lado: vector de anchura; ancho: escalar o lista."""
        P=np.asarray(P,float);m=len(P);an=np.broadcast_to(ancho,m);L=np.asarray(lado,float);L=np.broadcast_to(L,(m,3));L=L/np.linalg.norm(L,axis=1,keepdims=True);T=np.gradient(P,axis=0);nn=np.cross(L,T);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);t=np.linspace(0,1,m);cols=(-1,0,1) if curva else (-1,1);k=len(cols)
        for i in range(m):
            for c in cols:
                p=P[i]+L[i]*an[i]*c*.5+(nn[i]*curva*an[i] if c==0 else 0);s.V.append(p);
                if Nf is not None:n=Nf
                elif centro is not None:n=p-centro;n=n/np.linalg.norm(n)*.75+nn[i]*np.sign(nn[i]@(p-centro)+1e-9)*.5+L[i]*c*.25
                else:n=nn[i]
                s.N.append(n/np.linalg.norm(n));s.U.append(s.a.uv(nom,[[(c+1)/2,t[i]]])[0]);s.W.append(w[i] if np.ndim(w)==2 else w)
        for i in range(m-1):
            for c in range(k-1):
                q=s.n+i*k+c;s.I+=[[q,q+k,q+1],[q+1,q+k,q+k+1]]
        # la cara del triángulo mira hacia donde apunta la normal: si no, el visor la ilumina al revés
        nt=2*(m-1)*(k-1);I=np.array(s.I[-nt:]);Q=np.array(s.V[s.n:]);g=np.cross(Q[I[:,1]-s.n]-Q[I[:,0]-s.n],Q[I[:,2]-s.n]-Q[I[:,0]-s.n]).sum(0)
        if g@np.array(s.N[s.n:]).mean(0)<0:s.I[-nt:]=I[:,[0,2,1]].tolist()
        s.L.append((s.n,m,k,len(s.I)-nt,len(s.I)));s.n+=m*k
    def malla(s,V,F,FU,UV,W,nom,suaviza=None):
        from salida import desdobla
        d=desdobla(V,F,FU,UV,W);u=d['UV'].copy();s.V+=list(d['V']);s.N+=list(d['N']);s.U+=list(s.a.uv(nom,u));w=np.zeros((len(u),13));np.put_along_axis(w,d['J'],d['W'],1);s.W+=list(w);s.I+=(d['I']+s.n).tolist();s.n+=len(u)
    def poda(s,cada=3,ancho=1.7):
        """Versión ligera: una carta de cada `cada`, más ancha y con la mitad de tramos."""
        o=Cartas(s.a);V=np.array(s.V);N=np.array(s.N);U=np.array(s.U);usados=np.zeros(len(V),bool)
        for q,(n,m,k,a,b) in enumerate(s.L):
            usados[n:n+m*k]=True
            if q%cada:continue
            f=[0,m//2,m-1] if m>3 else [0,m-1];b0=o.n
            for i in f:
                for e in(0,k-1):
                    j=n+i*k+e;c=(V[n+i*k]+V[n+i*k+k-1])/2;o.V.append(c+(V[j]-c)*ancho);o.N.append(N[j]);o.U.append(U[j]);o.W.append(s.W[j])
            I=[]
            for i in range(len(f)-1):t=b0+i*2;I+=[[t,t+2,t+1],[t+1,t+2,t+3]]
            Q=np.array(o.V);g=np.cross(Q[I[0][1]]-Q[I[0][0]],Q[I[0][2]]-Q[I[0][0]])
            if g@N[n]<0:I=[[x,z,y] for x,y,z in I]
            o.I+=I;o.n=len(o.V)
        I=np.array(s.I);r=I[~usados[I].any(1)]
        if len(r):
            u,iv=np.unique(r,return_inverse=True);o.V+=list(V[u]);o.N+=list(N[u]);o.U+=list(U[u]);o.W+=[s.W[x] for x in u];o.I+=(iv.reshape(-1,3)+o.n).tolist();o.n=len(o.V)
        return o
    def saca(s):
        from salida import cuatro
        j,w=cuatro(np.array([np.pad(x,(0,max(0,15-len(x)))) for x in s.W]));return dict(V=np.array(s.V),N=np.array(s.N),UV=np.array(s.U),J=j,W=w,I=np.array(s.I))
