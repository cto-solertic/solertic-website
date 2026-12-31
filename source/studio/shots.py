import sys;sys.path.insert(0,'/tmp/studio');from studio import *
import cv2,logos_exact,os
REPO=os.path.abspath(os.environ.get('REPO','.'))   # the website folder
im=lambda n:cv2.imread(art(n))[:,:,::-1].astype(float)
def near(a,cols):
    """Which of the colours each pixel is closest to (0 = the first)."""
    d=np.stack([((a-np.array(c))**2).sum(2) for c in cols],2);return d.argmin(2)
D=dict(w=2000,h=1390,samples=28,exposure=-.38)
# ---------------- Kebab & Co
def klogo(wall='#e9dcc3',s=.0042):
    a=im('k-logo');c=near(a,[(255,255,255),(52,16,0),(217,36,43),(0,120,138),(240,160,60)]);H,Wd=c.shape;c[:, :2]=0
    dk=mat('dk','#341000',rough=.3,coat=.6,coatr=.12);rd=mat('rd','#d3222b',rough=.28,coat=.7,coatr=.1)
    x0=3230;o=[]                                   # the plate starts here
    m=(c==1).astype(float);m[:,x0:]=0;o.append(trace(m,s,.24,dk,bevel=.025,min_area=400))
    m=(c==2).astype(float);m[:,x0:]=0;m[600:]=0;o.append(trace(m,s,.24,rd,bevel=.025,min_area=400))
    m=(c==2).astype(float);m[:560]=0;o.append(trace(m,s,.12,rd,bevel=.008,min_area=200))
    yy,xx=np.mgrid[:H,:Wd];ys,xs=np.where((c==1)&(xx>x0+20)&(yy<620));cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2;R=(xs.max()-xs.min())/2
    m=(((xx-cx)**2+(yy-cy)**2<R*R)&((xx-cx)**2+(yy-cy)**2>(R*.80)**2)).astype(float);o.append(trace(m,s,.3,dk,bevel=.03,min_area=400))
    r=int(R*.84);t=a[int(cy)-r:int(cy)+r,int(cx)-r:int(cx)+r].astype('uint8');cv2.imwrite('/tmp/art/fin/plate.png',t[:,:,::-1])
    pts=[(r*s*math.cos(q),r*s*math.sin(q)) for q in np.linspace(0,2*math.pi,97)[:-1]];p=slab('plate',pts,.2,mat('pl',tex='plate',rough=.25,coat=.6),dk);p.location=((cx-Wd/2)*s,(H/2-cy)*s,.0);o.append(p)
    return o,((cx-Wd/2)*s,(H/2-cy)*s)
def k_logo_e():
    reset(**D);world('#ffe9cf',.35);klogo();floor(mat('w','#efe2ca',rough=.75,bump=.35,bscale=9));s=sun((52,0,-38),3.6,.8);area((-4,-9,6),(-4,0,0),5,260)
    cam((-6.9,-4.3,7.6),(-4.35,.42,.1),62,3.2,(-5.3,.4,.25));shoot('k-logo-e')
def k_logo_o():
    reset(**D);world('#ffe9cf',.35);o,(x,y)=klogo();floor(mat('w','#efe2ca',rough=.75,bump=.35,bscale=9));sun((50,0,40),3.6,.8);area((8,-8,6),(x,0,0),5,260)
    cam((x+2.0,y-3.7,6.2),(x-.72,y-.12,.1),64,3.2,(x,y-.2,.25));shoot('k-logo-o')
def k_boxes():
    reset(**D);world('#fff1de',.5);floor(mat('f','#f2c583',rough=.85),back=6,r=4);s=sun((50,0,52),4,1.6);blinds(s,12,12,.7,1.3,30,0)
    for i,(t,c,x,r) in enumerate([('box-teal','#2f7882',0,8),('box-orange','#df953c',.05,-14),('box-red','#b72b32',-.05,17)]):place(octbox(t,c),(x-1.45,0,i*.5),(0,0,r))
    g=place(octbox('box-orange','#df953c'),(1.35,.55,0),(0,0,-8));place(octbox('box-teal','#2f7882'),(1.72,-.12,.98),(66,0,-16))
    cam((-.2,-9.9,5.0),(.05,.1,.8),62,8,(-1.4,-.8,1.2));shoot('k-boxes')
