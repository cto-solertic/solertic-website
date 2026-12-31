"""Small product-photo studio on Blender (bpy). Units: 1 = 10 cm."""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix
A='/tmp/art/'; W='/tmp/web/'
def art(n):
    for p in (f'{A}hi/{n}.png',f'{A}raw/{n}.png',f'{A}fin/{n}.png',f'{W}{n}.png',n):
        if os.path.exists(p): return p
    raise FileNotFoundError(n)
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def reset(w=2000,h=1390,samples=96,view='Khronos PBR Neutral',exposure=0,threads=4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.05
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=3;c.transmission_bounces=4;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4
    s.render.resolution_x=w;s.render.resolution_y=h;s.view_settings.view_transform=view;s.view_settings.exposure=exposure
    s.render.threads_mode='FIXED';s.render.threads=threads;s.render.use_persistent_data=True
    s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;return s
def world(col='#ffffff',k=.35):
    b=bpy.context.scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=lin(col);b.inputs[1].default_value=k
def mat(name,color=None,tex=None,rough=.6,metal=0,coat=0,coatr=.1,spec=.5,emit=0,bump=0,bscale=300,alpha=False,shade=1.0,ext='EXTEND',sheen=0,normal_from=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=coatr;b.inputs['Specular IOR Level'].default_value=spec
    if sheen:b.inputs['Sheen Weight'].default_value=sheen
    if color:b.inputs['Base Color'].default_value=lin(color)
    if tex:
        t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(art(tex),check_existing=True);t.extension=ext;t.interpolation='Cubic'
        if emit:
            b.inputs['Base Color'].default_value=(0.01,.01,.01,1);l.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
        else:
            if shade!=1:
                g=n.new('ShaderNodeHueSaturation');g.inputs['Value'].default_value=shade;l.new(t.outputs[0],g.inputs['Color']);l.new(g.outputs[0],b.inputs['Base Color'])
            else:l.new(t.outputs[0],b.inputs['Base Color'])
        if alpha:l.new(t.outputs[1],b.inputs['Alpha'])
    if bump:
        no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=bscale;no.inputs['Detail'].default_value=4;bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.01
        co=n.new('ShaderNodeTexCoord');l.new(co.outputs['Object'],no.inputs['Vector']);l.new(no.outputs[0],bu.inputs['Height']);l.new(bu.outputs[0],b.inputs['Normal'])
    return m
def mesh(name,v,f,mats=(),uv=None,fm=None,smooth=False,bevel=0,seg=3):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for m in mats:me.materials.append(m)
    if uv is not None:
        u=me.uv_layers.new()
        for li,lp in enumerate(me.loops):u.data[li].uv=uv(me.vertices[lp.vertex_index].co) if callable(uv) else uv[lp.vertex_index]
    if fm:
        for i,p in enumerate(me.polygons):p.material_index=fm(p) if callable(fm) else fm[i]
    if smooth:
        for p in me.polygons:p.use_smooth=True
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE';b.harden_normals=False
    return o
def rr(w,h,r,n=10):
    out=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            t=math.radians(a+90*i/n);out.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return out
def slab(name,pts,t,top,side,bottom=None,w=None,h=None,bevel=0,flipback=False):
    """Extruded outline lying on XY; the top gets the picture (UV over the bounding box)."""
    n=len(pts);xs=[p[0] for p in pts];ys=[p[1] for p in pts];x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    v=[(x,y,0) for x,y in pts]+[(x,y,t) for x,y in pts];f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,v,f,[top,side,bottom or side],uv=lambda c:((c.x-x0)/(x1-x0),(c.y-y0)/(y1-y0)),fm=[2,0]+[1]*n,bevel=bevel)
    if n>16:
        for p in list(o.data.polygons)[2:]:p.use_smooth=True
        o.modifiers.new('e','EDGE_SPLIT') if not bevel else None
    return o
def place(o,loc=(0,0,0),rot=(0,0,0),scale=1,parent=None):
    o.location=loc;o.rotation_euler=[math.radians(a) for a in rot];o.scale=(scale,)*3 if not hasattr(scale,'__len__') else scale
    if parent:o.parent=parent
    return o
def group(objs,loc=(0,0,0),rot=(0,0,0),scale=1):
    e=bpy.data.objects.new('g',None);bpy.context.collection.objects.link(e)
    for o in objs:
        if o.parent is None:o.parent=e
    return place(e,loc,rot,scale)
def floor(m,z=0,size=60,back=None,r=3):
    if back is None:return mesh('floor',[(-size,-size,z),(size,-size,z),(size,size,z),(-size,size,z)],[(0,1,2,3)],[m])
    prof=[(-size,z)]+[(back-r+r*math.sin(a),z+r-r*math.cos(a)) for a in np.linspace(0,math.pi/2,24)]+[(back,z+size)]
    v=[];f=[]
    for y,zz in prof:v+=[(-size,y,zz),(size,y,zz)]
    for i in range(len(prof)-1):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return mesh('cyc',v,f,[m],smooth=True)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,to=(0,0,0),size=4,power=300,col='#ffffff',sy=None):
    d=bpy.data.lights.new('a','AREA');d.energy=power;d.color=lin(col)[:3];d.size=size
    if sy:d.shape='RECTANGLE';d.size_y=sy
    o=bpy.data.objects.new('a',d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,to);return o
