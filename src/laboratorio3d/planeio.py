"""Campanha longitudinal de referência. SI, salvo seções em mm e ângulos em graus."""

import numpy as np
from math import sin, cos, atan2, hypot, radians, degrees, sqrt, pi
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.interpolate import PchipInterpolator

g = 9.80665


def pontos_polar():
    ataques = (3, 6, 10, 15, 22, 35)
    return (
        [("m", 10, b) for b in (0, *ataques)]
        + [("m", v, b) for v in (5, 8, 12) for b in (3, 10, 22)]
        + [("f", 10, b) for b in ataques]
    )


def panel(pts, n, k):
    pts = np.array(pts, float)
    pts[:, :4] /= 1000
    r = np.linspace(0, pts[-1, 0], n + 1)
    # divisão na dobra e nas quebras de diedro
    for h in pts[1:-1, 0]:
        if min(abs(r - h)) > 1e-6:
            r = np.sort(np.append(r, h)) if min(abs(r - h)) > 0.35 * r[1] else r
    y = np.r_[-r[:0:-1], r]
    f, b, z, a = [np.interp(abs(y), pts[:, 0], v) for v in pts.T[1:]]
    c = b - f
    a = np.radians(a)

    def coord(t):
        return np.array([f + c * t, y, z - (t - 0.25) * c * a]).T

    out = []
    for j in range(k):
        q = coord((j + 0.25) / k)
        cp = coord((j + 0.75) / k)
        A, B = q[:-1], q[1:]
        C = (cp[:-1] + cp[1:]) / 2
        N = np.cross(C - (A + B) / 2, B - A)
        N /= np.linalg.norm(N, axis=1)[:, None]
        out.append(np.stack([A, B, C, N]))
    return np.concatenate(out, axis=1)


def line(P, A, B, wake=False):
    r = P - A
    s = P - B
    v = np.cross(r, s)
    arr = np.sum(
        (B - A)
        * (
            r / np.linalg.norm(r, axis=2)[:, :, None]
            - s / np.linalg.norm(s, axis=2)[:, :, None]
        ),
        axis=2,
    )
    core2 = 0
    if wake:
        origin = A if B[0, 0] > A[0, 0] else B
        length = np.maximum(0, P[:, :, 0] - origin[None, :, 0])
        core2 = (0.055 * length) ** 2 * np.sum((B - A) ** 2, axis=1)
    return v * (arr / (4 * pi * (np.sum(v * v, axis=2) + core2 + 1.0e-23)))[:, :, None]