def k_box_macro():
    reset(**D);world('#ffe6cf',.3);floor(mat('f','#8f1f26',rough=.8));place(octbox('box-red','#b72b32'),(0,0,0),(0,0,14));place(octbox('box-orange','#df953c'),(2.12,.62,0),(0,0,14));place(octbox('box-teal','#2f7882'),(-.7,2.05,0),(0,0,14))
    sun((66,0,-50),4.4,.9);area((-3,-4,4),(0,0,0),3,90);cam((-1.75,-2.55,1.65),(-.1,.42,.46),62,1.4,(-.12,.3,.5));shoot('k-box-macro')
def k_menu():
    reset(**D);world('#ffeedd',.35);floor(mat('f','#a3202a',rough=.75,bump=.12,bscale=30))
    place(sheet('k-table',2.1,2.76,rough=.42,coat=.3),(-1.35,.55,.0),(0,0,11));place(sheet('k-palaw',2.1,2.76,curl=.05,rough=.42,coat=.3),(.95,-.05,.03),(0,0,-9));place(sheet('k-post3',2.1,3.0,rough=.42,coat=.3),(3.3,.8,.0),(0,0,7))
    s=sun((54,0,40),4,2.4);blinds(s,10,14,.5,1.1,30,8);world('#ffeedd',.6);area((-3,-6,5),(0,0,0),4,120);cam((-.4,-5.6,5.4),(.65,.12,0),58,4,(.9,-.6,0));shoot('k-menu')
# ---------------- Zaytoun
P7=['z-raisins','z-chickpeas','z-mulberries','z-pistachio','z-almonds','z-figs','z-apricot']
def z_line():
    reset(**D);world('#ffffff',.5);floor(mat('f','#aebf86',rough=.85),back=6,r=4);s=sun((48,0,40),3.6,1.8);blinds(s,14,12,.8,1.6,30,0)
    for i,n in enumerate(P7):
        a=abs(i-3);place(pouch(n),((i-3)*1.16,a*.42+(.0 if i%2 else .12),0),(0,0,-(i-3)*5))
    area((-6,-6,5),(0,0,1),5,260);cam((0,-12.6,2.7),(0,.3,1.06),59,8,(0,-.2,1));shoot('z-line')
def z_macro():
    reset(**D);world('#ffffff',.45);floor(mat('f','#9fb46c',rough=.85),back=6,r=4)
    place(pouch('z-pistachio'),(0,0,0),(0,0,16));place(pouch('z-almonds'),(1.45,.85,0),(0,0,8));place(pouch('z-mulberries'),(-1.6,1.15,0),(0,0,22))
    sun((58,0,-46),3.6,1.5);area((3,-5,4),(0,0,1.3),2.5,140);cam((1.2,-3.6,1.75),(.12,0,1.42),74,2.0,(.1,-.12,1.55));shoot('z-macro')
def z_olive():
    a=im('z-badge');h=cv2.cvtColor(a.astype('uint8'),cv2.COLOR_RGB2HSV);m=((h[...,0]>28)&(h[...,0]<48)&(h[...,1]>95)&(h[...,2]>50)).astype('uint8');m=m[:,250:1480]
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((15,15),'uint8'));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((7,7),'uint8'));cv2.imwrite('/tmp/s/olive.png',m*255)
    reset(**D);world('#f2ffe0',.4);floor(mat('w','#1f3d22',rough=.7,bump=.4,bscale=6));o=trace(logos_exact.olive(m).astype(float),.0036,.34,mat('ol','#a6bd3c',rough=.22,coat=.8,coatr=.06),bevel=.05,min_area=900)
    s=sun((50,0,42),4.2,.8);area((-4,-5,6),(0,0,0),4,260);cam((-1.8,-5.0,8.2),(.02,-.1,.1),46,6,(0,-.4,.35));shoot('z-olive')
