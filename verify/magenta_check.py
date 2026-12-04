import json
from PIL import Image
# composite selected Kage + Ember frames onto bright magenta to expose any see-through body
sel = [
 ('KAGE','workspace/fighting-game-spritesheet/ninja/clean/kage-fighter-v1-atlas.json',
  ['01-simple-combos-1-1','01-simple-combos-2-2','02-special-combos-1-1','03-special-moves-1-1','04-movement-defense-1-4','04-movement-defense-2-1','04-movement-defense-3-2','04-movement-defense-4-1','05-walk-1-1']),
 ('EMBER','workspace/fighting-game-spritesheet/v2/clean/ember-fighter-v2-atlas.json',
  ['01-simple-combos-1-1','04-movement-defense-1-1','05-walk-1-1']),
]
tiles=[]
for who, atlas, names in sel:
    a=json.load(open(atlas)); base=atlas.rsplit('/',1)[0]
    byname={f['name']:f for f in a['frames']}
    for n in names:
        f=byname[n]
        im=Image.open(f"{base}/{f['sheet']}-clean.png").convert('RGBA')
        cx,cy=f['cell'][0],f['cell'][1]
        cell=im.crop((cx,cy,cx+512,cy+512))
        bg=Image.new('RGBA',(512,512),(255,0,255,255))
        bg.alpha_composite(cell)
        tiles.append((f"{who} {n}", bg))
cols=3
rows=(len(tiles)+cols-1)//cols
out=Image.new('RGB',(cols*512, rows*512),(255,255,255))
from PIL import ImageDraw
d=ImageDraw.Draw(out)
for i,(label,im) in enumerate(tiles):
    x,y=(i%cols)*512,(i//cols)*512
    out.paste(im.convert('RGB'),(x,y))
    d.rectangle([x,y,x+300,y+22],fill=(0,0,0))
    d.text((x+6,y+5),label,fill=(255,255,0))
out.save('/tmp/magenta-check.png')
print('saved', len(tiles))
# also: alpha stats inside torso for Kage idle 04-1-4 vs Ember idle
import numpy as np
for who, atlas, name in [('KAGE','workspace/fighting-game-spritesheet/ninja/clean/kage-fighter-v1-atlas.json','04-movement-defense-1-4'),
                          ('EMBER','workspace/fighting-game-spritesheet/v2/clean/ember-fighter-v2-atlas.json','04-movement-defense-1-1')]:
    a=json.load(open(atlas)); base=atlas.rsplit('/',1)[0]
    f={x['name']:x for x in a['frames']}[name]
    im=np.array(Image.open(f"{base}/{f['sheet']}-clean.png").convert('RGBA'))
    cx,cy=f['cell'][0],f['cell'][1]
    cell=im[cy:cy+512, cx:cx+512]
    al=cell[:,:,3]
    print(who, name, 'opaque px', int((al>200).sum()), 'semi 20-200', int(((al>20)&(al<=200)).sum()), 'transparent in bbox', int((al<=20).sum()))
    # horizontal scanline through chest (y=200) and belly (y=300): print alpha runs
    for y in (180, 250, 320, 400):
        row=al[y]
        runs=[]; cur=None; start=0
        for x,v in enumerate(row):
            c = 'O' if v>200 else ('s' if v>20 else '.')
            if c!=cur:
                if cur is not None: runs.append((cur,start,x-1))
                cur=c; start=x
        runs.append((cur,start,511))
        runs=[r for r in runs if r[0]!='.' or r[2]-r[1]>4]
        print('   y',y, runs)
