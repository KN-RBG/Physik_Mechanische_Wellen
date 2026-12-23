"""Numerically integrate each particle independently; no production phase model used by reference."""
import pathlib,sys
import numpy as np
from scipy.integrate import solve_ivp
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent))
from harmonische_wellen import Parameters,state,phasor
cases=[Parameters(),Parameters(.2,.5,2,.5),Parameters(3,5,20,2),Parameters(3,5,2,2),Parameters(1.7,1.3,6.5,1.2)]
for p in cases:
    omega=2*np.pi/p.T
    t=np.linspace(0,p.duration,1001); maximum=0.
    for n in range(p.N):
        x=n*p.dx;ta=x*p.T/p.lam
        sol=solve_ivp(lambda t,z:[z[1],-omega*omega*z[0]],(ta,p.duration),[0.,p.A*omega],rtol=2e-12,atol=2e-13,method="DOP853",dense_output=True)
        expected=np.zeros_like(t);active=t>=ta;expected[active]=sol.sol(t[active])[0]
        error=float(np.max(abs(expected-state(p,x,t))));maximum=max(maximum,error)
        assert np.allclose(expected,state(p,x,t),rtol=2e-9,atol=2e-9)
        z=sol.sol(t[active]);q=np.array([phasor(p,x,ti) for ti in t[active]])
        assert np.allclose(q[:,0],z[1]/(p.A*omega),rtol=2e-9,atol=2e-9)
    print("OK",p,"11 Teilchen × 1001 Zeitpunkte; maximale absolute Abweichung (cm)",maximum)
