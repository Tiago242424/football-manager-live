import json,glob,os,sys
from PIL import Image
O=sys.argv[1]
for j in sorted(glob.glob('raw/*.tex.json')):
    i=os.path.basename(j).split('.')[0]
    for t in json.load(open(j)):
        n=os.path.basename(t)[:-4].split('_',1)[1]
        im=Image.open(t)
        if n.startswith('opacity'):
            if n.endswith('normal'): continue
            im.convert('RGBA').resize((512,512),Image.LANCZOS).save(f'{O}/{i}-hair.webp',quality=82,method=4); continue
        k,w=n.split('_'); im=im.convert('RGB').resize((1024,1024),Image.LANCZOS)
        if w=='normal': im=im.resize((512,512),Image.LANCZOS) if k=='body' and i[0]!='s' else im
        im.save(f'{O}/{i}-{k}{"-n" if w=="normal" else ""}.webp',quality=80 if w=='color' else 78,method=4)
