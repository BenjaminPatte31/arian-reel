import importlib.util, numpy as np, soundfile as sf
spec=importlib.util.spec_from_file_location("s", "/home/claude/reel13f/sfx.py"); s=importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
SR=s.SR; T=7.0; n=int(T*SR)+SR; buf=np.zeros(n)
def add(sig,at):
    i=int(at*SR); j=min(n,i+len(sig)); buf[i:j]+=sig[:j-i]
add(s.pop(600,0.3),0.02); add(s.pop(900,0.22),0.08)
add(s.riser(0.9,0.32),0.02)
add(s.whoosh(0.55,0.35),0.35)
add(s.whoosh(0.4,0.3),0.6)
add(s.thump(0.85),0.92); add(s.pop(1500,0.25),0.92); add(s.whoosh(0.35,0.4),0.9)
for at in (0.95,1.03,1.10): add(s.whoosh(0.32,0.45),at-0.05)
add(s.thump(0.75),1.45); add(s.pop(1300,0.22),1.45); add(s.chime(0.12),1.5)
for i in range(8): add(s.click(0.10),1.48+i*0.05)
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
