import argparse
from PIL import Image
import numpy as np
ap=argparse.ArgumentParser()
ap.add_argument('--design',required=True); ap.add_argument('--out',required=True)
ap.add_argument('--product',choices=['tee','tote','wallart','mug','journal'],required=True)
ap.add_argument('--item-color',choices=['dark','light'],required=True)
a=ap.parse_args()
LOGO='docs/unity-keepsakes/brand/uk-mark-transparent.png'
base=Image.open(a.design).convert('RGBA'); W,H=base.size
logo=Image.open(LOGO).convert('RGBA')
frac={'tee':1/12,'tote':1/12,'wallart':0.12,'mug':1/16,'journal':0.10}[a.product]
w=round(W*frac); h=round(logo.height*w/logo.width)
L=logo.resize((w,h),Image.LANCZOS)
if a.item_color=='light':
    arr=np.array(L); nav=np.zeros_like(arr); nav[...,0]=14; nav[...,1]=30; nav[...,2]=64; nav[...,3]=arr[...,3]
    L=Image.fromarray(nav,'RGBA')
if a.product in ('tee','tote'):
    x=round(W*150/1800); y=round(H-H*170/2400-h)
elif a.product=='wallart':
    x=(W-w)//2; y=round(H-H*0.10-h)
elif a.product=='mug':
    x=round(W*0.06); y=round(H-H*0.12-h)
else:
    x=round(W-W*0.06-w); y=round(H-H*0.06-h)
base.alpha_composite(L,(x,y)); base.save(a.out); print('saved',a.out,'logo',w,'x',h)
