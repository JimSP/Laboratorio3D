"""Registro local durável por projeto e sincronização pela CLI gh."""
import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quadro

LAB = Path(__file__).resolve().parents[4]
CHAVE = re.compile("[a-z0-9]+(?:-[a-z0-9]+)*")
ARQUIVO = Path("resultados/gestao/estado.json")


def texto(valor):
    s = " ".join(valor.split())
    if not s or len(s) > 500 or "<!--" in s:
        raise ValueError("Use um resumo de uma linha com até 500 caracteres.")
    return s


PADRAO = ARQUIVO.with_name("novos-projetos.json")


def gravar(d, destino=ARQUIVO):
    with NamedTemporaryFile(dir=destino.parent, mode="w", encoding="utf8", delete=False) as arq:
        json.dump(d, arq, ensure_ascii=False, indent=2)
        arq.flush()
        os.fsync(arq.fileno())
    os.replace(arq.name, destino)


def prova(valor):
    u = urlsplit(valor)
    if u.scheme == "https" and u.hostname and not u.username and not u.password and u.path.strip("/"):
        return {"link": valor}
    p = Path(valor)
    if (p.is_absolute() or ".." in p.parts or p.resolve() != Path.cwd()/p
            or not p.is_file() or not p.stat().st_size or p.is_relative_to(ARQUIVO.parent)):
        raise ValueError("Vincule arquivo local existente no escopo ou URL HTTPS do resultado.")
    with p.open("rb") as f:
        return {"arquivo": str(p), "sha256": hashlib.file_digest(f, "sha256").hexdigest()}


def valida(t):
    ev = t.get("prova", {})
    try:
        return prova(ev.get("arquivo") or ev.get("link", "")) == ev
    except (ValueError, OSError):
        return False


def revisar(d):
    itens = d["itens"]
    faltam = []
    for chave, t in itens.items():
        if t.get("externa"):
            if t["estado"] not in ("arquivada", "concluida"):
                faltam.append(chave+" ("+t["estado"]+" no quadro)")
            continue
        if t["estado"] == "concluida":
            if not valida(t):
                faltam.append(chave+" (evidência ausente ou alterada)")
            if any(itens[x]["estado"] != "concluida" for x in t["depende"]):
                faltam.append(chave+" (dependência reaberta)")
        elif t["estado"] != "depois":
            faltam.append(chave+" ("+t["estado"]+")")
    if not any(t["estado"] != "arquivada" for t in itens.values()):
        faltam.append("plano vazio")
    if d.get("quadro") and d.get("pausado"):
        faltam.append("sincronização pausada • última leitura local")
    if d.get("quadro") and any(t["pendente"] for t in itens.values()):
        faltam.append("sincronização")
    if d.get("aviso"):
        faltam.append(d["aviso"])
    if Path.cwd().parent == LAB/"projetos":
        import runpy
        controle = runpy.run_path(str(LAB/"src/laboratorio3d/comprovante.py"))
        if controle["modelos"]() or Path("resultados/entrega").exists():
            erro = controle["verificar"](final=True)
            if erro:
                faltam.append(erro)
    return faltam


