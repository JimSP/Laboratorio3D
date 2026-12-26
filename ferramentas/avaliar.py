"""Lê o resultado da execução local do pytest. Nenhuma leitura de projetos."""
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
GRUPOS = [
    ("Instalação e isolamento","Ambiente local, criação de projetos, Git e Jujutsu. Serviços do sistema usam substitutos nos testes de instalação.",
     "isolamento tcl_para_opensees calculo_e_grafico mac_sem_docker mac_docker_fechado linux_servico entrada_codex versoes separacao primeiro_acesso fluxo_projeto"),
    ("Codex e organização","Descoberta pelo Codex, leitura local, hooks, permissões e retomada. O adaptador do GitHub usa respostas de controle.",
     "preparo acompanhamento consultas plugin_nativo retomada_e_revisao permissoes criacao_e_reuso sincronizacao criterios_e_dependencias paginacao_e_conta quadro_inteiro isolamento_do_espelho inicio_automatico continuidade_do_projeto abertura_no_codex catalogo_codex operacoes"),
    ("Conhecimento técnico","Consulta às fichas, artigos e documentação. A aplicação ao projeto requer relacionar a fonte ao caso.",
     "modulos_e_pdf referencias_no_projeto biblioteca_no_projeto guia_e_links"),
    ("CAD e interfaces","Sólidos, dimensões, relevo, propriedades das seções e falhas intencionais na posição de furos.",
     "geometria solido_com_furo cad_e_relevo biblioteca_formas caracterizacao_digital integridade_da_serie montagem"),
    ("Vistas e cenas","Mitsuba, visualização giratória e, na instalação com plugin, gravação e reabertura no Blender.",
     "vistas render blender"),
    ("Trajetórias e fatiamento","Fatiamento no Bambu Studio e controles de leitura de movimento, ancoragem e passagem em trajetórias sintéticas.",
     "geometria_e_fatiamento movimentos pontas ponte_espessa_e_separacao_vertical canais passagem_por_camada deposito_e_inercia"),
    ("Montagem e cores","Transformações e integridade do 3MF em arquivos de controle. A consulta de equipamento é exercitada sem dispositivo.",
     "kit montagem_e_purga kit_perfil_exportado purga_nao_altera_macros_desconhecidas inspecao_sem_dispositivo lote_completo_e_duplicado"),
    ("Materiais e estrutura","Tração XY e Z, cascas, reações e respostas calculadas. Não equivale a um ensaio de ruptura em bancada.",
     "tracao cascas_com_rotacao cargas_e_respostas distribuicao_da_secao barra_tridimensional bateria_exaustiva limite_refinado"),
    ("Fluidos e movimento","Cavidade real no OpenFOAM. Grade e retomada da polar usam um motor de controle. O caso tridimensional é conferido separadamente.",
     "openfoam grade_e_retomada secao decompor_arrasto_e_regime ordens_e_referencia metodos_compartilhados"),
    ("Campanhas","Reaproveitamento de resultados, restrições, empates, efeitos de parâmetros e procura de limites.",
     "retomada_real retomada_restricoes_e_empates efeitos limites_sem_extrapolar varredura_cruzada contrastes_locais fluxo_automatico quartetos grade_observada descoberta_local cruzamento_solidos pareamento_de_resolucoes"),
    ("Tempo e preço","Comparação de perfis e custos. Valores comerciais, taxas e respostas de serviços externos são exemplos de controle.",
     "comparar_e_precificar precificacao frete tarifas energia tarifas_renovacao_e_repasse"),
    ("Entrega ao usuário","Resumo, relatório visual e invalidação de entradas alteradas. A aparência da peça requer inspeção da imagem.",
     "resumo_legivel entrega"),
]


def gerar(xml, destino):
    grupos = {teste:titulo for titulo,_,testes in GRUPOS for teste in testes.split()}
    resultados = {titulo:[] for titulo,_,_ in GRUPOS}
    vistos = set()
    for caso in ET.parse(xml).iter("testcase"):
        nome = caso.get("name")
        chave = nome.split("[")[0].removeprefix("test_")
        vistos.add(chave)
        estado = "Falhou" if any(caso.find(t) is not None for t in ("error","failure")) else (
            "Omitido" if caso.find("skipped") is not None else "Passou")
        resultados.setdefault(grupos.get(chave,"A classificar"),[]).append((nome,estado))
    ausentes = grupos.keys()-vistos
    for nome in sorted(ausentes):
        resultados[grupos[nome]].append((nome,"Ausente"))
    totais = Counter(s for itens in resultados.values() for _,s in itens)
    html = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Verificação do laboratório</title>
<style>body{font:17px/1.55 system-ui;color:#143347;background:#f0f5f6;margin:5% auto;max-width:960px;padding:15px}
section{padding:16px 24px;background:white;border-left:5px solid #148572;margin:14px 0}
section.atencao{border-color:#b54b2e}h2{margin:0;font-size:19px}summary{cursor:pointer;font-weight:600}
li{overflow-wrap:anywhere}progress{width:100%;accent-color:#148572}</style>
<header>LABORATÓRIO 3D / VERIFICAÇÃO LOCAL</header><h1>O que funcionou nesta instalação</h1>"""
    html += datetime.now(timezone.utc).strftime("%d/%m/%Y às %H:%M UTC")
    html += "<p>"+" · ".join(f"{k} — {totais[k]}" for k in ("Passou","Falhou","Omitido","Ausente"))+"</p>"
    html += "<p>Cada linha indica o que o controle exercitou. Para decidir sobre uma peça, consulte o relatório específico da sua revisão.</p>"
    notas = {titulo:nota for titulo,nota,_ in GRUPOS}
    for titulo,itens in resultados.items():
        bons = sum(s=="Passou" for _,s in itens)
        css = "" if bons==len(itens) and titulo in notas else "atencao"
        html += f'<section class="{css}"><h2>{titulo}</h2><p>{notas.get(titulo,"Vincule estes controles ao fluxo correspondente.")}</p>'
        html += f'<progress value="{bons}" max="{len(itens)}"></progress><details><summary>{bons} de {len(itens)} controles passaram</summary><ul>'
        html += "".join(f"<li>{escape(s)} · {escape(nome)}</li>" for nome,s in itens)+"</ul></details></section>"
    destino.write_text(html+"</html>")
    print("Verificação por atividade em",destino)
    if ausentes or totais["Falhou"] or "A classificar" in resultados:
        raise SystemExit("Confira falhas, controles ausentes e itens sem atividade no relatório.")


if __name__=="__main__":
    gerar(Path(sys.argv[1]),ROOT/".cache/verificacao.html")