def amortecimento(secoes, referencia, area, corda, fator, n=24, k=8):
    """Derivadas de CL e Cm por q/V em metros, com esteira regularizada."""
    if not 2 <= len(secoes) <= 3 or n < 3 or k < 1 or fator <= 0:
        raise ValueError("Confira asa, estabilizador e resolução")
    for pontos in secoes:
        p = np.asarray(pontos, float)
        if (
            p.ndim != 2
            or p.shape[1] != 5
            or len(p) < 2
            or p[0, 0] != 0
            or not np.isfinite(p).all()
            or np.any(np.diff(p[:, 0]) <= 0)
            or np.any(p[:, 2] <= p[:, 1])
        ):
            raise ValueError("Seções inválidas")
    xc, zc = referencia
    ss = secoes
    panels = [panel(pts, nn, k) for pts, nn in zip(ss, [n, n // 2, n // 3])]
    A, B, C, N = np.concatenate(panels, axis=1)
    D = B - A
    Q = (A + B) / 2
    far = np.array([10.0, 0.0, 0.0])
    vel = (
        line(C[:, None], A, B)
        + line(C[:, None], B, B + far, True)
        + line(C[:, None], A + far, A, True)
    )
    M = np.sum(N[:, None] * vel, axis=2)
    rhs = (C[:, 0] - xc) * N[:, 2] - (C[:, 2] - zc) * N[:, 0]
    U = 2 * np.linalg.solve(M, -rhs) * D[:, 1]
    return fator * np.array([U.sum() / area, U @ (xc - Q[:, 0]) / (area * corda)])


def curva(rows, grade, p, referencia, corda):
    # A segunda curva transfere as diferenças em 10 m/s para os outros nós comuns.
    values = {
        (r["mesh"], float(r["V"]), float(r["alpha"])): np.array(
            [float(r[n]) for n in ("CL", "CD", "Cm")]
        )
        for r in rows
    }
    if len(rows) != 22 or set(values) != set(pontos_polar()) or grade not in ("m", "f"):
        raise ValueError("Confira as 22 condições, duplicatas e resolução")
    out = []
    dx, dz = p["xc"] - referencia[0], p["zc"] - referencia[1]
    for (mesh, v, a), vec in values.items():
        if mesh == "f":
            continue
        if grade == "f" and a:
            vec = vec + values["f", 10, a] - values["m", 10, a]
        cl, cd, cm = vec
        if not np.isfinite(vec).all() or cd <= 0:
            raise ValueError("Polar inválida")
        ca, sa = cos(radians(a)), sin(radians(a))
        cm += (dx * (cl * ca + cd * sa) - dz * (cd * ca - cl * sa)) / corda
        out.append(dict(V=v, alpha=a, CL=cl, CD=cd, Cm=cm))
    rows = out

    def select(V):
        return {
            float(r["alpha"]): np.array([float(r[k]) for k in ("CL", "CD", "Cm")])
            for r in rows
            if float(r["V"]) == V
        }

    base = select(10)
    angles = sorted(base)
    P = PchipInterpolator(angles, np.array([base[a] for a in angles]))
    # Interpolar correções relativas à polar de 10 m/s.
    speeds = {10: lambda a: np.zeros(3)}
    for V in (5, 8, 12):
        w = select(V)
        if not w:
            continue

        correction = {x: w[x] - P(x) for x in w}
        for x in angles:
            if x < min(w) or x > max(w):
                correction[x] = np.zeros(3)
        keys = sorted(correction)
        delta = np.array([correction[x] for x in keys])

        def curve(a, k=keys, vals=delta):
            return np.array([np.interp(a, k, c) for c in vals.T])

        speeds[V] = curve
    limits = sorted(speeds)

    def values(v, deg):
        a = max(angles[0], min(angles[-1], deg))
        res = P(a)
        if len(limits) > 1:
            V = max(limits[0], min(limits[-1], v))
            j = max(1, min(len(limits) - 1, np.searchsorted(limits, V)))
            u, w = limits[j - 1 : j + 1]
            frac = (V - u) / (w - u)
            res += (1 - frac) * speeds[u](a) + frac * speeds[w](a)
        return res

    return values


def taxas(aero, p, K, c, fq, mq, damp=1.0):
    def rhs(t, y):
        x, h, V, b, a, q = y
        cl, cd, cm = aero(V, degrees(a))
        if not cd > 0 or not V > 0:
            raise ValueError("Verifique velocidade e arrasto")
        cl += fq * damp * q / V
        cm += mq * damp * q / V
        F = K * V * V
        db = (F * cl / p["m"] - g * cos(b)) / V
        return (
            V * cos(b),
            V * sin(b),
            -F * cd / p["m"] - g * sin(b),
            db,
            q - db,
            F * c * cm / p["I"],
        )

    return rhs


def equilibrio(aero, p, rhs, K):
    # Para cada ângulo impor que a resultante aerodinâmica equilibre o peso.
    def velocidade(a):
        def err(v):
            cl, cd, _ = aero(v, a)
            return K * v * v * hypot(cl, cd) - g * p["m"]

        if err(5) > 0:
            return 5 * sqrt(g * p["m"] / (err(5) + g * p["m"]))
        if err(12) < 0:
            return 12 * sqrt(g * p["m"] / (err(12) + g * p["m"]))
        return brentq(err, 5, 12, xtol=1e-9)

    def momento(a):
        return aero(velocidade(a), a)[2]

    passos = np.arange(0, 35.01, 0.5)
    mm = [momento(a) for a in passos]
    zeros = [
        brentq(momento, a, b)
        for a, b, m, n in zip(passos, passos[1:], mm, mm[1:])
        if m * n < 0 or m == 0
    ]
    candidatos = []
    for a in zeros:
        v = velocidade(a)
        l, d, m = aero(v, a)
        if l <= 0:
            continue
        b = -atan2(d, l)
        y = np.array([v, b, radians(a), 0])

        def func(Y):
            return np.array(rhs(0, [0, 0, *Y])[2:])

        if max(abs(func(y))) >= 1e-5:
            raise ValueError("Equilíbrio inconsistente")

        def jac(e):
            return np.column_stack(
                [(func(y + v * e) - func(y - v * e)) / (2 * e) for v in np.eye(4)]
            )

        ev = np.linalg.eigvals(jac(1e-5))
        pior = max(ev.real)
        delta = abs(max(np.linalg.eigvals(jac(1e-6)).real) - pior)
        dcm = (aero(v, a + 0.001)[2] - aero(v, a - 0.001)[2]) / radians(0.002)
        dentro = 5 <= v <= 12
        candidatos.append(
            dict(
                alfa_eq=a,
                V_eq=v,
                ang_traj=degrees(b),
                dCm_rad=dcm,
                real_max=pior,
                dif_jac=delta,
                modos=" ".join(f"{x.real:.7g}{x.imag:+.7g}j" for x in ev),
                estavel=int(dentro and dcm < 0 and pior < 0),
                no_dominio=int(dentro),
            )
        )

    candidatos.sort(key=lambda r: (-r["estavel"], -r["no_dominio"], r["alfa_eq"]))
    return candidatos


def simular(rhs, v, da=0, dq=0, dt=0.008, altura=1.5, atitude=3.0):
    def solo(t, y):
        return y[1]

    solo.direction = -1
    solo.terminal = True
    sol = solve_ivp(
        rhs,
        [0, 12],
        [0, altura, v, 0, radians(atitude + da), radians(dq)],
        events=solo,
        rtol=1e-7,
        atol=1e-9,
        max_step=dt,
        dense_output=True,
    )
    if sol.status != 1:
        raise ValueError("Sem contato com o solo no intervalo")
    t = sol.t
    x, h, V, b, a, q = sol.y
    aa = np.degrees(a)
    qq = np.degrees(q)
    if max(np.diff(g * h + V * V / 2)) >= 1e-6 or abs(h[-1]) >= 1e-7:
        raise ValueError("Confira energia e contato")
    valido = int(
        min(aa) >= -1.0e-7
        and max(aa) <= 35.0000001
        and min(V) >= 4.9999999
        and max(V) <= 12.0000001
    )
    return dict(
        v=v,
        da=da,
        dq=dq,
        alcance=x[-1],
        tempo=t[-1],
        amin=min(aa),
        amax=max(aa),
        vmin=min(V),
        vmax=max(V),
        pico_q=max(abs(qq)),
        valido=valido,
    ), sol


def campanha(
    propriedades,
    linhas,
    *,
    referencia,
    area,
    corda,
    derivadas,
    rho=1.225,
    velocidades=(8, 10, 12),
    altura=1.5,
    atitude=3.0,
    dt=0.008,
):
    K = 0.5 * rho * area
    if (
        min(
            area,
            corda,
            rho,
            dt,
            altura,
            propriedades["m"],
            propriedades["I"],
            *velocidades,
        )
        <= 0
        or not np.isfinite(
            [
                *referencia,
                area,
                corda,
                rho,
                *derivadas,
                dt,
                altura,
                atitude,
                *velocidades,
                *(propriedades[k] for k in ("xc", "zc", "m", "I")),
            ]
        ).all()
    ):
        raise ValueError("Confira condições e unidades")
    voos = []
    eqs = []
    for teste, dx, fator, damp in [
        ("soltura", 0, 1, 1),
        ("cg-", -0.0001, 1, 1),
        ("cg+", 0.0001, 1, 1),
        ("massa-", 0, 0.99, 1),
        ("massa+", 0, 1.01, 1),
        ("q-", 0, 1, 0.5),
        ("q+", 0, 1, 1.5),
        ("janela", 0, 1, 1),
    ]:
        p = propriedades.copy()
        p["xc"] += dx
        p["m"] *= fator
        p["I"] *= fator
        rows = linhas
        if teste == "janela":
            rows = [
                {
                    **r,
                    **{
                        k: float(r[k]) - float(r["drift_" + k])
                        for k in ("CL", "CD", "Cm")
                    },
                }
                for r in linhas
            ]
        pert = teste == "soltura"
        for grade in "mf":
            aero = curva(rows, grade, p, referencia, corda)
            rhs = taxas(aero, p, K, corda, *derivadas, damp)
            eq = equilibrio(aero, p, rhs, K)
            eqs.extend(
                dict(cenario=teste, id=p["id"], malha=grade, ordem=i, **d)
                for i, d in enumerate(eq)
            )
            for v in velocidades:
                base, ref = simular(rhs, v, dt=dt, altura=altura, atitude=atitude)
                for da, dq in [(0, 0)] + (
                    [(-1, 0), (1, 0), (0, -5), (0, 5)] if pert else []
                ):
                    a, s = (
                        simular(rhs, v, da, dq, dt, altura, atitude)
                        if da or dq
                        else (base, ref)
                    )
                    tm = min(0.5, ref.t[-1], s.t[-1])
                    delta = np.degrees(s.sol(tm)[4:] - ref.sol(tm)[4:])
                    voos.append(
                        dict(
                            cenario=teste,
                            id=p["id"],
                            malha=grade,
                            **a,
                            estavel=eq[0]["estavel"] if eq else 0,
                            t_comp=tm,
                            d_alfa=delta[0],
                            d_q=delta[1],
                            d_alcance=a["alcance"] - base["alcance"],
                        )
                    )

    return voos, eqs


def obter_polar(
    pasta,
    grades,
    *,
    referencia,
    area,
    corda,
    iteracoes=160,
    esquema="upwind",
    rho=1.225,
    nu=1.48e-5,
):
    """Calcula ou retoma só os nós necessários. A chave inclui malha, motor, imagem e condições."""
    import json
    from hashlib import sha256
    from pathlib import Path
    import subprocess
    from . import aeronave, fluidos
    from .campanha import executar

    pasta = Path(pasta)
    opcoes = dict(
        referencia=list(referencia),
        area=area,
        corda=corda,
        iteracoes=iteracoes,
        esquema=esquema,
        rho=rho,
        nu=nu,
    )
    imagem = subprocess.check_output(
        [
            "docker",
            "image",
            "inspect",
            "laboratorio3d-openfoam:bookworm",
            "--format",
            "{{.Id}}",
        ],
        text=True,
    ).strip()
    motor = [
        sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (aeronave, fluidos)
    ]

    def chave(g):
        h = sha256()
        for x in grades[g]:
            h.update(str((x.shape, x.dtype)).encode())
            h.update(x.tobytes())
        return h.hexdigest()

    hashes = {g: chave(g) for g in ("m", "f")}
    if hashes["m"] == hashes["f"]:
        raise ValueError("Forneça duas grades distintas")
    pontos = {f"{g}-{v}-{a}": [g, v, a, hashes[g]] for g, v, a in pontos_polar()}

    def resolver(condicao, args, local):
        g, v, a, _ = condicao
        r = aeronave.calcular(local / "caso", *grades[g], velocidade=v, alfa=a, **args)
        if r["imagem"] != imagem:
            raise ValueError("A imagem mudou durante a execução")
        return r["CD"]

    dados = executar(
        pasta, pontos, {"modelo": opcoes}, "modelo", [motor, imagem], resolver
    )
    linhas = []
    for nome, c in dados["cenarios"].items():
        r = c["casos"]["modelo"]
        if r["estado"] != "ok":
            raise ValueError(
                f"Nó {nome} incompleto. Consulte o resumo e retome na mesma pasta"
            )
        arq = pasta / r["id"] / r["pasta"] / "caso" / "coeficientes.json"
        linhas.append(dict(mesh=pontos[nome][0], **json.loads(arq.read_text())))
    return linhas
