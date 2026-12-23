"""Independent finite-difference and travelling-wave superposition reference."""
from pathlib import Path
import importlib.util,sys,numpy as np,math,itertools
p=Path(__file__).parent
source=next(x for x in (p/'08_Schallwellen_Luftsaeulen.py',p.parent/'schallwellen_luftsaeulen.py',p.parent/'08_Schallwellen_Luftsaeulen.py') if x.exists())
spec=importlib.util.spec_from_file_location('mw08',source);m=importlib.util.module_from_spec(spec);sys.modules['mw08']=m;spec.loader.exec_module(m)
cnt=0;worst=0;worst_diff=0;worst_mom=0
for L,c,A,e,n,cor in itertools.product([.3,.6,2],[300.,340.,370.],[0,20,100],range(4),range(1,9),[False,True]):
    p=m.Params(L=L,c=c,A=A,ends=e,n=n,mode=1,correction=cor)
    l=p.Leff; lam=(4*l/(2*n-1) if e in (2,3) else 2*l/n)
    assert abs(p.freq-c/lam)<1e-10
    k=2*np.pi/lam;w=c*k;x=np.linspace(p.left,p.right,13);t=np.linspace(0,1/p.freq,9)[:,None]
    # superposition of counterpropagating solutions in sine / cosine phase
    q1=w*t-k*(x+p.offset);q2=w*t+k*(x+p.offset)
    if p.left_open:
        sr=A*1e-6*(np.cos(q1)+np.cos(q2))/2
    else:
        sr=A*1e-6*(np.sin(q2)-np.sin(q1))/2
    s,v,pr=m.fields(p,x,t);worst=max(worst,float(np.max(abs(sr-s))))
    dt=1e-5/w;dx=1e-5/k
    sv=(m.fields(p,x,t+dt)[0]-m.fields(p,x,t-dt)[0])/(2*dt)
    pp=-m.RHO*c*c*(m.fields(p,x+dx,t)[0]-m.fields(p,x-dx,t)[0])/(2*dx)
    pe=(m.fields(p,x+dx,t)[2]-m.fields(p,x-dx,t)[2])/(2*dx)
    ve=(m.fields(p,x,t+dt)[1]-m.fields(p,x,t-dt)[1])/(2*dt)
    worst_diff=max(worst_diff,np.max(abs(sv-v))/max(p.vhat,1e-9),np.max(abs(pp-pr))/max(p.phat,1e-9))
    worst_mom=max(worst_mom,np.max(abs(pe+m.RHO*ve))/max(m.RHO*p.vhat*w,1e-9))
    cnt+=1
assert worst<1e-15 and worst_diff<1e-8 and worst_mom<1e-8
print(f'OK {cnt} Modalparameterfälle: unabhängige Überlagerungsreferenz, max. Abweichung {worst:.3g} m')
print(f'OK Differenzenquotienten für v, Δp und Impulsgleichung, max. normierte Abweichung {worst_diff:.3g}, {worst_mom:.3g}')
cnt=0
for L,c,f,A in itertools.product([.3,2],[300,370],[100,500,1800],[0,20,100]):
    p=m.Params(L=L,c=c,f=f,A=A);x=np.linspace(0,L,31);t=np.linspace(0,p.period,7)[:,None]
    s,v,pr=m.fields(p,x,t)
    assert np.allclose(m.fields(p,x+c*p.period/7,t+p.period/7),[s,v,pr],atol=1e-10)
    assert np.allclose(pr,m.RHO*c*v)
    cnt+=1
print(f'OK {cnt} fortschreitende Parameterfälle: Translation mit c und Druck/Schnelle-Verhältnis')
print('FINAL 3/3 bestanden')
