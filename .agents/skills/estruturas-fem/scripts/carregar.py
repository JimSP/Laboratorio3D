"""Cargas em placa de controle engastada. Reutiliza a grade calculada da deposição."""

from pathlib import Path
import json
import numpy as np

from laboratorio3d.estrutura import paineis_por_espessura, distribuir, binario, cascas


def carregar(
    espessura,
    passo,
    material,
    *,
    pressao_MPa=0.0,
    momento_Nmm=None,
    largura_pega_mm=None,
    densidade=0.0,
    peso=False,
    historico=None,
):
    """Painel XY. Fixação em X mínimo, momento aplicado na faixa final da placa."""
    nos, paineis, esp = paineis_por_espessura(espessura, passo, "peca")
    apoios = {i: [1] * 6 for i, p in enumerate(nos) if p[0] == 0}
    if not apoios or (peso or historico is not None) and not densidade > 0:
        raise ValueError("Confira apoios e massa")
    if historico is not None and peso:
        raise ValueError("O pulso requer carga separada do peso estático")
    f, m = distribuir(
        nos,
        paineis,
        pressao_MPa=pressao_MPa,
        densidade_g_cm3=densidade,
        gravidade=(0, 0, -9.80665 if peso else 0),
    )
    if momento_Nmm is not None:
        if largura_pega_mm is None or not 0 < largura_pega_mm < esp.shape[1] * passo:
            raise ValueError("Delimite a região de aplicação")
        ids = [
            i
            for i, p in enumerate(nos)
            if p[0] >= esp.shape[1] * passo - largura_pega_mm
        ]
        for i, v in binario(nos, ids, momento_Nmm).items():
            f[i] += v
    pulso = None if historico is None else (*historico, m)
    r = cascas(nos, paineis, apoios, f, {"peca": material}, pulso=pulso)
    if pulso is None:
        r["max_mm"] = float(np.linalg.norm(r["deslocamentos_mm"], axis=1).max())
    return r


def controle(pasta, passo, *, pressao_MPa, torque_Nmm, pega_mm):
    """Pares independentes de carga de demonstração. O usuário não precisa manipular arquivos."""
    c = json.loads((Path(pasta) / f"controle-{passo}.json").read_text())
    return {
        nome: carregar(c["espessura_mm"], passo, (c["E_MPa"], c["nu"]), **carga)
        for nome, carga in [
            ("pressao", dict(pressao_MPa=pressao_MPa)),
            ("torcao", dict(momento_Nmm=[torque_Nmm, 0, 0], largura_pega_mm=pega_mm)),
        ]
    }