# ---------------- PurpleBird
def p_logo():
    a=im('pb-logo');k=near(a,[(255,255,255),(94,23,235),(139,92,246)]);reset(**D);world('#e9ddff',.45);floor(mat('w','#5E17EB',rough=.55,bump=.08,bscale=8))
    s=.0038;wm=mat('wh','#ffffff',rough=.35,coat=.5);bm=mat('bd','#cdb8ff',rough=.25,coat=.8,coatr=.06);trace((k==1).astype(float),s,.42,wm,bevel=.02,min_area=300);trace((k==2).astype(float),s,.42,bm,bevel=.02,z=.42,min_area=300)
    sun((50,0,-40),3.4,.9);area((5,-7,6),(3,0,0),4,260);x=(3708*.78-1854)*s;cam((x-2.4,-4.6,4.7),(x+.05,.42,.3),58,2.2,(x+.05,.9,.8));shoot('p-logo')
def p_cards():
    reset(**D);world('#efe6ff',.5);floor(mat('f','#cdbbfb',rough=.8),back=7,r=4);s=sun((52,0,46),4.2,.8);blinds(s,10,12,.6,.9,30,0)
    k=2.2;place(cards('p-card','#8a5ff0',w=.885,n=40),(-.2,-.15,0),(0,0,24),k);place(cards('p-card','#8a5ff0',w=.885,n=16,seed=5),(1.75,1.25,0),(0,0,-14),k)
    place(cards('p-card','#8a5ff0',w=.885,n=1,seed=8),(-2.35,1.15,0),(0,0,-30),k);place(cards('p-card','#8a5ff0',w=.885,n=1,seed=9),(1.55,-1.35,0),(0,0,40),k)
    area((-5,-5,6),(0,0,0),4,220);cam((-1.4,-6.6,4.6),(.02,.12,.35),64,5.6,(-.1,-.5,.7));shoot('p-cards')
def grid(shots,bg,name,body='#1b1b1e',col=3,az=(0,0,-34),lens=70,loc=(3.4,-8.2,9.4),to=(0,0,0),gx=.86,gy=1.66,stag=.55):
    reset(**D);world('#ffffff',.6);floor(mat('f',bg,rough=.6),z=-.02)
    for i,s in enumerate(shots):c=i%col;r=i//col;place(phone(s,body,emit=1.25),((c-(col-1)/2)*gx,((len(shots)//col-1)/2-r)*gy+(c%2)*stag-stag/2,0),(0,0,0))
    sun((38,0,-60),2.6,2);area((4,4,8),(0,0,0),5,250);cam(loc,to,lens,11,to);shoot(name)
def p_phones():grid(['ph-p-price-m1','ph-p-home-m1','ph-p-rest-m1','ph-p-rest-m5','ph-p-home-m5','ph-p-quote-m0','ph-p-home-m0','ph-p-price-m0','ph-p-home-m7','ph-p-rest-m0','ph-p-price-m4','ph-p-home-m2'],'#7c4df0','p-phones',col=4,loc=(2.6,-6.2,7.6),lens=74)
def k_phones():grid(['ph-k-menu-m4','ph-k-home-m3','ph-k-menu-m7','ph-k-home-m7','ph-k-home-m0','ph-k-menu-m5','ph-k-home-m5','ph-k-menu-m0','ph-k-menu-m8','ph-k-home-m1','ph-k-menu-m6','ph-k-home-m8'],'#a3202a','k-phones',col=4,to=(.3,0,0),loc=(-2.3,-6.2,7.6),lens=74)
def lap(tex,bg,name,body='#c9cbcf',rot=26,open=112,sunrot=(50,0,52),gobo=True,to=(0,.55,.95),loc=(0,-9.6,3.6),lens=70,back='#',f=5.6):
    reset(**D);world('#ffffff',.45);floor(mat('f',bg,rough=.75),back=7,r=4);place(laptop(tex,body,open=open,emit=1.3),(0,0,0),(0,0,rot));s=sun(sunrot,3.6,1.2)
    if gobo:blinds(s,12,12,.7,1.3,30,0)
    area((-6,-5,6),(0,0,1),4,200);cam(loc,to,lens,f,(0,.6,1.2));shoot(name)
