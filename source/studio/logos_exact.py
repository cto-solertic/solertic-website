"""Two client marks redrawn exactly from their artwork, as large sharp masks."""
import cv2,numpy as np,math
def snap(K=6):
    W,H=660,446;o=np.zeros((H*K,W*K),'uint8');p=lambda *v:tuple(int(round(x*K)) for x in v)
    def rr(x0,y0,x1,y1,r,c):
        cv2.rectangle(o,p(x0+r,y0),p(x1-r,y1),c,-1);cv2.rectangle(o,p(x0,y0+r),p(x1,y1-r),c,-1);[cv2.circle(o,p(x,y),int(r*K),c,-1) for x in(x0+r,x1-r) for y in(y0+r,y1-r)]
    rr(226,27,621,419,20,255)
    cv2.rectangle(o,p(206,104),p(240,342),255,-1)                      # where the lines grow out of the square
    for y0,y1 in((166,203),(244,282)):rr(150,y0,226,y1,(y1-y0)/2-.5,0)  # rounded gaps between them
    for y,s in((104,-1),(342,1)):cv2.circle(o,p(206,y),20*K,0,-1)
    cv2.rectangle(o,p(150,90),p(206,360),0,-1)
    for x,y0,y1 in((150,124,166),(33,203,244),(103,282,322)):rr(x,y0,260,y1,(y1-y0)/2-.5,255)
    c=(424.5,223);yy,xx=np.mgrid[:o.shape[0],:o.shape[1]]/K;d=np.hypot(xx-c[0],yy-c[1]);g=d<129
    for i in range(8):
        a=i*math.pi/4;u=(xx-c[0])*math.cos(a)+(yy-c[1])*math.sin(a);v=-(xx-c[0])*math.sin(a)+(yy-c[1])*math.cos(a);r=6
        qx=np.maximum(np.abs(u-120)-38+r,0);qy=np.maximum(np.abs(v)-25+r,0);g|=np.hypot(qx,qy)<r
    o[g]=0;o[d<96]=255
    C=np.array([425,222.5]);P=[np.array(q,float) for q in((425,160),(483,192),(483,257),(425,289),(368,257),(368,192))]
    for f in([P[0],P[1],C,P[5]],[P[1],P[2],P[3],C],[C,P[3],P[4],P[5]]):
        m=sum(f)/4;t=np.zeros_like(o);cv2.fillPoly(t,[np.int32(np.array(f)*K)],255);t=cv2.erode(t,np.ones((3*K,3*K),'uint8'));o[t>0]=0
    return cv2.GaussianBlur(o,(0,0),5)>127
def olive(m):
    """m: rough mask of the olive O. The ring and the olive become true ellipses; leaves and stem stay as drawn."""
    H,W=m.shape;c,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);n,lb,st,ce=cv2.connectedComponentsWithStats(m)
    big=max(c,key=cv2.contourArea)[:,0,:].astype('float32');low=big[big[:,1]>H*.33];out=cv2.fitEllipse(low)
    hole=np.zeros_like(m);fill=np.zeros_like(m);cv2.ellipse(fill,out,1,-1);n,lb,st,ce=cv2.connectedComponentsWithStats(((m==0)&(fill>0)).astype('uint8'));k=1+st[1:,4].argmax()
    hc=max(cv2.findContours((lb==k).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0,:].astype('float32');hc=hc[hc[:,1]>H*.48];inn=cv2.fitEllipse(hc);cv2.ellipse(hole,inn,1,-1)
    top=m.copy();top[int(H*.30):]=0;top=(cv2.GaussianBlur(top.astype('float32'),(0,0),4)>.5).astype('uint8')
    r=((fill>0)&(hole==0))|(top>0)&(fill==0);r=r.astype('uint8')
    cv2.ellipse(r,((601.,690.),(188.,74.),13),1,-1);cv2.line(r,(649,420),(620,690),1,24,cv2.LINE_AA);return r>0
if __name__=='__main__':
    a=snap();cv2.imwrite('/tmp/s/snap2.png',a*255);m=(cv2.imread('/tmp/s/olive.png',0)>127).astype('uint8');b=olive(m);h=700
    f=lambda x:cv2.resize(x.astype('uint8')*255,(int(x.shape[1]*h/x.shape[0]),h),interpolation=cv2.INTER_AREA);cv2.imwrite('/tmp/s/a.jpg',np.hstack([f(a),f(m),f(b)]))
