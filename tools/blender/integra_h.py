# Pasa al kit los protagonistas medidos por integra.cjs: modelos, fotos, fichas, hojas y tabla. Uso: python integra_h.py  (todos los de datos_h.py)
import json,shutil,os
from PIL import Image,ImageDraw,ImageFont
from datos_h import D,K
B=os.path.dirname(os.path.abspath(__file__))+'/kit/';c=json.load(open(K+'catalogo.json'));E=c['protagonistas'];assert not {e['id'] for e in E}&{e['id'] for e in c['enemigos']},'id repetido con un enemigo';C=6;F=-(-len(E)//C);T=240
S={n:Image.new('RGB',(C*T,F*(T+28)),'#0b2b2a') for n in('hoja','habilidades')};fu=ImageFont.load_default(17)
ANIM=['Idle','Walk','Run','Jump','Fall','Land','DoubleJump','Dash','Crouch','Climb','Attack','Attack2','Attack3','Block','SpecialSkill','Hit','Death','Victory','Interact'];md=[]
for k,e in enumerate(E):
    id=e['id'];x=json.load(open(B+id+'.json'));assert x['fx'] and set(x['clips'])==set(ANIM) and not x['pr'],(id,x['pr'])
    for s in('_LOD1','_LOD2'):shutil.copy(B+id+s+'.glb',K+'glb/')
    shutil.copy(B+id+'_foto.jpg',K+'fotos/'+id+'.jpg');e['medidasM']=x['med'];e.pop('proyectiles',0);x.get('vuelo') and e.update(proyectiles=x['vuelo']);e['animaciones']=ANIM;e['habilidad']['segundos']=x['seg']
    e['archivos']=dict(medio=f'glb/{id}_LOD1.glb',movil=f'glb/{id}_LOD2.glb',foto=f'fotos/{id}.jpg',kb=[os.path.getsize(B+id+s+'.glb')>>10 for s in('_LOD1','_LOD2')],triangulos=x['tri'],dibujos=x['dib'])
    p=(k%C*T,k//C*(T+28))
    for n,f in(('hoja','_foto'),('habilidades','_hab')):S[n].paste(Image.open(B+id+f+'.jpg').resize((T,T),Image.LANCZOS),p);ImageDraw.Draw(S[n]).text((p[0]+T/2,p[1]+T+14),id,fill='#f2efe6',font=fu,anchor='mm')
    h=e['habilidad'];md.append(f"| `{id}` | {e['nombre']} | {e['juego']} | {e['arma']} | {e['elemento']} | {e['medidasM']['alto']} | **{h['nombre']}**: {h['descripcion']} | {h['alcanceVisualM']} | {sum(e['archivos']['kb'])} |")
for n,im in S.items():im.save(f'{K}fotos/{n}_protagonistas.jpg',quality=88)
m=open(K+'CATALOGO.md').read().split('\n## Protagonistas')[0].rstrip('\n')
open(K+'CATALOGO.md','w').write(m+f"\n\n## Protagonistas\n\nNo son enemigos: son {len(E)} personajes para que los maneje el jugador, con 19 animaciones cada uno.\n\n![Los protagonistas](fotos/hoja_protagonistas.jpg)\n\n![Habilidades](fotos/habilidades_protagonistas.jpg)\n\n| id | Nombre | Juego | Arma | Elemento | Alto (m) | Habilidad | Alcance (m) | KB |\n|---|---|---|---|---|---|---|---|---|\n"+'\n'.join(md)+'\n')
f=lambda L:',\n'.join(json.dumps(e,ensure_ascii=False,separators=(',',':')) for e in L);h={k:v for k,v in c.items() if k not in('enemigos','protagonistas')}
open(K+'catalogo.json','w').write(json.dumps(h,ensure_ascii=False)[:-1]+',\n"enemigos":[\n'+f(c['enemigos'])+'\n],\n"protagonistas":[\n'+f(E)+'\n]}\n');print('ok',len(E))