def sun(rot=(45,0,30),power=3,angle=1.5,col='#fff3e2'):
    d=bpy.data.lights.new('s','SUN');d.energy=power;d.angle=math.radians(angle);d.color=lin(col)[:3];o=bpy.data.objects.new('s',d);bpy.context.collection.objects.link(o);o.rotation_euler=[math.radians(a) for a in rot];return o
def blinds(sunobj,dist=12,n=14,slat=.55,gap=.55,length=30,tilt=0,shift=0):
    """Window slats between the sun and the set: long soft bars of light."""
    m=mat('gobo','#111111');q=sunobj.rotation_euler.to_quaternion();z=q@Vector((0,0,1));obs=[]
    for i in range(n):
        o=mesh('slat',[(-length/2,-slat/2,0),(length/2,-slat/2,0),(length/2,slat/2,0),(-length/2,slat/2,0)],[(0,1,2,3)],[m])
        off=q@(Matrix.Rotation(math.radians(tilt),4,'Z')@Vector((0,(i-n/2)*(slat+gap)+shift,0)));o.location=z*dist+off;o.rotation_euler=(q.to_matrix().to_4x4()@Matrix.Rotation(math.radians(tilt),4,'Z')).to_euler();o.visible_camera=False;o.visible_glossy=False;obs.append(o)
    return obs
def leaves(sunobj,dist=6,seed=1,n=60,spread=4,size=.9,at=(0,0,0)):
    rng=np.random.default_rng(seed);m=mat('leaf','#111111');q=sunobj.rotation_euler.to_quaternion();z=q@Vector((0,0,1))
    for i in range(n):
        L=size*rng.uniform(.6,1.4);pts=[(L*t,L*.16*math.sin(math.pi*t)*s) for s,ts in((1,np.linspace(0,1,9)),(-1,np.linspace(1,0,9)[1:-1])) for t in ts]
        o=mesh('leaf',[(x,y,0) for x,y in pts],[tuple(range(len(pts)))],[m]);o.location=Vector(at)+z*(dist+rng.uniform(-1,1))+q@Vector((rng.normal(0,spread),rng.normal(0,spread*.7),0));o.rotation_euler=(q@Matrix.Rotation(rng.uniform(-.6,.9)+.5,4,'Z').to_quaternion()).to_euler();o.visible_camera=False;o.visible_glossy=False
def cam(loc,to=(0,0,0),lens=70,f=None,focus=None,shift=(0,0),roll=0):
    d=bpy.data.cameras.new('c');d.lens=lens;d.shift_x,d.shift_y=shift;o=bpy.data.objects.new('c',d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,to)
    if roll:o.rotation_euler=(o.rotation_euler.to_matrix().to_4x4()@Matrix.Rotation(math.radians(roll),4,'Z')).to_euler()
    if f:d.dof.use_dof=True;d.dof.aperture_fstop=f;d.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length;d.sensor_width=36
    bpy.context.scene.camera=o;return o
