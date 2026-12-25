"""Catálogo de operações e leitura de descobertas da campanha ativa."""
import argparse
import json
from pathlib import Path

from laboratorio3d.capacidades import BASE, OPERACOES
from laboratorio3d.comprovante import local


def executar():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chaves", nargs="*", help="Detalhar as operações indicadas.")
    parser.add_argument("--campanha", help="Pasta da campanha sob resultados/.")
    args = parser.parse_args()
    if args.campanha:
        if args.chaves:
            parser.error("Consulte o catálogo e a campanha em chamadas separadas.")
        nome = Path(args.campanha)
        if nome.is_absolute() or ".." in nome.parts:
            parser.error("Use o caminho relativo a resultados/.")
        pasta = Path("resultados") / nome
        try:
            resumo = json.loads(local(pasta/"resumo.json").read_text())
            dados = resumo.get("descobertas")
            if (pasta/"decisao.json").exists():
                decisao = json.loads(local(pasta/"decisao.json").read_text())
                if decisao.get("execucao") == resumo.get("execucao") and resumo.get("execucao"):
                    dados = decisao.get("descobertas", dados)
            if dados is None:
                parser.error("Confira a conclusão e a versão da campanha.")
            print(json.dumps(dados, ensure_ascii=False, indent=2))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        return
    if not args.chaves:
        for skill, uso in BASE.items():
            print("$"+skill, uso)
    for chave in args.chaves or OPERACOES:
        if chave not in OPERACOES:
            parser.error("Consulte as operações sem argumentos.")
        pergunta, skill, ops, acao = OPERACOES[chave]
        print(chave, "$"+skill, pergunta)
        if args.chaves:
            print(" ", acao)
            print(" ", ops)


if __name__ == "__main__":
    executar()
