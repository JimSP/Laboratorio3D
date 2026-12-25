"""Medição geométrica no trecho de impressão do G-code anotado do Bambu Studio."""
from collections import Counter
import math


def arco(campos, dx, dy):
    i, j, voltas = (campos.get(k, 0) for k in "IJP")
    raio = math.hypot(i, j)
    if not raio or "R" in campos or voltas < 0 or int(voltas) != voltas:
        raise ValueError("Arco sem centro I/J ou com formato não suportado.")
    if abs(math.hypot(dx-i, dy-j) - raio) > .05:
        raise ValueError("Raios incompatíveis no arco.")
    inicio = math.atan2(-j, -i)
    fim = math.atan2(dy-j, dx-i)
    angulo = (fim-inicio) % math.tau
    if not dx and not dy:
        angulo = math.tau
    return raio * (angulo + max(0, voltas-1)*math.tau)


def medir(linhas):
    pos = dict.fromkeys("XYZE", 0.)
    relativo = e_relativo = limpeza = ativo = False
    opcional = 0
    funcao = None
    medidas = Counter()
    extrusao = Counter()
    for linha in linhas:
        texto = linha.strip()
        if texto == "; SKIPPABLE_START":
            opcional += 1
            medidas["blocos_opcionais_ignorados"] += 1
            continue
        if texto == "; SKIPPABLE_END":
            opcional -= 1
            if opcional < 0:
                raise ValueError("Marcadores opcionais inconsistentes.")
            continue
        if opcional:
            continue
        if texto == "; CHANGE_LAYER":
            medidas["camadas"] += 1
        elif texto.startswith("; FEATURE:"):
            funcao = texto.split(":", 1)[1].strip()
            ativo = bool(medidas["camadas"] and funcao != "Custom")
        elif texto.startswith("; WIPE_"):
            limpeza = texto == "; WIPE_START"
        tokens = texto.partition(";")[0].split()
        if not tokens:
            continue
        cmd = tokens[0]
        if cmd in ("G90", "G91"):
            relativo = cmd == "G91"
        elif cmd in ("M82", "M83"):
            e_relativo = cmd == "M83"
        elif cmd in ("G0", "G1", "G2", "G3", "G92"):
            dados = {t[0]: float(t[1:]) for t in tokens[1:] if t[0] in "XYZEIJRP"}
            if cmd == "G92":
                pos.update({k: v for k, v in dados.items() if k in pos})
                continue
            delta = {}
            for k in pos:
                rel = e_relativo if k == "E" else relativo
                delta[k] = dados.get(k, 0) if rel else dados.get(k, pos[k])-pos[k]
                pos[k] += delta[k]
            if not ativo:
                continue
            x, y, z, e = (delta[k] for k in "XYZE")
            if cmd in ("G2", "G3"):
                # Espelhar Y transforma arco horário em anti-horário.
                if cmd == "G2":
                    y = -y
                    dados["J"] = -dados.get("J", 0)
                xy = arco(dados, x, y)
                medidas["arcos"] += 1
            else:
                xy = math.hypot(x, y)
            mm = math.hypot(xy, z)
            if limpeza:
                medidas["limpeza_mm"] += mm
            elif e > 0 and mm:
                medidas["extrusao_mm"] += mm
                extrusao[funcao] += mm
            else:
                medidas["deslocamento_mm"] += mm
            if e < 0:
                medidas["retracao_filamento_mm"] -= e
        elif ativo and cmd.startswith("G") and cmd not in ("G4", "G17", "G21"):
            raise ValueError(f"Comando fora do escopo da medição: {cmd}")
    if opcional:
        raise ValueError("Bloco opcional incompleto.")
    if not medidas["extrusao_mm"] or not medidas["camadas"]:
        raise ValueError("Sem camadas e extrusão identificáveis.")
    medidas.setdefault("deslocamento_mm", 0.)
    return dict(medidas, por_funcao_mm=dict(extrusao))
