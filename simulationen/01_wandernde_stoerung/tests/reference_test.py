"""Vergleich des diskreten Modells mit unabhängiger DOP853-Integration."""
import importlib.util,sys
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
here=Path(__file__).parent
src=next(x for x in (here/'01_Welle_als_wandernde_Stoerung.py',here.parent/'welle_als_wandernde_stoerung.py',here.parent/'01_Welle_als_wandernde_Stoerung.py',here/'welle_als_wandernde_stoerung.py') if x.exists())
spec=importlib.util.spec_from_file_location('mw01_reference',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
max_u=max_v=max_cont=max_strain=0.;cases=points=0
for c in (1.,4.):
 for T in (1.5,4.):
  for kind in m.KINDS:
   p=m.Params(.1,c,T,kind);sim=m.Wave(p,length=20)
   n=len(sim.x)-2;dt=sim.dt
   def drive(t):
    if kind=='Harmonisch':
     g=(1-np.cos(np.pi*t/T))/2 if t<T else 1.
     return .1*g*np.sin(2*np.pi*t/T)
    q=0.
    for start,sgn in ([(0.,1.),(1.35*T,-1.)] if kind=='Doppelimpuls' else [(0.,1.)]):
     if start<t<start+T:q+=.05*sgn*(1-np.cos(2*np.pi*(t-start)/T))
    return q
   def rhs(t,y):
    u=y[:n];v=y[n:];q=np.r_[drive(t),u,0.]
    return np.r_[v,(c/sim.dx)**2*np.diff(q,2)]
   end=min(10/c+T,18/c)
   kmax=int(end/dt)
   steps=np.unique(np.linspace(0,kmax,120).astype(int))
   ts=steps*dt;sol=solve_ivp(rhs,(0,ts[-1]),np.zeros(2*n),t_eval=ts,method='DOP853',rtol=2e-10,atol=2e-12,max_step=.06/c)
   assert sol.success
   for i,num in enumerate(steps):
    while sim.n<num:sim.step()
    max_u=max(max_u,np.max(abs(sim.u[1:-1]-sol.y[:n,i]))/p.amp)
    max_v=max(max_v,np.max(abs(sim.v[1:-1]-sol.y[n:,i]))/(2*np.pi*p.amp/T))
    max_strain=max(max_strain,max(abs(np.diff(sim.u)/sim.dx)))
    # In long-wave limit compare against continuum before boundary reflection.
    keep=sim.x<=12
    if kind=='Harmonisch' and c*T>=4:
     ref=np.array([drive(ts[i]-x/c) if ts[i]>=x/c else 0 for x in sim.x[keep]])
     max_cont=max(max_cont,float(max(abs(sim.u[keep]-ref))/p.amp))
   cases+=1;points+=len(ts)
assert max_u<.015 and max_v<.03,(max_u,max_v)
assert max_cont<.08,max_cont
assert max_strain<.6,max_strain
print(f"Unabhängige DOP853-Prüfung: {cases} Kombinationen × 120 Zeitpunkte = {points} Zeitpunkte. Max. normierte Auslenkungsabweichung {max_u:.4g}; Schnelle {max_v:.4g}; Kontinuumsvergleich bei λ ≥ 4 m: {max_cont:.4g}; max. beobachtete Dehnung {max_strain:.4g}.")
