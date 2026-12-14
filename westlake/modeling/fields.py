# SPDX-License-Identifier: GPL-3.0-or-later
import numpy as np,sys
sys.path.insert(0,'work/lib')
import cv2
rng=np.random.default_rng(1790)
# unitless Fourier gradient basis for traveling gravity and capillary wave packets
def store(file,x,y,z):
 a=(np.stack([z,y,x],axis=-1)*.5+.5).clip(0,1)
 cv2.imwrite('ref/'+file+'.png',np.uint16(a[::-1]*65535))
n=1024
xy=np.fft.fftfreq(n,1/n)
kx,ky=np.meshgrid(xy,xy)
k=np.maximum(.00001,np.hypot(kx,ky))
W=np.fft.fft2(rng.normal(size=(n,n)))
power=np.exp(-1.0*(26/k)**2-1.4*(k/235)**2)*((.22*kx+ky*.975)**2/k**2)**2/k**4.25
H=W*np.sqrt(power)
dx=np.fft.ifft2(H*1j*kx).real;dy=np.fft.ifft2(H*1j*ky).real
store('Light_air',dx/dy.std()*.27,dy/dy.std()*.27,(dy*0))
# local scale 64x32m coordinate system. superpose the two divergent wave fans and transverse crests
x,y=np.meshgrid(np.linspace(-54,10,2048),np.linspace(-16,16,1024))
h=np.zeros_like(x)
for base,intensity in [(3.94,.67),(-3,1),(-4.24,.64)]:
 d=base-x
 w=np.abs(y)-.49
 shape=w-(np.maximum(.0,d)*.351)
 env=np.clip(d*.49,0,1)*np.exp(-np.maximum(d,0)/22)*np.clip((50-d)/12,0,1)
 h+=intensity*(np.cos(5.97*shape+.03*d)*np.exp(-abs(shape+.24)*1.22)+.45*np.sin(9.7*shape)*np.exp(-abs(shape+1.45)*1.41))*env
 h+=intensity*.37*np.sin(d*6.84+w*w*.23)*np.exp(-(abs(y)/2.2)**2)*env
h+=cv2.GaussianBlur(rng.normal(size=x.shape),(0,0),1.6)*np.exp(-abs(y)/.72)*np.clip((-x-4)/3,0,1)*np.exp(np.minimum(x,0)/12)
dy,dx=np.gradient(h,1/32)
store('Boat_wake',-dx*.106,-dy*.106,np.zeros_like(x))