def p_laptop():lap('p-home-d2','#dccffd','p-laptop',rot=-24,sunrot=(50,0,-48))
def k_laptop():lap('k-menu-d1','#e7cf9c','k-laptop',body='#8f8f94',rot=24)
def s_laptop():lap('snap-home2','#0d5a4b','s-laptop',rot=22)
# ---------------- CEI
def cei(parts=False,s=.0085):
    a=im('cei-sym')[:,:578].copy();h=cv2.cvtColor(a.astype('uint8'),cv2.COLOR_RGB2HSV);S=h[...,1].astype(int);Hh=h[...,0].astype(int);V=h[...,2].astype(int);sat=S>95
    ms={'orange':sat&(Hh<30),'sky':sat&(Hh>90)&(V>160),'deep':sat&(Hh>90)&(V<=160)};col={'orange':'#ff9f1f','sky':'#3cb7e6','deep':'#1b6d94'};out=[]
    for n,m in ms.items():
        m=cv2.morphologyEx(m.astype('uint8'),cv2.MORPH_OPEN,np.ones((5,5),'uint8'));k,lb,st,ce=cv2.connectedComponentsWithStats(m)
        mt=mat('cei-'+n,col[n],rough=.3,coat=.6,coatr=.1)
        for i in range(1,k):
            if st[i,4]>900:out.append((n,ce[i],trace((lb==i).astype(float),s,.24,mt,bevel=.03,min_area=500,z=.0)))
    return out
def c_symbol():
    reset(**D);world('#dff1ff',.45);floor(mat('w','#e3ecef',rough=.7,bump=.12,bscale=8));cei();s=sun((52,0,42),4,.9);area((-5,-6,6),(0,0,0),4,220);cam((-1.9,-5.2,7.6),(.28,-.05,.1),58,6,(-.2,-.3,.3));shoot('c-symbol')
def c_books():
    reset(**D);world('#ffffff',.5);floor(mat('f','#f1b866',rough=.8),back=7,r=4);k=[place(book('cei-profile',2.83,2.0,.11,spine='#e7ecef'),(-.55+i*.04,.0-i*.02,i*.112),(0,0,14+[0,3,-2,5,1][i])) for i in range(5)]
    place(book('cei-profile',2.83,2.0,.11,spine='#e7ecef'),(1.75,1.0,.98),(68,0,-14));s=sun((50,0,50),4,1);blinds(s,10,12,.6,.9,30,0);area((-5,-5,5),(0,0,0),4,220);cam((-.9,-8.2,4.4),(.35,.2,.55),62,6,(-.4,-.6,.6));shoot('c-books')
# ---------------- OHW
def dlayers(name='d-layers'):
    reset(2000,1390,28);world('#ffffff',.6);floor(mat('f','#16262f',rough=.55));u=6.2/1236;H=772.5;g=[]
    def lay(tex,x,y,w,h,z,r=.05,t=.03,emit=1.0):
        o=slab('l',rr(w*u,h*u,r,8),t,mat('dl-'+tex,tex=tex,emit=emit,rough=.4,spec=.2),mat('sd','#f7f9fa',rough=.4));o.location=((x+w/2-618)*u,(H/2-(y+h/2))*u,z);g.append(o)
    b=slab('b',rr(6.2,H*u,.09,8),.05,mat('bs','#e6ecef',rough=.5),mat('sd2','#dfe5e8',rough=.4));g.append(b)
    lay('dl-side',0,0,80,600,.22);lay('dl-top',117,10,285,35,.5,.03);lay('dl-filter',143,115,242,364,.42);lay('dl-run',143,500,242,29,.75,.03);lay('dl-chart',407,160,771,358,.95,.06);lay('dl-table',407,538,771,276,.38,.06)
    group(g,(0,0,.3),(0,0,-24));sun((40,0,50),3.2,2);area((-5,-4,7),(0,0,0),5,300);cam((-1.6,-8.0,8.0),(-.05,.02,.62),59,11,(.3,-.3,1.1));shoot(name)