def alterar(d, a):
    itens = d["itens"]
    k = a.id
    if not CHAVE.fullmatch(k) or len(k) > 64:
        raise ValueError("Identificador curto em letras minúsculas, números e hífens.")
    if a.acao == "vincular":
        t = itens.get(k)
        if not t or not t.get("externa") or not t.get("vinculavel") or d.get("pausado"):
            raise ValueError("Vincule um rascunho aberto, visível e sem outro responsável local.")
        if t["estado"]=="ativa" and any(not x.get("externa") and x["estado"]=="ativa" for x in itens.values()):
            raise ValueError("Registre a pausa na tarefa ativa antes de vincular outra em andamento.")
        t.update(criterio=a.criterio, vinculando=True)
        del t["externa"], t["vinculavel"]
        estado = t["estado"]
        nota = "Cartão existente vinculado pelo identificador do Projects."
    elif itens.get(k,{}).get("externa"):
        raise ValueError("Cartão espelhado. Para gerir um rascunho próprio use vincular.")
    elif a.acao == "replanejar":
        t = itens.get(k)
        if not t or t["estado"] not in ("fila","bloqueada","depois"):
            raise ValueError("Replaneje uma tarefa na fila ou bloqueada.")
        anteriores = list(itens)[:list(itens).index(k)]
        if any(dep not in anteriores or itens[dep].get("externa") for dep in a.depende):
            raise ValueError("Use dependências anteriores à tarefa.")
        nota = a.nota + " · dependências anteriores: " + ", ".join(t["depende"])
        t["depende"] = a.depende
        estado = "fila"
    elif a.acao == "registrar":
        if k.startswith("gh-") and k[3:].isdigit() and k not in itens:
            raise ValueError("Prefixo reservado para os identificadores do quadro.")
        if k in itens:
            if any(itens[k][n] != getattr(a, n) for n in ("titulo", "criterio", "depende")):
                raise ValueError("Identificador ocupado. Retome o cartão registrado.")
            return
        if any(dep not in itens or itens[dep].get("externa") for dep in a.depende):
            raise ValueError("Registre primeiro as dependências.")
        t = itens[k] = dict(titulo=a.titulo, criterio=a.criterio, depende=a.depende, historico=[])
        estado = "depois" if a.depois else "fila"
        nota = a.proxima
    else:
        if k not in itens:
            raise ValueError("Tarefa ausente no projeto.")
        t = itens[k]
        if t.get("vinculando"):
            raise ValueError("Confirme o vínculo no GitHub antes de avançar.")
        if t["estado"] == "concluida" and a.acao != "reabrir":
            raise ValueError("Use reabrir com motivo para revisar uma conclusão.")
        estado = {"avancar":"ativa", "bloquear":"bloqueada", "adiar":"depois",
                  "reabrir":"fila", "concluir":"concluida", "pausar":"fila"}[a.acao]
        nota = a.nota
        if estado in ("ativa", "concluida"):
            if any(itens[x]["estado"] != "concluida" or not valida(itens[x]) for x in t["depende"]):
                raise ValueError("Conclua ou recupere a evidência das dependências.")
            if any(j != k and not v.get("externa") and v["estado"] == "ativa" for j, v in itens.items()):
                raise ValueError("Conclua ou pause a tarefa ativa com o ponto de retomada.")
        if estado == "concluida":
            if t["estado"] != "ativa":
                raise ValueError("Registre o andamento antes da conclusão.")
            t["prova"] = prova(a.evidencia)
            nota += " · " + t["prova"].get("link", "arquivo local SHA-256 " + t["prova"].get("sha256",""))
        elif a.acao == "reabrir":
            t.pop("prova", None)
    data = datetime.now(timezone.utc).isoformat(timespec="seconds")
    t.update(estado=estado, proxima=getattr(a, "proxima", "Conferido"), pendente=True)
    t["historico"].append(f"{data} · {estado} · {nota}")
    d["revisar"] = True


def argumentos():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="acao", required=True)
    sub.add_parser("acesso")
    c = sub.add_parser("conectar", help="Autoriza a sincronização de resumos deste escopo")
    c.add_argument("--numero", type=int)
    c.add_argument("--repositorio", help="Nome do repositório próprio para vínculo")
    c.add_argument("--novos-projetos", action="store_true",
                   help="Na raiz, autorizar o quadro privado para novos projetos desta instalação.")
    sub.add_parser("desativar-padrao",help="Preservar vínculos atuais e usar modo local nos próximos projetos.")
    inicio = sub.add_parser("iniciar",help="Preparar a gestão e retomar a entrega pelo mesmo identificador.")
    inicio.add_argument("--novo",action="store_true",help="Herdar o quadro autorizado na criação da pasta.")
    inicio.add_argument("--objetivo", type=texto)
    inicio.add_argument("--criterio", type=texto)
    inicio.add_argument("--proxima", type=texto, default="Conferir referências, condições de uso e primeira comparação.")
    sub.add_parser("retomar")
    sub.add_parser("revisar").add_argument("--final", action="store_true")
    sub.add_parser("sincronizar")
    sub.add_parser("local")
    sub.add_parser("resumo")
    vinculo = sub.add_parser("vincular", help="Assumir rascunho próprio existente sem criar outro.")
    vinculo.add_argument("id")
    vinculo.add_argument("--criterio", required=True, type=texto)
    vinculo.add_argument("--proxima", required=True, type=texto)
    plano = sub.add_parser("replanejar")
    plano.add_argument("id")
    plano.add_argument("nota", type=texto)
    plano.add_argument("--depende", nargs="*", default=[])
    plano.add_argument("--proxima", required=True, type=texto)
    for acao in ("registrar", "avancar", "concluir", "bloquear", "adiar", "pausar", "reabrir"):
        arg = sub.add_parser(acao)
        arg.add_argument("id")
        if acao == "registrar":
            arg.add_argument("titulo", type=texto)
            arg.add_argument("--criterio", type=texto, required=True)
            arg.add_argument("--depende", nargs="+", default=[])
            arg.add_argument("--depois", action="store_true")
        else:
            arg.add_argument("nota", type=texto)
        if acao == "concluir":
            arg.add_argument("--evidencia", type=texto, required=True)
        else:
            arg.add_argument("--proxima", type=texto, required=True)
    return p.parse_args()


