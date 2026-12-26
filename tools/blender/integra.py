# Pasa al kit los personajes medidos por integra.cjs: modelos, fotos, fichas, catálogo y hojas.
import json,shutil,sys,os,re
from PIL import Image,ImageDraw,ImageFont
B=os.path.dirname(os.path.abspath(__file__))+'/kit/';K=os.environ.get('KIT',os.path.dirname(os.path.abspath(__file__))+'/../../kit-web')+'/';IDS=sys.argv[1:]
c=json.load(open(K+'catalogo.json'));E=c['enemigos'];CL=next(e['clase'] for e in E if e['id']==IDS[0]);PL='realistas' if CL=='realista' else 'juveniles';R=[e for e in E if e['clase']==CL];assert len(E)==300 and len(R)==100 and all(e['clase']==CL for e in E if e['id'] in IDS)
S={n:Image.open(f'{K}fotos/{n}_{PL}.jpg').convert('RGB') for n in('hoja','habilidades')}
md=open(K+'CATALOGO.md').read().split('\n')
for id in IDS:
    x=json.load(open(B+id+'.json'));e=next(e for e in E if e['id']==id);assert x['fx'] and x['clips']==e['animaciones'],id
    if not e.get('blender'):  # la primera vez, el diseño anterior se conserva como «clásico»
        A=e['archivos'];n=lambda f:f.replace(id,id+'_clasico')
        for k in('medio','movil','foto'):shutil.copy(K+A[k],K+n(A[k]))
        e['clasico']={'medidasM':e['medidasM'],'archivos':{**A,**{k:n(A[k]) for k in('medio','movil','foto')}},'origen':e['habilidad']['origen'],**({'pisable':dict(e['pisable'])} if e.get('pisable') else {})}
    for s in('_LOD1','_LOD2'):shutil.copy(B+id+s+'.glb',K+'glb/')
    shutil.copy(B+id+'_foto.jpg',K+'fotos/'+id+'.jpg');viejo=f"| {e['medidasM']['alto']} |",f"| {sum(e['archivos']['kb'])} |"
    e['medidasM']=x['med'];e['archivos'].update(kb=[os.path.getsize(B+id+s+'.glb')>>10 for s in('_LOD1','_LOD2')],triangulos=x['tri'],dibujos=x['dib']);
    if CL=='realista':e['habilidad']['origen']=x['boca']
    if e.get('pisable'):e['pisable']['alturaM']=x['med']['alto']
    e['blender']=True
    i=next(i for i,l in enumerate(md) if l.startswith(f'| `{id}` |'));q=md[i].split(' | ');q[6]=str(x['med']['alto']);q[-1]=f"{sum(e['archivos']['kb'])} |";md[i]=' | '.join(q)
    k=R.index(e);p=(k%10*200,k//10*226);S['hoja'].paste(Image.open(B+id+'_foto.jpg').resize((200,200),Image.LANCZOS),p);S['habilidades'].paste(Image.open(B+id+'_hab.jpg').resize((200,200),Image.LANCZOS),p)
for n,im in S.items():im.save(f'{K}fotos/{n}_{PL}.jpg',quality=88)
open(K+'CATALOGO.md','w').write('\n'.join(md));h={k:v for k,v in c.items() if k!='enemigos'}
open(K+'catalogo.json','w').write(json.dumps(h,ensure_ascii=False)[:-1]+',\n"enemigos":[\n'+',\n'.join(json.dumps(e,ensure_ascii=False,separators=(',',':')) for e in E)+'\n]}\n');print('ok',len(IDS))