def d_macro():
    reset(2000,1390,28);world('#ffffff',.3);t=mat('d',tex='dash-full',emit=1.05,rough=.35,spec=.3);o=slab('s',rr(6.2,3.875,.06,6),.02,t,t);floor(mat('f','#0c151b',rough=.3),z=-.5);cam((-1.3,-2.75,1.75),(.75,.18,0),64,1.6,(.4,.12,0));shoot('d-macro')
def d_sync():
    reset(2000,1390,28);world('#ffffff',.3);t=mat('d',tex=REPO+'/img/work/ohw-dashboard/ohw-dashboard_ch04_03.jpg',emit=.95,rough=.35,spec=.3);o=slab('s',rr(6.2,2.886,.06,6),.02,t,t);floor(mat('f','#0c151b',rough=.3),z=-.5);cam((-3.6,-2.6,1.75),(-2.05,-.3,0),62,2.0,(-2.45,-.42,0));shoot('d-sync')
def o_books():
    reset(**D);world('#ffffff',.45);floor(mat('f','#c9d8b4',rough=.8),back=7,r=4)
    for i in range(4):place(book('ohw-cover',2.83,2.0,.11,spine='#1a1a1a'),(-.9+i*.03,.1,i*.112),(0,0,16+[0,4,-3,2][i]))
    place(book('ohw-cover',2.83,2.0,.11,spine='#1a1a1a'),(1.65,1.1,.98),(68,0,-16));place(cards('oh-card2','#3f9a35',w=.885,h=.54,n=22),(1.2,-1.05,0),(0,0,28),1.25)
    s=sun((50,0,48),3.8,1.8);blinds(s,12,12,.7,1.3,30,0);area((-5,-5,5),(0,0,0),4,220);cam((-.6,-8.6,4.6),(.3,.15,.55),62,6,(-.4,-.6,.5));shoot('o-books')
def o_card():
    reset(**D);world('#f4ffe8',.4);floor(mat('f','#dfe8cc',rough=.8));k=3;place(cards('oh-card2','#3f9a35',w=.885,h=.54,n=30),(0,0,0),(0,0,18),k);place(cards('oh-card2','#3f9a35',w=.885,h=.54,n=12,seed=6),(2.9,1.35,0),(0,0,18),k)
    sun((62,0,-52),4,.9);area((-3,-5,4),(0,0,0),3,120);cam((-1.0,-3.6,2.9),(.1,.12,.72),66,2.4,(0,-.05,.77));shoot('o-card')
def tiles(names,w,h,bg,name,rot=(12,0,-18),r=.07,gap=.12,loc=(0,-9.5,5.4),lens=66,zs=(0,.35,.1),to=(0,0,.2),sd='#f4f4f2'):
    reset(**D);world('#ffffff',.5);floor(mat('f',bg,rough=.7));g=[]
    for i,n in enumerate(names):
        o=slab('tile',rr(w,h,r,8),.07,mat('t-'+n,tex=n,rough=.35,coat=.3),mat('ts',sd,rough=.4),bevel=.008);place(o,((i-(len(names)-1)/2)*(w+gap),0,.25+zs[i]));g.append(o)
    group(g,(0,0,.05),rot);s=sun((44,0,46),3.8,1);blinds(s,12,12,.7,1.3,30,0);area((-5,-5,6),(0,0,0),4,220);cam(loc,to,lens,8,to);shoot(name)
