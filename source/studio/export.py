"""Studio pictures and films into img/work of the site: python3 export.py <site folder> [names...]"""
import sys,os,shutil;from PIL import Image
MAP={'z-site':('zaytoun-brand','ch04_04'),'c-site':('cei-brand','ch04_03'),'s-site':('snapsolutions-platform','ch02_01'),
'k-boxes':('kebabco-brand','cover2'),'k-logo-e':('kebabco-brand','ch01_02'),'k-logo-o':('kebabco-brand','ch01_03'),'k-menu':('kebabco-brand','ch02_05'),'k-box-macro':('kebabco-brand','ch03_13'),'k-film':('kebabco-brand','ch04_10'),'k-phones':('kebabco-brand','ch04_11'),
'z-line':('zaytoun-brand','cover2'),'z-olive':('zaytoun-brand','ch01_08'),'z-film':('zaytoun-brand','ch03_10'),'z-macro':('zaytoun-brand','ch03_11'),
'p-phones':('purplebird-brand','cover2'),'p-logo':('purplebird-brand','ch01_02'),'p-cards':('purplebird-brand','ch02_04'),'p-laptop':('purplebird-brand','ch03_05'),'p-film':('purplebird-brand','ch03_06'),
'c-books':('cei-brand','cover2'),'c-symbol':('cei-brand','ch01_01'),'c-film':('cei-brand','ch01_02'),
'd-layers':('ohw-dashboard','cover2'),'d-sync':('ohw-dashboard','ch01_01'),'d-film':('ohw-dashboard','ch03_04'),'d-macro':('ohw-dashboard','ch03_05'),
'o-books':('ohw-brand','cover2'),'o-card':('ohw-brand','ch01_02'),'o-posts':('ohw-brand','ch04_06'),
'a-books':('adroit-templates','cover2'),'a-cards':('adroit-templates','ch03_04'),'a-posts':('adroit-templates','ch04_02'),
's-laptop':('snapsolutions-platform','cover2'),'s-logo':('snapsolutions-platform','ch01_01'),'s-books':('snapsolutions-platform','ch04_07'),
'i-stack':('ipas-booklet','cover2'),'i-spread':('ipas-booklet','ch02_05'),'i-quote':('ipas-booklet','ch03_02')}
S=sys.argv[1]
for n in sys.argv[2:] or MAP:
    s,k=MAP[n];src=f'/tmp/studio/out/{n}.png';im=Image.open(src).convert('RGB')
    if im.width<1440:print("SKIP draft",n);continue
    d=f'{S}/img/work/{s}/{s}_{k}'
    for e in('.jpg','.webp','-1000.webp','.mp4'):
        if os.path.exists(d+e):os.remove(d+e)
    im.save(d+'.jpg',quality=88,progressive=True,optimize=True)
    if os.path.exists(f'/tmp/studio/out/{n}.mp4'):shutil.copy(f'/tmp/studio/out/{n}.mp4',d+'.mp4')
    if k=='cover2':
        c=im.resize((1400,round(im.height*1400/im.width)),Image.LANCZOS);c.save(d[:-6]+'card2.jpg',quality=86,progressive=True);c.save(d[:-6]+'card2.webp',quality=82,method=6)
    print(n,s,k,os.path.getsize(d+'.jpg')//1024)
    # the light copies are made again by source/build_reel.py --project
    sys.path.insert(0,S+'/source');sys.dont_write_bytecode=True;import pictures
    for sub in('','l/','m/'):
        for e in('jpg','webp'):
            q=f'{S}/img/reel/{s}/{sub}{pictures.FIXED[s][k]:02d}.{e}'
            if os.path.exists(q):os.remove(q)
