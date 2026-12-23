import numpy as np, cv2
from PIL import Image
src=np.asarray(Image.open('/mnt/user-data/uploads/0d6ddadc-image.png').convert('RGB'))
im=src.astype(np.float32); bg=np.array([253,241,221],np.float32)
d=np.sqrt(((im-bg)**2).sum(-1))
near=(d<28).astype(np.uint8)
n,lab=cv2.connectedComponents(near,connectivity=4)
border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
bgmask=np.isin(lab,list(border))
fg=(~bgmask).astype(np.float32)
# soft edge: alpha from distance to bg colour, only in a thin band at the border of fg
band=cv2.dilate(bgmask.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool) & (fg>0)
soft=np.clip((d-6)/60,0,1)
a=fg.copy(); a[band]=np.maximum(soft[band],0)
a[bgmask]=0
aa=np.maximum(a,1e-3)[...,None]
col=np.where(a[...,None]<1,np.clip((im-(1-aa)*bg)/aa,0,255),im)
rgba=np.dstack([col,a*255]).astype(np.uint8)
# remove the orange arc above the "e" of Teranga (belongs to the wordmark)
Image.fromarray(rgba).save('logo-full-transparent.png')
em=rgba.copy(); em[596:,:575,3]=0; em[620:,:,3]=0
Image.fromarray(em[:640]).save('emblem-raw.png')