def iniciar(d, a):
    if Path.cwd() == LAB:
        raise ValueError("Inicie a entrega na pasta da peça.")
    if bool(a.objetivo) != bool(a.criterio):
        raise ValueError("Informe objetivo e critério juntos.")
    if a.novo and not ARQUIVO.exists():
        padrao = LAB/PADRAO
        if padrao.resolve() != padrao:
            raise ValueError("Confira o vínculo de gestão da instalação.")
        if padrao.is_file():
            d["quadro"] = json.loads(padrao.read_text())
    if a.objetivo and not d["itens"]:
        alterar(d, argparse.Namespace(acao="registrar", id="entrega", titulo=a.objetivo,
                criterio=a.criterio, depende=[], depois=False, proxima=a.proxima))
        alterar(d, argparse.Namespace(acao="avancar", id="entrega", nota="Projeto preparado",
                                     proxima=a.proxima))
    elif a.objetivo:
        print("Registro existente preservado. Retome a prioridade pelo identificador abaixo.")
    gravar(d)


def executar(a):
    if a.acao == "acesso":
        print("Conta autenticada", quadro.conta()["login"], "· confirme a escrita no quadro ao conectar.")
        return 0
    if Path.cwd() != LAB and not (Path.cwd().parent == LAB/"projetos"
            and (Path.cwd()/"python-lab").resolve() == LAB/"ferramentas/python-lab"):
        raise ValueError("Abra a raiz do laboratório ou o projeto ativo.")
    pasta = ARQUIVO.parent
    if ARQUIVO.resolve() != Path.cwd()/ARQUIVO:
        raise ValueError("Use um registro local sem vínculos.")
    pasta.mkdir(parents=True, exist_ok=True)
    with os.fdopen(os.open(pasta/"trava", os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW, 0o600), "w") as trava:
        fcntl.flock(trava, fcntl.LOCK_EX)
        if ARQUIVO.exists():
            d = json.loads(ARQUIVO.read_text())
        else:
            d = dict(escopo="infraestrutura" if Path.cwd() == LAB else "peca-"+uuid4().hex, itens={})
        if (getattr(a,"novos_projetos",False) or a.acao=="desativar-padrao") and Path.cwd()!=LAB:
            raise ValueError("Configure os novos projetos na raiz do laboratório.")
        if a.acao=="desativar-padrao":
            PADRAO.unlink(missing_ok=True)
            print("Novos projetos começam locais. Vínculos existentes preservados.")
            return 0
        if a.acao=="iniciar":
            iniciar(d,a)
        if hasattr(a, "id"):
            alterar(d, a)
            gravar(d)
        if a.acao == "local":
            d.pop("aviso", None)
            d["pausado"] = True
        try:
            if a.acao == "conectar":
                if d.get("quadro"):
                    if a.numero and a.numero != d["quadro"]["numero"]:
                        raise ValueError("O projeto já possui um vínculo com outro quadro.")
                else:
                    d["quadro"] = quadro.preparar(a.numero, a.repositorio)
                d["pausado"] = False
                gravar(d)
            if a.acao == "sincronizar" and (not d.get("quadro") or d.get("pausado")):
                raise ValueError("Conecte este escopo antes de sincronizar.")
            if d.get("quadro") and not d.get("pausado") and a.acao != "resumo":
                quadro.conciliar(d["quadro"], d["escopo"], d["itens"], lambda: gravar(d))
                if getattr(a,"novos_projetos",False):
                    gravar(d["quadro"], PADRAO)
                    print("Quadro privado autorizado para novos projetos nesta instalação.")
                d.pop("aviso", None)
        except (quadro.Pendencia, json.JSONDecodeError) as exc:
            d["aviso"] = str(exc)
        faltam = revisar(d)
        if a.acao == "revisar":
            d["revisar"] = False
        if a.acao != "resumo":
            gravar(d)
        online = d.get("quadro") and not d.get("pausado")
        if online and d.get("aviso"):
            print("Atualização pendente. Registro salvo na pasta do projeto.")
        print(d["quadro"]["url"] if online else "Modo local")
        if d.get("quadro"):
            itens = list(d["itens"].values())
            if a.acao == "resumo":
                print("Resumo local da última leitura. Use retomar para atualizar.")
            print("Registro:", len(itens), "itens,", sum(bool(t.get("externa")) for t in itens),
                  "acompanhados diretamente pelo quadro.")
        for chave, item in d["itens"].items():
            if a.acao != "revisar" and item["estado"] in ("concluida","arquivada") and chave != getattr(a, "id", None):
                continue
            print(chave, item["estado"], item["titulo"], "·", item["proxima"], item.get("url",""))
            if (a.acao in ("retomar","iniciar") and item["estado"]=="ativa"
                    and not item.get("externa")):
                print("Critério ·",item["criterio"])
                if item["historico"]:
                    print("Último registro ·",item["historico"][-1])
        if faltam:
            print("Pendências:", " · ".join(faltam))
        else:
            print("Critérios registrados atendidos." if not (a.acao=="resumo" and online)
                  else "Nenhuma pendência no último registro local.")
        if d.get("aviso"):
            return 2
        return int(bool(getattr(a, "final", False) and faltam))


if __name__ == "__main__":
    try:
        sys.exit(executar(argumentos()))
    except (quadro.Pendencia, ValueError, OSError) as erro:
        sys.exit(str(erro))
