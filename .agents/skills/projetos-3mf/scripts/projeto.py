"""Inspeciona parâmetros do 3MF e cria cópia ajustada somente a pedido."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile
import purga


def examinar(arquivo):
    with ZipFile(arquivo) as z:
        nomes = z.namelist()
        if len(nomes) > 30000 or len({n.casefold() for n in nomes}) != len(nomes):
            raise ValueError("Arquivo ambíguo ou grande demais.")
        if "3D/3dmodel.model" not in nomes:
            raise ValueError("Modelo 3MF ausente.")
        cfg = {}
        if purga.SETTINGS in nomes:
            if z.getinfo(purga.SETTINGS).file_size > 32*1024**2:
                raise ValueError("Configuração grande demais.")
            cfg = json.loads(z.read(purga.SETTINGS).decode("utf-8-sig"), object_pairs_hook=purga.unique)
        fatiado = any(n.lower().endswith((".gcode", ".bgcode")) for n in nomes)
        assinado = any(n.lower().startswith("_xmlsignatures/") for n in nomes)
        campos = ("printer_model", "printer_settings_id", "nozzle_diameter", "print_settings_id",
                  "filament_type", "filament_colour", "filament_settings_id", "flush_volumes_matrix",
                  "flush_multiplier", "flush_multiplier_fast", "enable_prime_tower")
        return dict(fatiado=fatiado, assinado=assinado,
                    placas=sorted(n for n in nomes if re.fullmatch(r"Metadata/plate_\d+\.json", n)),
                    parametros={k:cfg[k] for k in campos if k in cfg})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("origem", type=Path)
    p.add_argument("--purga-50", type=Path, metavar="COPIA")
    args = p.parse_args()
    raiz = Path.cwd()
    origem = args.origem.resolve()
    if not origem.is_relative_to(raiz) or origem.suffix.lower() != ".3mf":
        p.error("Indique um 3MF local do projeto.")
    resumo = examinar(origem)
    if args.purga_50:
        destino = args.purga_50.resolve()
        if (not destino.is_relative_to(raiz/"resultados") or destino.suffix.lower() != ".3mf"
                or destino.exists() or args.purga_50.is_symlink()):
            p.error("Indique um novo arquivo .3mf em resultados/.")
        cfg = resumo["parametros"]
        tipos = cfg.get("filament_type")
        if (resumo["fatiado"] or resumo["assinado"] or not isinstance(tipos, list)
                or not 2 <= len(tipos) <= 4 or set(tipos) != {"PLA"}
                or any(len(cfg[k]) != len(tipos) for k in ("filament_colour", "filament_settings_id") if k in cfg)):
            p.error("Purga 50 requer projeto editável sem assinatura com dois a quatro PLAs identificados.")
        destino.parent.mkdir(parents=True, exist_ok=True)
        purga.convert(origem, destino)
        resumo["copia"] = examinar(destino)
    print(json.dumps(resumo, ensure_ascii=False))


if __name__ == "__main__":
    main()
