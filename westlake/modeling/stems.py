# SPDX-License-Identifier: GPL-3.0-or-later
"""Print two synchronized stems that sum exactly to the stereo master."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
code=Path("src/music.py").read_text(encoding="utf-8-sig")
scope={}
exec(compile(code[:code.index("print('RMS'")],"music.py","exec"),scope)
sr,a=wavfile.read("delivery/Morning.wav")
assert sr==48000 and a.shape==(30*sr,2)
assert np.array_equal(a,np.int16(scope["y"]*32767))
t=scope["t"];fade=scope["fade"]
f=fade(t,0,.75)[:,None]*(1-fade(t,27.24,29.996))[:,None]
bed=scope["scene"]
x=scope["music"]*.765+bed
gain=np.divide(scope["y"],x,out=np.repeat(f*1.78*.728,2,axis=1),where=abs(x)>1.e-10)
nature=np.rint(bed*gain*32767).astype('int32')
instrumental=a.astype('int32')-nature
assert np.array_equal(nature+instrumental,a)
out=Path("delivery/stems");out.mkdir(exist_ok=True)
for n,v in [("Music",instrumental),("Ambience",nature)]:
 assert abs(v).max()<=32767
 print(n,20*np.log10(abs(v).max()/32767),20*np.log10(np.std(v/32767)))
 wavfile.write(out/(n+".wav"),sr,np.int16(v))
assert np.array_equal(sum(wavfile.read(f)[1].astype('int32') for f in out.glob('*.wav')),a)
print('Verified sample-perfect reconstruction of both channels for 30 seconds.')

