"""Joins the frames of motion.py into a loop at 25 a second: there, a pause, and back.
python3 join.py <c|z> <name> <first frame> <pause at the end> <pause at the start> <poster frame>
fr/<x> holds every second frame, fr/<x>2 (N=87 TAG=2) the ones between; where one is missing the two beside it are blended."""
import sys,subprocess,os,numpy as np;from PIL import Image
FPS=os.environ.get('FPS','25');x,n=sys.argv[1:3];a,h,h0,p=map(int,sys.argv[3:7]);D='/tmp/studio/fr/';L=lambda q:np.asarray(Image.open(q).convert('RGB'))
F=[]
for k in range(a,87):
    e=lambda i:L(f'{D}{x}/{i:03d}.jpg');o=f'{D}{x}2/{k:03d}.jpg'
    F.append(e(k//2) if k%2==0 else L(o) if os.path.exists(o) else ((e(k//2).astype('u2')+e(k//2+1))//2).astype('u1'))
S=[F[0]]*h0+F+[F[-1]]*h+F[::-1][1:-1];H,W=F[0].shape[:2]
ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',FPS,'-i','-','-c:v','libx264','-preset','slow','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',f'/tmp/studio/out/{n}.mp4'],stdin=subprocess.PIPE)
for f in S:ff.stdin.write(f.tobytes())
ff.stdin.close();ff.wait();Image.fromarray(F[p]).resize((1600,1112),Image.LANCZOS).save(f'/tmp/studio/out/{n}.png');print(len(S)/float(FPS),'s')
