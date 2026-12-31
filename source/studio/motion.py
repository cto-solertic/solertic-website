"""Films with a moving camera or moving parts. python3 motion.py z_film c_film [first last]: frames in /tmp/studio/fr/<name>/"""
import sys,os;sys.path.insert(0,'/tmp/studio')
import shots,bpy,math;from studio import *;from mathutils import Vector
shots.D=dict(w=1280,h=890,samples=10,exposure=-.38);R=dict(w=1280,h=890,samples=10)
io=lambda t:t*t*(3-2*t)
out3=lambda t:1-(1-min(1,max(0,t)))**3
def run(name,N,step,rng):
    os.makedirs(f'/tmp/studio/fr/{name}{os.environ.get('TAG','')}',exist_ok=True);s=bpy.context.scene;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
    N=int(os.environ.get('N',N))
    for i in rng or range(N):
        step(i/(N-1));s.render.filepath=f'/tmp/studio/fr/{name}{os.environ.get('TAG','')}/{i:03d}.jpg';t=time.time();bpy.ops.render.render(write_still=True);print('FRAME',name,i,round(time.time()-t,1),flush=True)
def z_film(rng=None):
    f=shots.shoot;shots.shoot=lambda n:None;shots.z_line();shots.shoot=f;c=bpy.context.scene.camera;c.data.lens=62;c.data.dof.aperture_fstop=3.2
    def st(t):
        x=-2.75+5.5*io(t);c.location=(x*1.12,-6.6,2.35);aim(c,(x*.92,.2,1.08));c.data.dof.focus_distance=(Vector((x,.0,1.1))-c.location).length
    run('z',44,st,rng)
def c_film(rng=None):
    f=shots.shoot;shots.shoot=lambda n:None;o=shots.cei;keep=[]
    def cei(*a,**k):keep.extend(o(*a,**k));return keep
    shots.cei=cei;shots.c_symbol();shots.cei=o;shots.shoot=f;c=bpy.context.scene.camera;c.location=(-1.3,-5.6,8.6);c.data.lens=52;aim(c,(0,-.05,.1));c.data.dof.use_dof=False
    from random import Random;r=Random(4);s=.0085;P=[]
    ys=[p[1] for _,p,_ in keep];xs=[p[0] for _,p,_ in keep];cx,cy=289,shots.im('cei-sym').shape[0]/2
    for n,ce,ob in keep:
        d=Vector(((ce[0]-cx)*s,(cy-ce[1])*s,0));P.append((ob,Vector(ob.location),d.normalized() if d.length>.01 else Vector((0,-1,0)),{'orange':0,'deep':.16,'sky':.3}[n]+r.random()*.12,r.uniform(-1,1)))
    def st(t):
        for ob,l,d,dl,w in P:
            e=1-out3((t-dl)/.55);ob.location=l+d*3.6*e+Vector((0,0,1.6*e));ob.rotation_euler=(0,0,w*.9*e)
    run('c',44,st,rng)
if __name__=='__main__':
    a=sys.argv[1:];nm=[x for x in a if not x.isdigit()];d=[int(x) for x in a if x.isdigit()]
    for n in nm:globals()[n](d or None)