def shoot(name,draft=False):
    s=bpy.context.scene
    if draft or os.environ.get('DRAFT'):s.render.resolution_percentage=40;s.cycles.samples=24
    s.render.image_settings.file_format='PNG';s.render.filepath=f'/tmp/studio/out/{name}.png';t=time.time();bpy.ops.render.render(write_still=True);print('SHOT',name,round(time.time()-t),'s',flush=True)
# --- objects ---------------------------------------------------------------------------------------------------
def paper(tex,rough=.55,coat=.12,**k):return mat('p-'+tex,tex=tex,rough=rough,coat=coat,coatr=.25,bump=k.pop('bump',.06),bscale=k.pop('bscale',90),**k)
def book(tex,w,h,t=.09,spine='#e9e9e7',r=.02,rough=.42,coat=.25):
    """Closed soft-cover booklet lying flat, picture up."""
    c=.012;top=paper(tex,rough,coat);pg=mat('pages','#f1efea',rough=.9,bump=.5,bscale=60);sp=mat('spine',spine,rough=.5)
    a=slab('cover',rr(w,h,r,4),c,top,sp);a.location.z=t-c
    b=slab('block',rr(w-.03,h-.03,r,4),t-2*c,pg,pg);b.location.z=c;b.location.x=.0
    d=slab('back',rr(w,h,r,4),c,sp,sp);s=mesh('sp',[(-w/2,-h/2+.01,0),(-w/2,h/2-.01,0),(-w/2,h/2-.01,t-.004),(-w/2,-h/2+.01,t-.004),(-w/2+.02,-h/2+.01,0),(-w/2+.02,h/2-.01,0),(-w/2+.02,h/2-.01,t-.004),(-w/2+.02,-h/2+.01,t-.004)],[(0,3,2,1),(3,7,6,2),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4)],[sp])
    return group([a,b,d,s])
def spread(left,right,w,h,lift=.16,t=.10,n=40,rough=.5,coat=.15,sheets=5):
    """Open booklet: two curved page blocks; w is one page."""
    def z(u):return lift*(1-(1-u)**2.2*1)*math.exp(-1.5*u)*2.1*(u**.35)+.004   # rises from the gutter, settles to the edge
    obs=[]
    for sgn,tex in((-1,left),(1,right)):
        mt=paper(tex,rough,coat)
        for k in range(sheets):
            v=[];f=[];uv=[]
            for i in range(n+1):
                u=i/n;x=sgn*(u*(w-k*.006*(k>0)));zz=z(u)*(1-.09*k)-k*.012+t
                for j,y in enumerate((-h/2,h/2)):v.append((x,y,max(zz,.004+.002*(sheets-k))));uv.append((u if sgn>0 else 1-u,j))
            for i in range(n):f.append((2*i,2*i+2,2*i+3,2*i+1) if sgn>0 else (2*i,2*i+1,2*i+3,2*i+2))
            o=mesh('pg',v,f,[mt if k==0 else mat('pp','#f3f1ec',rough=.9)],uv=uv,smooth=True);o.modifiers.new('s','SOLIDIFY').thickness=.003;obs.append(o)
    return group(obs)
def sheet(tex,w,h,curl=.0,axis='x',n=40,rough=.55,coat=.05,wave=0,back=None):
    v=[];f=[];uv=[]
    for i in range(n+1):
        for j in range(n+1):
            u,k=i/n,j/n;x=(u-.5)*w;y=(k-.5)*h;q=(u if axis=='x' else k)-.5;v.append((x,y,curl*4*q*q+wave*math.sin(2.3*math.pi*q+.6)+.01));uv.append((u,k))
    for i in range(n):
        for j in range(n):a=i*(n+1)+j;f.append((a,a+n+1,a+n+2,a+1))
    o=mesh('sheet',v,f,[paper(tex,rough,coat),mat('bk',back or '#f4f3f0',rough=.7)],uv=uv,smooth=True);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.006;s.material_offset=1;s.material_offset_rim=1;s.offset=-1;return o
