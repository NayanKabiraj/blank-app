from PIL import Image,ImageFilter,ImageOps,ImageEnhance
import numpy as np,sys
def blur(a,r):
    return np.array(Image.fromarray(a.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)
def comic(src,dst,W=1920,H=1080):
    im=Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)
    m=np.asarray(ImageOps.grayscale(im)).mean()/255              # lift dark frames first, so the flat colours stay readable
    g0=np.clip(np.log(0.42)/np.log(max(m,0.02)),0.5,1.0)
    im=Image.fromarray((255*(np.asarray(im)/255.0)**g0).astype('uint8'))
    # edge-preserving smooth: two median passes
    sm=im.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MedianFilter(3))
    sm=ImageEnhance.Color(sm).enhance(1.55)
    sm=ImageEnhance.Contrast(sm).enhance(1.18)
    a=np.array(sm).astype(float)
    L=(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])
    # cel shading: quantise luminance to 6 tones, keep hue by rescaling colour
    levels=6
    Lq=(np.floor(L/256*levels)+0.5)/levels*256
    k=np.clip(Lq/np.maximum(L,1),0.6,1.5)[...,None]        # a cap keeps near-black pixels from turning into pure blue
    cel=(a*k)
    cel=np.clip(cel*1.08,0,255)
    # soften banding blend with original colour slightly
    cel=0.78*cel+0.22*a
    # ink lines: difference of gaussians on luminance (fine + bold)
    g=np.array(ImageOps.grayscale(im)).astype(float)
    d1=blur(g,1.0)-blur(g,2.6)
    d2=blur(g,2.0)-blur(g,5.0)
    ink=((d1<-5.5)|(d2<-9.0))
    ink=np.array(Image.fromarray((ink*255).astype('uint8')).filter(ImageFilter.MinFilter(1)))>0
    # thicken slightly
    inkimg=Image.fromarray((ink*255).astype('uint8')).filter(ImageFilter.MaxFilter(3))
    ink=np.array(inkimg)>0
    out=cel.copy()
    out[ink]=(14,10,18)
    # fine halftone only in the darkest tones, light touch
    y,x=np.mgrid[0:H,0:W]
    dark=np.clip(1-L/110,0,1)
    dots=(((x%10)-5)**2+((y%10)-5)**2)<(dark*13)
    out[dots&~ink]*=0.8
    res=Image.fromarray(out.clip(0,255).astype('uint8')).filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2))
    res.save(dst)
if __name__=='__main__':
    comic(sys.argv[1],sys.argv[2])