def o_posts():tiles(['oh-post0','oh-post1','oh-post2'],1.6,2.0,'#c9d8b4','o-posts',rot=(0,0,-12),loc=(-.75,-7.2,7.5),to=(.02,.3,.2))
def a_posts():tiles(['ad-post0','ad-post1','ad-post2'],1.9,1.9,'#0f5a55','a-posts',rot=(0,0,-12),loc=(-.6,-8.2,8.4),to=(.12,.3,.2))
# ---------------- Adroit
def a_books():
    reset(**D);world('#ffffff',.5);floor(mat('f','#bcdcc0',rough=.8),back=7,r=4)
    for i in range(4):place(book('ad-profile2',2.83,1.86,.11,spine='#e8edec'),(-.85+i*.03,.1,i*.112),(0,0,16+[0,4,-3,2][i]))
    place(book('ad-profile2',2.83,1.86,.11,spine='#e8edec'),(1.7,1.1,.92),(68,0,-16));place(cards('ad-card','#5fb39a',w=.85,n=24),(1.25,-1.05,0),(0,0,28),1.25)
    s=sun((50,0,48),3.8,1.8);blinds(s,10,12,.6,.9,30,0);area((-5,-5,5),(0,0,0),4,220);cam((-.6,-8.6,4.6),(.3,.12,.5),62,6,(-.4,-.6,.5));shoot('a-books')
def a_cards():
    reset(**D);world('#eafff5',.5);floor(mat('f','#0f4f50',rough=.75));k=2.0
    for r in range(5):
        for c in range(5):place(cards('ad-card','#5fb39a',w=.85,n=1,seed=r*5+c),((c-2)*1.86+(r%2)*.93-.4,(r-2)*1.16,.34 if (r,c)==(2,2) else .02),(0,0,0 if (r,c)!=(2,2) else -9),k)
    sun((50,0,46),3.8,1.4);area((-5,-5,6),(0,0,0),4,220);cam((-1.9,-3.9,6.3),(-.1,.08,.1),66,5,(-.4,-.1,.3));shoot('a-cards')
