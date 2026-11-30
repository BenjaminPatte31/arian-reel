import importlib.util, numpy as np, soundfile as sf
spec=importlib.util.spec_from_file_location("s", "/home/claude/reel13f/sfx.py"); s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
SR=s.SR; T=7.0; n=int(T*SR)+SR; buf=np.zeros(n)
def add(sig,at):
    i=int(at*SR); j=min(n,i+len(sig)); buf[i:j]+=sig[:j-i]
add(s.pop(800,0.3),0.08)
add(s.riser(0.5,0.16),0.12)
for i,at in enumerate((0.12,0.18,0.24,0.3)): add(s.click(0.12),at)
# crayon lumineux : souffle filtré qui suit le tracé (0.42 → 1.62)
dur=1.25; nn=int(dur*SR); rng=np.random.default_rng(3); x=rng.standard_normal(nn)
x=s.hp(s.lp(x,6000),1500); tt=np.arange(nn)/SR
env=np.sin(np.pi*np.clip(tt/dur,0,1))**0.6*(0.6+0.4*np.sin(2*np.pi*7*tt)**2)
add(x*env*0.11,0.42)
add(s.whoosh(0.45,0.4),1.42)
add(s.whoosh(0.3,0.5),1.72)
add(s.thump(0.8),1.86); add(s.pop(1400,0.22),1.86); add(s.chime(0.14),1.9)
for i in range(8): add(s.click(0.10),1.9+i*0.05)
for k,at in enumerate([2.40,2.62,2.80,2.95,3.08,3.19,3.29,3.38,3.47,3.56,3.66]):
    add(s.click(0.32),at); add(s.pop(900+k*90,0.16),at)
add(s.thump(0.5),3.66)
add(s.whoosh(0.6,0.4),3.8)
for i in range(12): add(s.click(0.12),4.35+i*0.045)
add(s.chime(0.2),5.0)
m=s.lp(buf,12000)[:int(T*SR)]
fo=int(0.4*SR); m[-fo:]*=np.linspace(1,0,fo)
m=m/(np.abs(m).max()+1e-9)*0.89
sf.write('sfx.wav',np.stack([m,m],1),SR)
