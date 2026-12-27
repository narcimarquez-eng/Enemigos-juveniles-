# Pasa al repositorio de los demonios los modelos medidos por integra.cjs. Uso: integra_d.py lobo ciervo…
import json,shutil,sys,os,subprocess
from PIL import Image
A_=os.path.dirname(os.path.abspath(__file__));B=A_+'/kit/';D=os.environ.get('KIT','/home/user/enemigos-demonios').rstrip('/')+'/';J=os.environ.get('OTRO','/home/user/Enemigos-juveniles-/kit-web')
c=json.load(open(D+'catalogo.json'));R=[e for e in c['enemigos'] if e['clase']=='demonio'];assert len(R)==100
S={n:Image.open(f'{D}fotos/{n}_demonios.jpg').convert('RGB') for n in('hoja','habilidades')}
for a in sys.argv[1:]:
    id='demonio_'+a;x=json.load(open(B+id+'.json'));e=next(e for e in R if e['id']==id);assert x['fx'] and sorted(x['clips'])==sorted(e['animaciones']),id
    if not e.get('blender'):
        q=e['archivos'];n=lambda f:f.replace(id,id+'_clasico')
        for k in('medio','movil','foto'):shutil.copy(D+q[k],D+n(q[k]))
        e['clasico']={'medidasM':e['medidasM'],'archivos':{**q,**{k:n(q[k]) for k in('medio','movil','foto')}},'origen':e['habilidad']['origen']}
    for s in('_LOD1','_LOD2'):shutil.copy(B+id+s+'.glb',D+'glb/')
    shutil.copy(B+id+'_foto.jpg',D+'fotos/'+id+'.jpg');e['medidasM']=x['med'];e['archivos'].update(kb=[os.path.getsize(B+id+s+'.glb')>>10 for s in('_LOD1','_LOD2')],triangulos=x['tri'],dibujos=x['dib']);e['blender']=True
    k=R.index(e);p=(k%10*200,k//10*226)
    for n,f in(('hoja','_foto'),('habilidades','_hab')):S[n].paste(Image.open(B+id+f+'.jpg').resize((200,200),Image.LANCZOS),p)
for n,im in S.items():im.save(f'{D}fotos/{n}_demonios.jpg',quality=88)
json.dump(c,open(D+'catalogo.json','w'),ensure_ascii=False);print(subprocess.run([sys.executable,D+'tools/reparte.py',D,J],capture_output=True,text=True,check=True).stdout)
