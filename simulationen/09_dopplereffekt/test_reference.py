"""Independent geometric root finding for each arriving spherical front."""
import importlib.util,sys,pathlib,math,random
import numpy as np
from scipy.optimize import brentq
from dataclasses import replace
d=pathlib.Path(__file__).parent
sp=importlib.util.spec_from_file_location('mw09',d/'09_Akustischer_Dopplereffekt.py');m=importlib.util.module_from_spec(sp);sys.modules['mw09']=m;sp.loader.exec_module(m)
cases=[]
for mode in (0,1,2):
 for c in (300,340,370):
  for f in (100,440,1000):
   for vq in (-250,-40,0,85,250):
    for vb in (-250,-40,0,85,250):
     cases.append(m.Params(c=c,f=f,vQ=vq,vB=vb,mode=mode))
rng=random.Random(909)
for _ in range(100):cases.append(m.Params(c=rng.uniform(300,370),f=rng.uniform(100,1000),vQ=rng.uniform(-250,250),vB=rng.uniform(-250,250),mode=rng.choice([0,1,2])))
maximum=0;events=0
for p in cases:
 t=p.end
 # Determine intersections independently via position-distance residual over the real medium.
 got=[]
 n=0
 while n/p.f<=t+1e-12:
  e=n/p.f;ctr=p.qv*e
  fun=lambda a:abs(m.D0+p.bv*a-ctr)-p.c*(a-e)
  if e<t and fun(t)<=1e-10:
   if fun(e)<=0:got.append(e)
   elif fun(t)<0:got.append(brentq(fun,e,t,xtol=1e-15))
   else:got.append(t)
  n+=1
 actual=m.arrivals(p,t)
 assert len(got)==len(actual),(p,len(got),len(actual))
 if len(actual):maximum=max(maximum,float(np.max(np.abs(actual-got))));events+=len(actual);np.testing.assert_allclose(actual,got,rtol=0,atol=2e-12)
 if len(got)>1:np.testing.assert_allclose(1/np.diff(got),p.fB,rtol=1e-9)
print(f'FINAL {len(cases)} / {len(cases)} cases, {events} front arrivals; max absolute time error {maximum:.6g} s')