def pouch(tex,w=1.32,h=2.0,d=.42,n=70):
    """Stand-up pouch: flat sealed edges, a full belly low down, slight creases."""
    m=mat('pouch-'+tex,tex=tex,rough=.36,coat=.35,coatr=.22,spec=.45,bump=.05,bscale=14);bk=mat('pb','#d8d4cc',rough=.4,coat=.3);rng=np.random.default_rng(abs(hash(tex))%999);ph=rng.uniform(0,6,6)
    def dz(u,k):
        s=abs(2*u-1);e=max(0,1-max(0,(s-.0)/.93)**3.2) if s<.93 else 0;b=(math.sin(min(1,(1-k)/.62)*math.pi/2)**1.1) if k<.86 else (math.sin(min(1,(.14)/.62)*math.pi/2)**1.1)*max(0,(.93-k)/.07)
        cr=.012*math.sin(9*u+5*k+ph[0])*math.sin(7*k+ph[1])+.007*math.sin(17*u-9*k+ph[2]);return d*.5*e*b+(cr*e if e>0 else 0)*min(1,b*2)
    v=[];f=[];uv=[]
    for side in(1,-1):
        for i in range(n+1):
            for j in range(n+1):
                u,k=i/n,j/n;x=(u-.5)*w*(1+.02*(1-k));v.append((x,-side*(dz(u,k)+.004),k*h));uv.append((.024+u*(.936+.022*(1-k)),.014+k*.974))
    N=(n+1)**2
    for s in(0,1):
        for i in range(n):
            for j in range(n):
                a=s*N+i*(n+1)+j;q=(a,a+n+1,a+n+2,a+1);f.append(q if s==0 else q[::-1])
    for i in range(n):a=i*(n+1);f.append((a,a+N,a+N+n+1,a+n+1))
    nf=n*n;return mesh('pouch',v,f,[m,bk],uv=uv,fm=[0]*nf+[1]*(nf+n),smooth=True)
def octbox(tex,side,w=2.0,t=.5):
    r=w/2/math.cos(math.pi/8);p=[(r*math.cos(math.radians(a)),r*math.sin(math.radians(a))) for a in(22.5+45*i for i in range(8))]
    top=mat('bx-'+tex,tex=tex,rough=.62,coat=.06,coatr=.4,bump=.22,bscale=70);sd=mat('bs-'+side,side,rough=.62,bump=.22,bscale=70)
    lid=slab('lid',p,t*.62,top,sd,bevel=.012);lid.location.z=t*.38;b=slab('base',[(x*.972,y*.972) for x,y in p],t*.5,sd,sd,bevel=.01);return group([lid,b])
def cards(tex,side,w=.85,h=.5,n=26,t=.0085,seed=3,jit=.006):
    rng=np.random.default_rng(seed);obs=[];sm=mat('cs-'+side,side,rough=.7);tm=paper(tex,.6,.05,bump=.12,bscale=120)
    for i in range(n):
        o=slab('card',rr(w,h,.006,2),t*.86,tm if i==n-1 else sm,sm);o.location=(rng.normal(0,jit),rng.normal(0,jit),i*t);o.rotation_euler.z=rng.normal(0,.006);obs.append(o)
    return group(obs)
def phone(tex,body='#1b1b1e',w=.72,h=1.5,t=.08,emit=1.0):
    fr=mat('ph-frame',body,rough=.28,metal=1);bz=mat('ph-bezel','#050506',rough=.12,coat=1,coatr=.02);sc=mat('ph-'+tex,tex=tex,emit=emit,rough=.5,coat=.0,spec=.15)
    a=slab('frame',rr(w,h,.125,16),t,fr,fr,bevel=.014);b=slab('bezel',rr(w-.022,h-.022,.114,16),.004,bz,bz);b.location.z=t-.001
    s=slab('screen',rr(w-.056,h-.056,.098,16),.002,sc,sc);s.location.z=t+.0032
    i=slab('island',rr(.2,.056,.0279,12),.002,bz,bz);i.location=(0,h/2-.082,t+.0054);obs=[a,b,s,i]
    for y,l in((.32,.16),(.1,.16)):
        k=slab('btn',rr(.02,l,.009,4),.03,fr,fr);k.location=(-w/2-.001,y,t/2-.015);obs.append(k)
    k=slab('btn',rr(.02,.22,.009,4),.03,fr,fr);k.location=(w/2+.001,.2,t/2-.015);obs.append(k)
    return group(obs)
