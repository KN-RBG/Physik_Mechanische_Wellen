"""Numerischer Referenzvergleich mit skalarer sin²-Form und zentraler Zeitableitung."""
from pathlib import Path
import math,random,importlib.util,sys
import numpy as np
here=Path(__file__).parent
src=here/'03_Gegenlaeufige_Einzelstoerungen.py'
if not src.exists():src=here.parent/'gegenlaeufige_einzelstoerungen.py'
spec=importlib.util.spec_from_file_location('mw03',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
def scalar(q,x,t):
    def f(A,b,u):return A*math.sin(math.pi*(u/b+.5))**2 if -.5<u/b<.5 else 0
    z1=f(q.sign1*q.A1,q.b1,x-q.x1-q.c*t);z2=f(q.sign2*q.A2,q.b2,x-q.x2+q.c*t)
    return z1,z2,z1+z2
rng=random.Random(3103);errors=[0.,0.];n=0;h=1e-6
for sign1 in (-1,1):
 for sign2 in (-1,1):
  for i in range(20):
   q=m.Params(A1=rng.uniform(0,8),A2=rng.uniform(0,8),b1=rng.uniform(.6,4),b2=rng.uniform(.6,4),x1=rng.uniform(2,8),x2=rng.uniform(12,18),c=rng.uniform(.5,4),sign1=sign1,sign2=sign2)
   for t in (0,q.crossing*.8,q.crossing,q.crossing*1.1,q.end):
    xs=np.linspace(0,20,251)
    actual=m.model(q,xs,t)
    for j,x in enumerate(xs):
     ref=scalar(q,float(x),t)
     fd=(np.asarray(scalar(q,float(x),t+h))-np.asarray(scalar(q,float(x),t-h)))/(2*h)
     errors[0]=max(errors[0],*(abs(float(actual[k][j])-v) for k,v in zip(('s1','s2','s'),ref)))
     errors[1]=max(errors[1],*(abs(float(actual[k][j])-v) for k,v in zip(('v1','v2','v'),fd)));n+=1
print(f'{n} unabhängige Ort-Zeit-Fälle mit je sechs Werten; max. Auslenkungsfehler {errors[0]:.3g} cm, max. Schnellenfehler {errors[1]:.3g} cm/s (Differenzenquotient)')
assert errors[0]<1e-11 and errors[1]<5e-3
