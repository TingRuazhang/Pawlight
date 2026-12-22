from craft import *
def west(f):
    if f<84:
        u=f/84;v=.38*u+.62*sm(u)
        return (-3.421+v*4.477,-56.427+8.071*v,5.972-2.107*v),(-.28+.32*v,.18,6.664+.414*v),39.72-1.947*v,.608,None,0
    if f<124:
        u=(f-84)/40
        return (-5.191+1.481*u,-16.31+2.581*u,1.844+.734*u),(-2.346+.825*u,-3.872,2.281+.863*u),28.651+4.831*u,.566,(-5.347,-8.938,2.311) if u<.1 else (-5.347+5.347*prog(u,.1,.76),-8.938+8.438*prog(u,.1,.76),2.311+.568*prog(u,.1,.76)),0
    u=clamp((f-124)/56)
    return (1.143-1.283*sm(u),-7.686+.77*sm(u),3.091+.56*sm(u)),(-.044,-1.061,4.365),58.44+4.28*sm(u),.469,(0,-1.163,4.54),0
def chime(f):
    t=(f-146)/24
    return 0 if t<0 else (1-exp(-19*t))*exp(-1.61*t)*sin(t*16.36)*1.48
def packcamera(ps):
    p,a,ln,ap,f,r=ps
    return list(p)+list(a)+[ln,ap,(V(f)-V(p)).dot((V(a)-V(p)).normalized()) if f is not None else (V(a)-V(p)).length]