def laptop(tex,body='#c9cbcf',w=3.1,d=2.15,open=108,emit=1.0):
    al=mat('al',body,rough=.32,metal=1,bump=.02,bscale=200);bk=mat('blk','#0b0b0d',rough=.35);gl=mat('gl','#040405',rough=.1,coat=1,coatr=.03);sc=mat('lp-'+tex,tex=tex,emit=emit,rough=.5,spec=.1)
    base=slab('base',rr(w,d,.12,10),.11,al,al,bevel=.02);well=slab('well',rr(w*.86,d*.44,.03,5),.002,bk,bk);well.location=(0,d*.16,.1095);obs=[base,well]
    kw=w*.86;rows=[(14,.055),(14,.115),(14,.115),(13,.115),(12,.115)];y=d*.16+d*.22-.03
    keym=mat('key','#17181b',rough=.5)
    for c,hh in rows:
        kww=(kw-.05)/c
        for i in range(c):
            o=slab('k',rr(kww-.022,hh,.014,3),.014,keym,keym,bevel=.003);o.location=(-kw/2+.025+kww*(i+.5),y-hh/2,.108);obs.append(o)
        y-=hh+.022
    x=-kw/2+.025
    for ww in(.17,.17,.17,.2,1.05,.2,.17,.17,.17):
        u=ww*(kw-.05)/2.47;o=slab('k',rr(u-.022,.125,.014,3),.014,keym,keym,bevel=.003);o.location=(x+u/2,y-.0625,.108);obs.append(o);x+=u
    tp=slab('pad',rr(w*.4,d*.36,.05,6),.003,mat('pad',body,rough=.26,metal=1),al);tp.location=(0,-d*.285,.1085);obs.append(tp)
    H=w*.645;lid=slab('lid',rr(w,H,.12,10),.05,gl,al,bevel=.008);scr=slab('scr',rr(w-.09,(w-.09)*.625,.045,6),.002,sc,sc);scr.location=(0,(H-(w-.09)*.625)/2-.045,.051)
    lg=group([lid,scr]);
    for o in(lid,scr):o.location.y+=H/2
    lg.location=(0,d/2-.02,.1);lg.rotation_euler.x=math.radians(180-open)
    # the lid's picture side faces the keyboard when the hinge turns from lying open (0) up to `open`
    hinge=slab('hinge',rr(w*.8,.07,.03,5),.06,bk,bk);hinge.location=(0,d/2-.03,.06);obs.append(hinge)
    return group(obs+[lg])
# --- logos traced from a picture --------------------------------------------------------------------------------
def trace(mask,scale,depth,m,bevel=.0,z=0,min_area=40,flip=False):
    """mask: 2-D float array 0..1. Makes one curve object with holes, centred on the picture."""
    from skimage import measure
    from scipy.ndimage import gaussian_filter
    g=gaussian_filter(np.pad(mask.astype(float),4),1.6);H,Wd=g.shape;cu=bpy.data.curves.new('t','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=depth/2;cu.bevel_depth=bevel;cu.bevel_resolution=3
    for c in measure.find_contours(g,.5):
        c=c[:-1]
        if len(c)<8:continue
        ar=.5*abs(np.dot(c[:,0],np.roll(c[:,1],1))-np.dot(c[:,1],np.roll(c[:,0],1)))
        if ar<min_area:continue
        c=measure.approximate_polygon(np.vstack([c,c[:1]]),.35)[:-1]
        s=cu.splines.new('POLY');s.points.add(len(c)-1);s.use_cyclic_u=True
        for p,(r,q) in zip(s.points,c):p.co=((q-Wd/2)*scale,(H/2-r)*scale,0,1)
    o=bpy.data.objects.new('trace',cu);bpy.context.collection.objects.link(o);cu.materials.append(m);o.location.z=z+depth/2;return o
