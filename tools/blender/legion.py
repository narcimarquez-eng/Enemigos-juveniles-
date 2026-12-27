# Los 100 demonios: qué lleva cada uno por encima de su ficha de aspecto (cuernos, púas, alas… vienen de tools/demonios/datos.ts).
from averno import *
from averno import _hex
# modo de pelo, tipo de luz, calavera y adornos propios
E=lambda f:f
pd=lambda q,a='#6e6a66':q['T']('piedra' if 0 else 'hueso',a,'#2c2a2c','#a8a49c',esc=.12,rel=1.,rug=.9)
oro=lambda q:q['T']('hierro','#c89a3c','#7c5a1c','#f0d080')
te=lambda q,c:q['T']('sarga' if 0 else 'cuero',c,oscuro(c,.4),esc=.05,mugre=.2)
ma=lambda q:q['T']('cuero','#6a4a2c','#38240f',esc=.08)
X=dict(
 perro=dict(pelo='melena',grill=1),
 caballo=dict(gc=.55),
 cierva=dict(pelo='lomo',cuernos='lira',gc=.8,luz='manchas'),
 corzo=dict(pust=1,musgo=1),
 jabali=dict(pelo='melena',gc=.55,placas=1,np=60),
 zorro=dict(pelo='melena',collar=1,campana=1,luz='aros'),
 lince=dict(pelo='melena',luz='rayas'),
 oso=dict(pelo='todo',extra=lambda s,q:s.escombros(pd(q,'#3c3230'),22)),
 conejo=dict(pelo='todo',luz='',extra=lambda s,q:s.espadas(q['hi'],ma(q),2)),
 liebre=dict(pelo='todo',gc=.7,extra=lambda s,q:s.rayos(q['luz'],6)),
 ardilla=dict(pelo='todo',luz='rayas'),
 tejon=dict(pelo='todo',cal='craneo_c',extra=lambda s,q:s.lapidas(pd(q),3,q['luz'],1.3)),
 nutria=dict(luz='manchas',extra=lambda s,q:s.tentaculos(q['T']('goma',q['b'],oscuro(q['b'],.4),rug=.3,mugre=0),4,.42,q['luz'])),
 rebeco=dict(gc=.6,pelo='lomo',extra=lambda s,q:(s.escombros(pd(q),34),s.cristales(q['luz'],7))),
 ibice=dict(pelo='largo',luz='aros',velas=6),
 reno=dict(pelo='melena',campana=1,punta='#c8e4f4',extra=lambda s,q:(s.carambanos(q['luz']),s.bufanda(te(q,'#7a1c24')))),
 alce=dict(pelo='largo',punta='#8c8078',extra=lambda s,q:s.flechas(ma(q),q['hi'],te(q,'#8a2420'),5)),
 bisonte=dict(pelo='largo',gc=.55,extra=lambda s,q:s.escombros(pd(q,'#3a302c'),26)),
 marmota=dict(pelo='todo',setas=1,luz='manchas'),
 burro=dict(pelo='',grill=1,extra=lambda s,q:s.alforjas(ma(q),q['hi'],pd(q))),
 vaca=dict(gc=.55,campana=1,luz='manchas'),
 oveja=dict(pelo='',lana=125,extra=lambda s,q:s.ojos_piel(q['luz'],10,.028)),
 cabra=dict(pelo='largo',gc=.8,luz='aros',velas=5),
 cerdo=dict(gc=.6,extra=lambda s,q:s.ojos_piel(q['luz'],14,.030)),
 gato=dict(pelo='lomo',luz='rayas',corona=1),
 persa=dict(pelo='largo',cuernos='cabra',gc=.6,corona=1,punta='#f0f6ff'),
 siames=dict(luz='aros',extra=lambda s,q:s.vendas(te(q,'#cbb68a'))),
 noruego=dict(pelo='largo',punta='#a8c4dc',extra=lambda s,q:s.rayos(q['luz'],5)),
 montes=dict(pelo='lomo',musgo=1,setas=1,luz='rayas'),
 mapache=dict(pelo='todo',luz='aros',extra=lambda s,q:s.alforjas(ma(q),q['hi'],oro(q))),
 tanuki=dict(pelo='todo',cal='craneo_c',cuernos=None,extra=lambda s,q:s.sombrero(q['T']('lana','#b89a58','#6e5424',esc=.06),1.25)),
 chacal=dict(luz='aros',extra=lambda s,q:s.vendas(te(q,'#b89c70'),(0,1))),
 collie=dict(pelo='largo',punta='#c8d8e4',campana=1,collar=1),
 teckel=dict(gc=.8,luz='rayas'),
 bernes=dict(pelo='todo',gc=.8,punta='#e4eef8',extra=lambda s,q:s.carambanos(q['luz'],20)),
 terrier=dict(pelo='todo',cal='craneo_c',luz=''),
 labrador=dict(cal='craneo_c',grill=1,velas=5),
 toro=dict(gc=.6,luz='vetas',placas=1,np=70,extra=lambda s,q:0),
 bufalo=dict(cuernos='toro',gc=.6,musgo=1,setas=1,pust=1),
 higland=dict(luz='',cuernos='toro',gc=.75,pelo='largo',punta='#c07840'),
 ternero=dict(gc=.6,luz='',extra=lambda s,q:s.ojos_piel(q['luz'],7,.028)),
 gamo=dict(pelo='lomo',cris=12,extra=lambda s,q:s.flechas(ma(q),q['hi'],te(q,'#c8a040'),4)),
 sika=dict(pelo='lomo',luz='manchas',extra=lambda s,q:s.carambanos(q['luz'],14)),
 percheron=dict(gc=.5,placas=1,np=130,lp=.12,grill=1,extra=lambda s,q:s.espadas(q['hi'],ma(q),3)),
 poni=dict(pelo='',gc=.6,luz='manchas',collar=1,campana=1),
 potro=dict(gc=.6,luz='vetas',extra=lambda s,q:s.rayos(q['luz'],4,.2)),
 mula=dict(gc=.7,extra=lambda s,q:(s.escombros(pd(q),18),s.alforjas(ma(q),q['hi'],oro(q)))),
 carnero=dict(pelo='',cuernos='carnero',lana=105,extra=lambda s,q:0),
 cordero=dict(lana=125,extra=lambda s,q:s.espadas(q['hi'],ma(q),1)),
 llama=dict(gc=.6,pelo='todo'),
 alpaca=dict(pelo='',lana=150,rl=.052,luz='manchas'),
 muflon=dict(pelo='todo',luz='aros'),
 boer=dict(pelo='melena',velas=4,gc=.7,luz='aros',extra=lambda s,q:0),
 mangalica=dict(pelo='todo',gc=.6),
 vietnamita=dict(gc=.45,luz='manchas',extra=lambda s,q:s.tentaculos(q['T']('goma',q['b'],oscuro(q['b'],.4),rug=.3,mugre=0),7,.5,q['luz'])),
 erizo=dict(extra=lambda s,q:s.puas(lambda V,N:(N[:,1]>-.15)&(V[:,1]>.35*s.H)&(~s.Cb),330,(.16*s.H,.30*s.H),.017*s.H,q['T']('hierro','#8c8890','#34323a','#c8c8d0'),.8,sep=.035*s.H)),
 topo=dict(pelo='todo',gc=.55,extra=lambda s,q:s.cristales(q['luz'],14)),
 liron=dict(pelo='todo',luz='manchas'),
 raton=dict(pust=1,gc=.7),
 musarana=dict(pelo='lomo',gc=.5,extra=lambda s,q:s.rayos(q['luz'],8)),
 marta=dict(pelo='todo',luz='rayas'),
 turon=dict(pelo='todo',gc=.55,luz='aros',pust=1),
 armino=dict(pelo='todo',cuernos=None,corona=1,luz='',punta='#ffffff',extra=lambda s,q:s.bufanda(te(q,'#6a1c4a'))),
 castor=dict(pelo='todo',cal='craneo_r',extra=lambda s,q:s.flechas(ma(q),q['hi'],q['hu'],7)),
 coipu=dict(pust=1,luz='manchas'),
 almizclera=dict(pelo='todo',gc=.6,extra=lambda s,q:s.farolillo(q['cn'],q['luz'])),
 hamster=dict(pelo='todo',luz='rayas',gc=.5,extra=lambda s,q:s.rueda(ma(q),q['hi'],q['cu'])),
 gigante=dict(pelo='todo',cal='craneo_r',gc=.7,extra=lambda s,q:s.huevos(q['T']('goma','#d8c8d8','#8a6a9a',rug=.3,mugre=0),q['luz'],7)),
 buho=dict(gc=.6,extra=lambda s,q:0), lechuza=dict(gc=.7), busardo=dict(extra=lambda s,q:s.espadas(q['hi'],ma(q),2)), halcon=dict(gc=.8,extra=lambda s,q:s.rayos(q['luz'],5)), milano=dict(gc=.7), ciguena=dict(), garza=dict(gc=.6), gaviota=dict(), martin=dict(cris=10),
 urraca=dict(cuernos=None,corona=1,extra=lambda s,q:s.collar_k(oro(q),False,False)), paloma=dict(pust=1), cisne=dict(gc=.8,corona=1), carpintero=dict(),
 murcielago=dict(gc=.7,pelo='todo'), gallo=dict(gc=.6), gallina=dict(extra=lambda s,q:s.huevos(q['T']('goma','#d8d0a8','#8a8a4a',rug=.3,mugre=0),q['luz'],5)), pavo=dict(gc=.6), oca=dict(gc=.6), pato=dict(gc=.6,pust=1), pintada=dict(extra=lambda s,q:s.ojos_piel(q['luz'],16,.03)), urogallo=dict(gc=.6),
 lagarto=dict(placas=1), culebra=dict(musgo=1), rana=dict(cuernos=None,corona=1,pust=1), ranita=dict(gc=.6,luz='manchas'), salamandra=dict(gc=.6,luz='manchas'),
 caracol=dict(extra=lambda s,q:s.lapidas(pd(q),5,q['luz'],1.1)), babosa=dict(pust=1,extra=lambda s,q:s.ojos_piel(q['luz'],9,.03)))