# ---------------- SnapSolutions
def snapclean(m):
    """The icon's straight parts redrawn straight: its square and its three speed lines; the gear and cube stay as traced."""
    K=4;H,Wd=m.shape;M=cv2.resize(cv2.GaussianBlur(m.astype('float32'),(0,0),1.6),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC);M=(M>.5).astype('uint8');ys,xs=np.where(M[:,int(Wd*K*.5):]>0);y0,y1,x1=ys.min(),ys.max(),xs.max()+int(Wd*K*.5);x0=x1-(y1-y0);r=int((y1-y0)*.085)
    def cap(o,a,b,c,d,q):cv2.rectangle(o,(a+q,b),(c-q,d),1,-1);cv2.rectangle(o,(a,b+q),(c,d-q),1,-1);[cv2.circle(o,(x,y),q,1,-1) for x in(a+q,c-q) for y in(b+q,d-q)]
    sq=np.zeros_like(M);cap(sq,x0,y0,x1,y1,r);cx=(x0+x1)//2;cy=(y0+y1)//2;yy,xx=np.mgrid[:M.shape[0],:M.shape[1]];inn=np.hypot(xx-cx,yy-cy)<(x1-x0)*.445
    out=np.where(inn,M,sq).astype('uint8');L=M[:, :x0-6];n,l,st,_=cv2.connectedComponentsWithStats(L);col=M[:,x0-int((x1-x0)*.10)];e=np.flatnonzero(np.diff(np.r_[0,col,0]));print('lines',e.tolist(),x0,x1,y0,y1)
    for a,b in zip(e[::2],e[1::2]):
        x=np.where(M[(a+b)//2,:x0]>0)[0].min();cap(out,int(x),int(a),x0+int((x1-x0)*.1),int(b),int((b-a)/2)-1)
    return out
def s_logo():
    m=logos_exact.snap()
    reset(**D);world('#e6fff6',.45);floor(mat('w','#f1f5f3',rough=.7,bump=.2,bscale=8));mt=mat('g','#38b88a',rough=.25,coat=.8,coatr=.06);n=mt.node_tree.nodes;l=mt.node_tree.links
    co=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');mr=n.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1.7;mr.inputs[2].default_value=1.6;ad=n.new('ShaderNodeMath');ad.operation='ADD';cr=n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color=lin('#2f97c9');cr.color_ramp.elements[1].color=lin('#74c13d');e=cr.color_ramp.elements.new(.5);e.color=lin('#3aa893');l.new(co.outputs['Object'],sp.inputs[0]);l.new(sp.outputs[0],ad.inputs[0]);l.new(sp.outputs[1],ad.inputs[1]);l.new(ad.outputs[0],mr.inputs[0]);l.new(mr.outputs[0],cr.inputs[0]);l.new(cr.outputs[0],n['Principled BSDF'].inputs['Base Color'])
    trace(m.astype(float),.0125/1.858/6,.17,mt,bevel=.03,min_area=3000);s=sun((50,0,42),4,.9);area((-4,-6,6),(0,0,0),4,220);cam((-1.5,-4.4,7.4),(-.02,-.02,.1),56,6,(0,-.4,.25));shoot('s-logo')
def s_books():
    reset(**D);world('#ffffff',.5);floor(mat('f','#bfe3c9',rough=.8),back=7,r=4)
    for i in range(5):place(book('snap-mel',1.86,2.47,.11,spine='#0f4448'),(-1.0+i*.03,.1,i*.112),(0,0,22+[0,4,-3,2,-1][i]))
    place(book('snap-mel',1.86,2.47,.11,spine='#0f4448'),(1.25,.9,1.2),(72,0,-14));s=sun((50,0,48),3.8,1.8);blinds(s,12,12,.7,1.3,30,0);area((-5,-5,5),(0,0,0),4,220);cam((-.4,-9.4,4.6),(.15,.2,.85),62,6,(-.4,-.6,.6));shoot('s-books')
# ---------------- Ipas
def i_spread():
    reset(**D);world('#fff4ee',.45);floor(mat('f','#f3c9b4',rough=.8));place(spread('ipas-3l','ipas-3r',1.95,3.0,lift=.2,t=.12),(0,0,0),(0,0,20));s=sun((56,0,48),3.8,1.8);blinds(s,10,14,.55,.8,30,4);area((-5,-5,6),(0,0,0),4,220);cam((-1.2,-5.8,5.2),(.05,.1,.1),58,5,(-.4,-.2,.25));shoot('i-spread')
def i_quote():
    reset(**D);world('#fff4ee',.4);floor(mat('f','#f3c9b4',rough=.8));place(spread('ipas-3l','ipas-3r',1.95,3.0,lift=.2,t=.12),(0,0,0),(0,0,8));sun((60,0,-50),3.8,1.2);area((4,-4,4),(.5,-.5,0),3,130);cam((.35,-2.75,1.75),(.62,-.22,.16),72,2.6,(.52,-.35,.2));shoot('i-quote')
def i_stack():
    reset(**D);world('#ffffff',.5);floor(mat('f','#1d2a66',rough=.75),back=7,r=4)
    for i in range(8):place(book('ipas-cover',1.75,2.46,.12,spine='#e9e0db'),(-1.05+(i%3)*.02,.1,i*.122),(0,0,24+[0,5,-3,2,-4,3,-1,2][i]))
    place(book('ipas-cover',1.75,2.46,.12,spine='#e9e0db'),(1.35,.9,1.2),(73,0,-14));s=sun((50,0,48),3.8,1.8);blinds(s,10,12,.6,.9,30,0);area((-5,-5,5),(0,0,0),4,260);cam((-.4,-9.4,5.0),(.15,.2,.92),62,6,(-.4,-.6,.9));shoot('i-stack')
if __name__=='__main__':
    for n in sys.argv[1:]:
        try:globals()[n]()
        except Exception as e:import traceback;traceback.print_exc();print('FAIL',n,e)
