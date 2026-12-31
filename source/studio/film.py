"""Laptop films: one rendered laptop, with a filmed page set into its screen frame by frame.
python3 film.py plate <name>  ->  out/f-<name>.png + .json      python3 film.py cut <name>  ->  out/<name>.mp4 + poster"""
import sys;sys.path.insert(0,'/tmp/studio')
import json,glob,subprocess,numpy as np,cv2
F={'k-film':dict(frames='/tmp/web/f-kebab',bg='#e7cf9c',body='#8f8f94',rot=20,sunrot=(50,0,52)),
   'p-film':dict(frames='/tmp/web/f-purple',bg='#dccffd',body='#c9cbcf',rot=-20,sunrot=(50,0,-48)),
   'z-site':dict(frames='/tmp/web/f-zay',bg='#a9c47a',body='#c9cbcf',rot=20,sunrot=(50,0,52)),
   'c-site':dict(frames='/tmp/web/f-cei',bg='#9fd0e6',body='#c9cbcf',rot=-20,sunrot=(50,0,-48)),
   's-site':dict(frames='/tmp/web/f-snap',bg='#b9e2c6',body='#8f8f94',rot=18,sunrot=(50,0,52)),
   'd-film':dict(frames='/tmp/art/df',bg='#c9dfe0',body='#c9cbcf',rot=18,sunrot=(50,0,52),ref=-1,hold=45)}
def fr(n):return sorted(glob.glob(F[n]['frames']+'/*.jpg'))
def plate(n):
    import shots,bpy,mathutils;from bpy_extras.object_utils import world_to_camera_view as w2c
    c=F[n];fs=fr(n);p=fs[c.get('ref',0)]
    shots.D=dict(w=1600,h=1112,samples=28,exposure=-.38)
    shots.lap(p,c['bg'],'f-'+n,body=c['body'],rot=c['rot'],sunrot=c['sunrot'],lens=88,to=(0,.6,1.12),f=11)
    o=bpy.data.objects['scr'];s=bpy.context.scene;W=(3.1-.09)/2;H=W*.625
    pts=[w2c(s,s.camera,o.matrix_world@mathutils.Vector((x*W,y*H,.002))) for x,y in((-1,1),(1,1),(1,-1),(-1,-1))]
    json.dump([[q.x*1600,(1-q.y)*1112] for q in pts],open(f'out/f-{n}.json','w'))
def cut(n,loop=14):
    c=F[n];fs=fr(n);fs+=[fs[-1]]*c.get('hold',0);base=cv2.imread(f'out/f-{n}.png').astype('float32');q=np.float32(json.load(open(f'out/f-{n}.json')));h,w=cv2.imread(fs[0]).shape[:2];SS=2
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q*SS);size=(base.shape[1],base.shape[0])
    def warp(a):
        a=cv2.warpPerspective(a,M,(size[0]*SS,size[1]*SS),flags=cv2.INTER_AREA if a.ndim==3 else cv2.INTER_LINEAR);return cv2.resize(a,size,interpolation=cv2.INTER_AREA).astype('float32')
    r=int(w*.045/3.01)+3;m=np.zeros((h,w),'uint8');cv2.rectangle(m,(r,2),(w-r,h-2),255,-1);cv2.rectangle(m,(2,r),(w-2,h-r),255,-1)
    for x in(r,w-r):
        for y in(r,h-r):cv2.circle(m,(x,y),r-2,255,-1,cv2.LINE_AA)
    mk=warp(m)[...,None]/255;first=warp(cv2.imread(fs[c.get('ref',0)]))
    ring=cv2.dilate(mk,np.ones((7,7)));ring=(ring if ring.ndim==3 else ring[...,None]);plate=base;base=base*(1-ring)+10*ring   # no light edge of the first page around a dark one
    # how the studio light changes the page's colors, learned from the one rendered frame
    core=cv2.erode(mk,np.ones((9,9)))>.99;X,Y=first[core]/255,plate[core]/255;T=lambda a:np.concatenate([a,a**2,a**3,np.ones_like(a[...,:1])],-1);C,*_=np.linalg.lstsq(T(X)[::7],Y[::7],rcond=None);tone=lambda a:(T(a/255)@C.astype('float32'))*255
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{size[0]}x{size[1]}','-r','25','-i','-','-vf','scale=1440:1000:flags=lanczos','-c:v','libx264','-preset','slow','-crf','25','-pix_fmt','yuv420p','-movflags','+faststart','-an',f'out/{n}.mp4'],stdin=subprocess.PIPE)
    for i,p in enumerate(fs):
        a=cv2.imread(p)
        t=i-(len(fs)-loop)
        if t>=0:q2=(t+1)/loop;a=cv2.addWeighted(a,1-q2,cv2.imread(fs[0]),q2,0)
        o=np.clip(base*(1-mk)+tone(warp(a))*mk,0,255).astype('uint8');ff.stdin.write(o.tobytes())
        if i==len(fs)//2:cv2.imwrite(f'out/{n}-mid.png',o)
    cv2.imwrite(f'out/{n}.png',np.clip(base*(1-mk)+tone(first)*mk,0,255).astype('uint8'))
    ff.stdin.close();ff.wait()
if __name__=='__main__':
    for n in sys.argv[2:]:globals()[sys.argv[1]](n)