AVES='buho lechuza busardo halcon milano ciguena garza gaviota martin urraca paloma cisne carpintero gallo gallina pavo oca pato pintada urogallo'.split()
def hazlo(id):
    s=Bestia(id);A=dict(s.A);x=X.get(id,{});a,b,luz=A['col'];H=s.H;T=s.T;el=s.v['ficha'][4];ave=id in AVES;cal=x.get('cal','craneo_r' if A.get('craneo') and s.v['a'].get('roedor') else 'craneo_a' if A.get('craneo') and ave else 'craneo_' if A.get('craneo') else None);s.sin_cab=bool(cal);cu=cols_fuego(luz);A_=s.a
    hu=T('hueso','#d8ccac','#94835c','#4c4430',esc=.13*H/1.6,rel=.7,rug=.7,mugre=.1,borde2='#120d0a');di=T('hueso','#efe0c0','#a07c48',esc=.05);cn=T('hueso',oscuro(mezcla(a,'#6a5844',.55),.10),oscuro(a,.62),mezcla('#c8a880',luz,.12),esc=.09*H/1.4,rel=.85,rug=.62,mugre=0);ga=T('hueso','#1c1412','#0a0606');hi=T('hierro','#5c5450','#2a2422','#8c4c24')
    # la piel
    k=max(.8,H/1.3);tile={'pelo':'pelaje','cuero':'cuero','escama':'escamas'}[A['piel']];pl=T(tile,a,oscuro(a,.45),mezcla(claro(a,.18),b,.25),esc=.10*k,rel=.75,rug=.7 if A['piel']!='escama' else .4,mugre=0,luz=luz,borde2=b,**({'metal':0} if tile=='escamas' else {}))
    y0=A_['nape'];vien=lambda V,N:np.clip((-N[:,1]-.35)*1.6,0,1)*ss(V[:,1],.30*H,.45*H);hoc=lambda V,N:ss(((V-s.O)@s.RG/s.U)[:,2],.35,.95)*s.Cbx(V)*(1-ss(np.linalg.norm(((V-s.O)@s.RG)[:,:2],axis=1)/s.hc,.45,.6)*ave)
    s.Cbx=lambda V:ss(s.lado(V),0,.25*s.hc)
    pat=lambda V,N:np.clip((s.l_-np.percentile(s.lum,25))/(np.ptp(np.percentile(s.lum,[10,90]))+.05),0,1)*.75+np.clip(ruido(V/H,2.),0,1)*.35;pat2=lambda V,N:np.maximum(vien(V,N)*.8,hoc(V,N)*.7)
    fue=any(w in el for w in('Fuego','Magma','Acero','Infernal'));sep=.105*H if fue else .15*H;an=.0065*H if fue else .0040*H;gr=A.get('grietas',.8)
    zon=lambda V,N:np.maximum(1-ss(V[:,1],.26*H,.52*H),(np.sin(V[:,1]/H*9+V[:,2]/H*7+2)>.45)*.95)*(1-.75*s.Cbx(V))
    ti=x.get('luz','vetas')
    if ti=='vetas':lu=lambda V,N:vetas(V,sep,an,5)*zon(V,N)*min(1,gr*1.3)
    elif ti=='rayas':lu=lambda V,N:np.clip(1.5-np.abs(np.sin(V[:,2]/H*22+2*np.sin(V[:,1]/H*9)))*7,0,1)*ss(np.abs(N[:,0]),.3,.6)*ss(V[:,1],.35*H,.5*H)
    elif ti=='manchas':lu=lambda V,N:np.clip((np.sin(V[:,2]/H*30+V[:,0]/H*9)*np.sin(V[:,1]/H*28+V[:,2]/H*11)-.74)*7,0,1)*(1-s.Cbx(V))
    elif ti=='aros':lu=lambda V,N:np.clip(1.6-np.abs(((V[:,1]/H*13)%1)-.5)*14,0,1)*(1-ss(V[:,1],.36*H,.42*H))+np.clip(1.4-np.abs(np.hypot(V[:,1]-.72*H,V[:,2]-A_['chest'][2]*.75)-.085*H)/(.007*H),0,1)*(np.abs(N[:,0])>.4)
    else:lu=lambda V,N:np.zeros(len(V))
    costi=A.get('costillas',0) and x.get('costi',1)
    if costi:
        a0,b0=A_['hips'][2],A_['chest'][2];c0,c1=a0+(b0-a0)*.18,a0+(b0-a0)*.82;lu0=lu;lu=lambda V,N:np.maximum(lu0(V,N),ss(V[:,2],c0,c0+.08*H)*(1-ss(V[:,2],c1-.06*H,c1))*ss(np.abs(N[:,0]),.45,.8)*ss(V[:,1],.47*H,.58*H)*np.clip(vetas(V,.085*H,.0040*H,6)+.09,0,1))
    lim=(.30 if cal else .10)*s.hc;s.cuerpo(pl,pat,pat2,lu,(10500,3000) if id=='murcielago' else (6600,3600),quita=(lambda V:(s.lado(V)>lim)&(s.cabv|(np.linalg.norm(V-A_['head'],axis=1)<1.05*s.hc))) if cal else None)
    N_=A.get('cabezas',1);otras=s.cabezas_(N_,pl,pat,pat2,lu) if N_>1 else []
    if A.get('colas'):s.colas_(A['colas'],pl,pat,pat2)
    if cal:s.calavera(cal,hu,di,claro(luz,.35),A.get('colmillos',0))
    n0,l0=len(s.pr),len(s.luces)
    if id in PICOS:s.pico(PICOS[id],T('hueso',mezcla('#c89a4a' if id in('buho','halcon','milano','urraca','pavo','gallo','pato','oca','cisne') else '#3a3430',b,.25),'#1c1512','#e8cc90',esc=.10,rel=.6,rug=.42,mugre=0) if not cal else hu,bool(cal))
    if not cal:
        s.miradas(claro(luz,.12),A.get('ojos',2))
        s.bigotes(T('goma','#e8e0d8' if s.gato else '#1c1814',mugre=0))
        if A.get('colmillos'):s.colmillos(di,A['colmillos'])
    as_=T('hueso',mezcla('#8c7a58',a,.3),'#3a2e20','#c8b88c',esc=.10,rel=.9,rug=.75);s.asta(as_,cu if x.get('astafuego',1) else None)
    cq=x.get('cuernos',A.get('cuernos'))
    if cq:s.cuernos(cq,cn,cu if x.get('cuernofuego') else None,x.get('gc',1.),bool(cal))
    # las cabezas gemelas llevan lo mismo que la primera
    for T_,R in otras:
        for o,W,*r in list(s.pr[n0:]) if 0 else [q for q in s.pr[n0:] if not q[0].name.startswith('gem')]:
            V=T_(verts(o));F=[list(p.vertices) for p in o.data.polygons];uv=np.empty(len(o.data.loops)*2);o.data.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);U=[];i=0
            for f in F:U.append(uv[i:i+len(f)]);i+=len(f)
            s.pieza('gem%d'%len(s.pr),(V,F,U),o.data.materials[0],s.rig(HD),o['tris'])
        for g,c,f in list(s.luces[l0:l0+x.get('nl',99)]):
            if g.get('gem'):continue
            q=dict(g);q['V']=T_(g['V']);q['N']=g['N']@R.T;q['UV']=g['UV'].copy();q['gem']=1;s.luces.append((q,c,f))
    if A.get('garras'):s.garras_(ga)
    elif id not in('erizo',) and A['cuerpo' ] if 'cuerpo' in A else False:pass
    if costi:s.costillar(hu)
    if A.get('puas'):s.puas_(A['puas'],cn)
    if A.get('aleta'):s.aleta_(T('goma',b,oscuro(b,.4),luz,rug=.35,mugre=0),cn)
    if A.get('alas'):s.murcielago(T('cuero',mezcla(b,a,.45),oscuro(a,.5),mezcla(b,luz,.35),esc=.12,mugre=0),ga,A['alas']*1.05)
    if A.get('diablo'):s.cola_diablo(pl,T('hueso',b,oscuro(b,.5)))
    if A.get('collar') or x.get('collar'):s.collar_k(hi,campana=T('hierro','#c89a3c','#7c5a1c','#f0d080') if x.get('campana') else None)
    ll=A.get('llamas',[])
    if 'crin' in ll:s.crin(cu)
    if 'cola' in ll:s.cola_fuego(cu)
    if 'patas' in ll:s.patas_fuego(cu)
    pe=x.get('pelo','lomo' if A['piel']=='pelo' else '')
    if ave:s.plumaje(a,b,luz)
    elif pe:s.pelo(pe,a,x.get('punta',mezcla(b,luz,.18)),x.get('gp',1.))
    if x.get('grill'):s.grilletes(hi)
    if x.get('setas'):s.setas(hu,luz)
    if x.get('pust'):s.pustulas(luz)
    if x.get('cris'):s.cristales(luz,x['cris'])
    if x.get('musgo'):s.musgo('#26380f','#86a83c')
    if x.get('velas'):s.velas(T('goma','#e8dcc0','#b8a480',rug=.4,mugre=0),cu,x['velas'])
    if x.get('corona'):s.corona(T('hierro','#c89a3c','#7c5a1c','#f0d080'),luz)
    if x.get('placas'):s.placas(T('hueso',oscuro(a,.15),oscuro(a,.6),mezcla(a,luz,.3),esc=.10,rel=.9,rug=.8,mugre=0),x.get('np',90),x.get('lp',.11))
    if x.get('lana'):s.lana(T('lana',claro(a,.08),oscuro(a,.35),mezcla(a,b,.4)),x['lana'],x.get('rl',.058))
    if x.get('extra'):x['extra'](s,dict(T=T,hi=hi,luz=luz,a=a,b=b,cn=cn,cu=cu,hu=hu))
    s.fin()
if __name__=='__main__':hazlo(sys.argv[1])
