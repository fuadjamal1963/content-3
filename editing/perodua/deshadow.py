import numpy as np, subprocess, sys
W,H=1080,1920
X0,X1,Y0,Y1=660,900,520,820   # region where the leaked dark shape appears
src=sys.argv[1]; mode=sys.argv[2]
def frames(path):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',path,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    n=W*H*3
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
def darkmask(roi):
    r,g,b=[roi[...,i].astype(np.int16) for i in range(3)]
    lum=(r*3+g*6+b)//10
    return lum
if mode=='plate':
    rois=[f[Y0:Y1,X0:X1].copy() for i,f in enumerate(frames(src)) if i%3==0]
    st=np.stack(rois).astype(np.int16)
    lum=(st[...,0]*3+st[...,1]*6+st[...,2])//10
    # background pixels: brightest-ish values over time (blob & arm are darker/varied) -> use per-pixel 80th percentile of luminance index
    idx=np.argsort(lum,axis=0)[int(len(rois)*0.8)]
    plate=np.take_along_axis(st,idx[None,...,None].repeat(3,-1),0)[0].astype(np.uint8)
    np.save(sys.argv[3],plate)
    from PIL import Image; Image.fromarray(plate).save(sys.argv[3].replace('.npy','.png'))
else:
    from scipy import ndimage
    plate=np.load(sys.argv[3]).astype(np.int16); out=sys.argv[4]
    pl_l=(plate[...,0]*3+plate[...,1]*6+plate[...,2])//10
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
        '-c:v','libx264','-preset','fast','-crf','12','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    prev=None
    for f in frames(src):
        f=f.copy(); roi=f[Y0:Y1,X0:X1].astype(np.int16)
        l=(roi[...,0]*3+roi[...,1]*6+roi[...,2])//10
        r,g,b=roi[...,0],roi[...,1],roi[...,2]
        diff=np.abs(roi-plate).sum(-1)
        # leaked shape: dark navy/black, much darker than plate, not skin (skin has r>b clearly)
        m=(l<95)&(pl_l-l>35)&(diff>70)&(b+12>=r)
        m=ndimage.binary_opening(m,iterations=1)
        lab,n=ndimage.label(m)
        if n:
            sizes=ndimage.sum(m,lab,range(1,n+1))
            m=np.isin(lab,1+np.where(sizes>40)[0])
        near=ndimage.binary_dilation(m,iterations=14)
        skin=(r-b>18)
        fr=near&(pl_l-l>14)&(l<165)&~skin&(diff>30)
        # wall zone (above rack): any small darker non-skin speck not attached to the person
        wall=np.zeros_like(m); wall[:185]=True
        cand=wall&(pl_l-l>9)&~skin
        lb,nn=ndimage.label(cand)
        if nn:
            keep=np.zeros(nn+1,bool)
            for k,sl in enumerate(ndimage.find_objects(lb),1):
                sz=(lb[sl]==k).sum()
                keep[k]=(sl[1].start>2) and sz<2500
            cand=keep[lb]
        m=ndimage.binary_dilation(m|fr|cand,iterations=6)
        a=ndimage.gaussian_filter(m.astype(np.float32),2.5)[...,None]
        if prev is not None: a=np.maximum(a,prev*0.5)   # soften flicker
        prev=a
        f[Y0:Y1,X0:X1]=(roi*(1-a)+plate*a).clip(0,255).astype(np.uint8)
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); enc.wait()
