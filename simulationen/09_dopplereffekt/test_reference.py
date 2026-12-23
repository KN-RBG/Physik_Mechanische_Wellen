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
# Freely positioned left/right collinear and off-axis paths, translations and fly-by.
for mode in (0,1,2):
 for xB,yB in ((-10,0),(0,2),(4,6),(-3,-8),(20,-20)):
  for vq in (-250,0,100,250):
   for vb in (-250,0,85,250):
    if math.hypot(xB,yB)>=m.MIN_GAP:cases.append(m.Params(mode=mode,xB=xB,yB=yB,vQ=vq,vB=vb,duration=.160))
for _ in range(260):
 xQ,yQ,xB,yB=[rng.uniform(-20,20) for _ in range(4)]
 if math.hypot(xB-xQ,yB-yQ)>=m.MIN_GAP:cases.append(m.Params(c=rng.uniform(300,370),f=rng.uniform(100,1000),vQ=rng.uniform(-250,250),vB=rng.uniform(-250,250),mode=rng.choice([0,1,2]),xQ=xQ,yQ=yQ,xB=xB,yB=yB,duration=rng.choice([.080,.160,.320])))
maximum=0;events=0;ferr=0.;rayerr=0.;tested_freq=0
for p in cases:
 t=p.end
 got=[]
 n=0
 while n/p.f<=t+1e-12:
  e=n/p.f;ctr=p.xQ+p.qv*e
  fun=lambda a:math.hypot(p.xB+p.bv*a-ctr,p.yB-p.yQ)-p.c*(a-e)
  if e<t and fun(t)<=1e-10:
   if fun(e)<=0:got.append(e)
   elif fun(t)<0:got.append(brentq(fun,e,t,xtol=1e-15))
   else:got.append(t)
  n+=1
 actual=m.arrivals(p,t)
 assert len(got)==len(actual),(p,len(got),len(actual))
 if len(actual):maximum=max(maximum,float(np.max(np.abs(actual-got))));events+=len(actual);np.testing.assert_allclose(actual,got,rtol=0,atol=2e-12)
 if len(got)>1:
  np.testing.assert_allclose(1/np.diff(got)[-1],m.measured(p,t),rtol=1e-9)
  if abs(p.yB-p.yQ)<1e-12:np.testing.assert_allclose(1/np.diff(got),p.fB,rtol=1e-9)
 # Independently solve the retarded time for continuous reception, and check its finite-difference derivative.
 def ret(obs):
  g=lambda e:math.hypot(p.xB+p.bv*obs-(p.xQ+p.qv*e),p.yB-p.yQ)-p.c*(obs-e)
  if g(0)>0:return None
  return brentq(g,0,obs,xtol=1e-15)
 for obs in (t*.35,t*.7,t*.93):
  e=ret(obs);actual_e,nx,ny=m.retarded(p,obs)
  if e is None:assert math.isnan(actual_e)
  else:
   np.testing.assert_allclose(actual_e,e,atol=2e-12,rtol=0);rayerr=max(rayerr,abs(actual_e-e))
   eps=1e-7*min(1,t/.08);a=ret(obs-eps);b=ret(obs+eps)
   if a is not None and b is not None:
    fd=p.f*(b-a)/(2*eps);f0=m.instantaneous(p,obs)
    np.testing.assert_allclose(fd,f0,rtol=2e-5,atol=2e-5);ferr=max(ferr,abs(fd-f0));tested_freq+=1
print(f'FINAL {len(cases)} / {len(cases)} cases, {events} front arrivals; max absolute time error {maximum:.6g} s; {tested_freq} instantaneous finite-difference checks, max {ferr:.6g} Hz; retarded time error {rayerr:.6g} s')
