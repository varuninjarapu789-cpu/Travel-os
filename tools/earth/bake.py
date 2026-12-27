"""Grades three Earth looks from the same Natural Earth data (public domain). Each gives: a small first image,
a 4096-wide globe and 45-degree detail tiles (16200 wide in total) that load only when the view is close."""
import cv2,numpy as np,os,sys
from concurrent.futures import ProcessPoolExecutor
S=os.environ.get('EARTH_SRC','source/');O=os.environ.get('EARTH_OUT','out/')  # .npy copies of the four Natural Earth rasters, and where to write
H=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)/255  # BGR
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
LOOK={
 'a':dict(steppe='#957A58',forest='#4B4535',grass='#75674E',desert='#C0A57C',ice='#D8CCB8',cold='#7E7466',high='#BFA680',hi=.45,deep='#08131C',shelf='#152C3B',relief=1.25,sea=.9,warm=(.94,1.0,1.05)),
 'b':dict(steppe='#89705A',forest='#33422E',grass='#5D6442',desert='#B99F78',ice='#D0D6DA',cold='#6D6B60',high='#8C8272',hi=.35,deep='#081622',shelf='#1D3A4C',relief=1.2,sea=1.0,warm=(1,1,1.01)),
 'm':dict(steppe='#8D7356',forest='#3B4230',grass='#625F45',desert='#BCA27A',ice='#D6D1C5',cold='#736B5F',high='#A08E74',hi=.38,deep='#08141D',shelf='#183140',relief=1.25,sea=.95,warm=(.98,1.0,1.03)),
 'c':dict(steppe='#30373E',forest='#20272E',grass='#272F37',desert='#3B434B',ice='#545C65',cold='#2D343C',high='#475059',hi=.5,deep='#060A10',shelf='#0F1924',relief=.95,sea=.55,warm=(1.0,1,1)),
}
def grade(k,lc,sr,gy,ob):
    p={a:(H(v) if isinstance(v,str) else v) for a,v in LOOK[k].items()}
    lc=lc.astype(np.float32)/255;b,g,r=lc[...,0],lc[...,1],lc[...,2];gy=gy.astype(np.float32);sr=sr.astype(np.float32)/206
    land=np.clip((gy-106)/24,0,1)[...,None]
    d=g-r;sat=np.minimum(r,g)-b;forest=sm(.032,.115,d);ice=sm(.0,.04,b-r)*(1-forest);left=1-forest-ice
    cold=(1-sm(.03,.085,sat))*(1-sm(.93,.96,r))*left;left=left-cold;grass=sm(-.024,.012,d)*(1-.8*sm(.945,.97,r))*left;left=left-grass;steppe=sm(.02,.055,-d)*left;desert=left-steppe
    c=sum(w[...,None]*p[n] for n,w in(('forest',forest),('grass',grass),('steppe',steppe),('desert',desert),('ice',ice),('cold',cold)))
    rel=np.clip((sr-1)*p['relief'],-.75,.6)
    # height, with the hill shading divided out
    e=sm(150,205,cv2.GaussianBlur(gy,(0,0),6))*(1-ice)
    c=c+(p['high']-c)*(e*p['hi'])[...,None]
    sh=(1+rel)[...,None]
    c=c*np.where(sh>1,1+(sh-1)*np.array([.75,.92,1.0],np.float32)*1.35,sh**np.array([.86,.97,1.0],np.float32))*np.array(p['warm'],np.float32)
    o=cv2.cvtColor(ob,cv2.COLOR_BGR2GRAY).astype(np.float32)/255;base=cv2.GaussianBlur(o,(0,0),14);d=sm(.46,.76,base)
    s=p['deep']+(p['shelf']-p['deep'])*d[...,None];s=s*np.clip(1+(o-base)*3.2*p['sea'],.45,1.8)[...,None]
    out=s+(c-s)*land
    return (np.clip(out,0,1)**(1/1.5)*255+.5).astype(np.uint8)   # stored lighter so dark seas keep their detail; the shader undoes it
def load():return [np.load(S+n+'.npy',mmap_mode='r') for n in('NE1_LR_LC','SR_LR','GRAY_LR_SR_W','OB_LR')]
def cut(m,x0,y0,w,h,pad):
    X=np.arange(x0-pad,x0+w+pad)%16200;Y=np.clip(np.arange(y0-pad,y0+h+pad),0,8099)
    x=X if (X[1:]<X[:-1]).any() else slice(X[0],X[-1]+1);a=m[Y[0]:Y[-1]+1][:,x];return a[Y-Y[0]]
def tile(a):
    k,i,j,q=a;D=load();P=60;t=[np.ascontiguousarray(cut(m,i*2025-11,j*2025-11,2048,2048,P)) for m in D]
    if not (t[2][P:-P,P:-P]!=106).mean()>.004:return 0
    f=f'{O}{k}/t{i}_{j}.webp';cv2.imwrite(f,grade(k,*t)[P:-P,P:-P],[cv2.IMWRITE_WEBP_QUALITY,q]);return os.path.getsize(f)
def globe(k,q=84):
    D=load();rows=[]
    for y in range(0,8100,2025):
        P=60;t=[np.ascontiguousarray(cut(m,0,y,16200,2025,P)) for m in D];g=grade(k,*t)[P:-P,P:-P];rows.append(cv2.resize(g,(4096,512),interpolation=cv2.INTER_AREA))
    im=np.vstack(rows);cv2.imwrite(f'{O}{k}/globe.png',im);cv2.imwrite(f'{O}{k}/globe.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]);cv2.imwrite(f'{O}{k}/first.webp',cv2.resize(im,(1024,512),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,70])
if __name__=='__main__':
    ks=sys.argv[2] if len(sys.argv)>2 else 'abc'
    if sys.argv[1]=='globe':
        for k in ks:globe(k)
    elif sys.argv[1]=='japan':
        with ProcessPoolExecutor(2) as ex:print(list(ex.map(tile,[(k,7,1,80) for k in ks]+[(k,6,1,80) for k in ks])))
    else:
        with ProcessPoolExecutor(2) as ex:
            J=[(k,i,j,78) for k in ks for j in range(4) for i in range(8)];r=list(ex.map(tile,J));print(sum(r)/1e6,'MB',sum(1 for x in r if x),'tiles')
