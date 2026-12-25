"""Movimento longitudinal de corpo rígido em ar parado, SI. Polares referidas ao CG."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import RegularGridInterpolator


def polar(velocidades,angulos_graus,coeficientes):
    """Tabela retangular [velocidade, ângulo, (CL, CD, Cm)]. Extrapolação proibida."""
    dados = np.asarray(coeficientes,float)
    if (dados.shape!=(len(velocidades),len(angulos_graus),3) or not np.isfinite(dados).all()
            or (dados[:,:,1]<0).any() or min(len(velocidades),len(angulos_graus))<2):
        raise ValueError("Tabela de forças e momentos incompleta.")
    return RegularGridInterpolator((velocidades,angulos_graus),dados,bounds_error=True)


def simular(tabela, *, massa_kg, inercia_kg_m2, area_m2, corda_m, velocidade_ms, altura_m,
            trajetoria_graus, atitude_graus, ar_kg_m3, cmq, clq, passo_s, limite_s, giro_rad_s=0.):
    """Derivadas de taxa em relação a q*c/(2V). Cm positivo levanta o nariz."""
    if any(not 0 < v < np.inf for v in (massa_kg,inercia_kg_m2,area_m2,corda_m,velocidade_ms,
                                         altura_m,ar_kg_m3,passo_s,limite_s)):
        raise ValueError("Confira parâmetros e unidades.")
    def derivada(t,y):
        x,h,v,gama,theta,q = y
        if v<=0:
            raise ValueError("Velocidade fora do domínio.")
        cl,cd,cm = tabela([[v,np.degrees(theta-gama)]])[0]
        k = .5*ar_kg_m3*v*v*area_m2
        taxa = q*corda_m/(2*v)
        return (v*np.cos(gama), v*np.sin(gama), -k*cd/massa_kg-9.80665*np.sin(gama),
                (k*(cl+clq*taxa)/massa_kg-9.80665*np.cos(gama))/v,
                q,k*corda_m*(cm+cmq*taxa)/inercia_kg_m2)
    def solo(t,y):
        return y[1]
    solo.direction = -1
    solo.terminal = True
    y0 = (0.,altura_m,velocidade_ms,np.radians(trajetoria_graus),np.radians(atitude_graus),giro_rad_s)
    r = solve_ivp(derivada,(0,limite_s),y0,max_step=passo_s,rtol=1e-8,atol=1e-10,events=solo)
    if not r.success or not len(r.t_events[0]):
        raise ValueError("Trajetória incompleta.")
    return dict(alcance_m=float(r.y[0,-1]),duracao_s=float(r.t[-1]),tempo_s=r.t.tolist(),
                estado=r.y.T.tolist(),incidencia_graus=np.degrees(r.y[4]-r.y[3]).tolist())
