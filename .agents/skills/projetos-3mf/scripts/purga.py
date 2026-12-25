"""Operação local do Purga 50 sobre um projeto editável. Sem acesso à rede."""
import copy
import hashlib
import json
import shutil
import stat
from zipfile import ZipFile

SETTINGS = "Metadata/project_settings.config"
MAX_CONTENT = 3 * 1024**3


class Invalid(ValueError):
    pass


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise Invalid("O projeto contém parâmetros duplicados.")
    return result


A2L_BASE = "Bambu Lab A2L 0.4 nozzle"
A2L_PROFILE = A2L_BASE + " - Purga 50 PLA"
# Modelo de troca 26/05/2026 do Studio 02.09.02.65. Não editar macros de
# terceiros ou versões futuras sem validar as variáveis e o fatiamento.
A2L_SHA = "3dc9248c471cd1408f8863ee9f9e643940ea74fddc0f7cc33ae05f8592bf4496"


def a2l_change(code):
    if not isinstance(code, str) or hashlib.sha256(code.encode()).hexdigest() != A2L_SHA:
        return None
    # A2L com um bico. O parser do Studio devolve o primeiro elemento para
    # índices fora do vetor. filament_self_index é [1,2,...,n] neste perfil.
    width = "(filament_self_index[3]==4 ? 4 : (filament_self_index[2]==3 ? 3 : 2))"
    pair = f"flush_volumes_matrix[current_filament_id*{width}+next_filament_id]"
    # Só para o piso de 100 mm³, troca PLA/PLA com matriz 50 e sem
    # multiplicadores. Manter a preparação da torre, a retração e os tempos.
    gate = (
        "enable_prime_tower && flush_length>41.5751 && flush_length<41.5753"
        " && filament_diameter[next_filament_id]==1.75 && nozzle_diameter[0]==0.4"
        " && filament_type[current_filament_id]==\"PLA\" && filament_type[next_filament_id]==\"PLA\""
        " && long_retraction_when_cut && retraction_distance_when_cut==18"
        " && flush_multiplier[0]==1 && flush_multiplier_fast[0]==1"
        " && filament_self_index[1]==2 && filament_self_index[4]==1"
        " && current_filament_id!=next_filament_id && " + pair + "==50"
    )
    # Mantém sincronizados o comprimento enviado à A2L (A0 e A1)
    # e a estimativa de consumo do Studio (VFLUSH). 1,75 mm × 20,7876 mm.
    check = "{if " + gate + "}"
    new_lines = []
    for line in code.splitlines(keepends=True):
        if line.startswith("M620.10 A") and "L[flush_length]" in line and "F74.8347" not in line:
            line = line.replace("L[flush_length]", "L" + check + "{flush_length/2}{else}[flush_length]{endif}")
        new_lines.append(line)
    vflush = (check + "\n;VG1 E{flush_length/2} F{min(old_filament_e_feedrate,new_filament_e_feedrate)}"
              "\n{elsif flush_length>41.5}")
    return "".join(new_lines).replace("{if flush_length>41.5}", vflush)


def a2l_overrides(cfg, n):
    if (not 2 <= n <= 4 or cfg.get("printer_settings_id") != A2L_BASE
            or cfg.get("printer_model") != "Bambu Lab A2L"
            or cfg.get("nozzle_diameter") != ["0.4"]
            or cfg.get("filament_type") != ["PLA"] * n):
        return {}
    code = a2l_change(cfg.get("change_filament_gcode"))
    if not code:
        return {}
    values = {}
    for key in ("different_settings_to_system", "inherits_group"):
        group = cfg.get(key, [""] * (n+2))
        if not isinstance(group, list) or len(group) != n+2 or not isinstance(group[-1], str):
            return {}
        values[key] = group.copy()
    if values["inherits_group"][-1] not in ("", A2L_BASE):
        return {}
    values["inherits_group"][-1] = A2L_BASE
    keys = values["different_settings_to_system"]
    if "change_filament_gcode" not in keys[-1].split(";"):
        keys[-1] = (keys[-1] + ";change_filament_gcode").lstrip(";")
    values.update(printer_settings_id=A2L_PROFILE, change_filament_gcode=code)
    return values


def adjust(raw):
    # Substituição por intervalos do JSON original, sem reformatar outros campos.
    text = raw.decode("utf-8-sig")
    cfg = json.loads(text, object_pairs_hook=unique)
    if not isinstance(cfg, dict):
        raise Invalid("Configuração inválida.")
    colors = cfg.get("filament_colour") or cfg.get("filament_settings_id") or cfg.get("filament_type")
    if not isinstance(colors, list) or not 1 <= len(colors) <= 256:
        raise Invalid("Não foi possível identificar os filamentos do projeto.")
    n = len(colors)
    nozzles = cfg.get("nozzle_diameter", ["0.4"])
    count = len(nozzles) if isinstance(nozzles, list) else 1
    if not 1 <= count <= 16:
        raise Invalid("Quantidade de bicos incompatível.")
    values = {"flush_volumes_matrix": ["0" if i == j else "50" for i in range(n) for j in range(n)] * count,
              "flush_volumes_vector": ["25", "25"] * n}
    for k in ("flush_multiplier", "flush_multiplier_fast"):
        prev = cfg.get(k)
        values[k] = ["1"] * count if isinstance(prev, list) or prev is None or count > 1 else ("1" if isinstance(prev,str) else 1)
    values.update(a2l_overrides(cfg, n))
    dec = json.JSONDecoder()
    pos = text.index("{") + 1
    edits = []
    for key in cfg:
        pos = text.index('"', pos)
        name, end = dec.raw_decode(text, pos)
        if name != key:
            raise Invalid("Ordem dos parâmetros inválida.")
        start = text.index(":", end) + 1
        while text[start].isspace():
            start += 1
        _, pos = dec.raw_decode(text, start)
        if key in values and cfg[key] != values[key]:
            edits.append((start, pos, json.dumps(values[key], separators=(',', ':'))))
    missing = {k:v for k,v in values.items() if k not in cfg}
    if missing:
        edits.append((pos, pos, ',' + json.dumps(missing)[1:-1]))
    for start, end, repl in reversed(edits):
        text = text[:start] + repl + text[end:]
    if json.loads(text, object_pairs_hook=unique) != {**cfg, **values}:
        raise Invalid("A validação dos parâmetros falhou.")
    return (b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'') + text.encode()


def convert(src, dst):
    with ZipFile(src) as z:
        names = z.namelist()
        if len(names) > 30000 or len(set(k.casefold() for k in names)) != len(names):
            raise Invalid("Estrutura 3MF ambígua.")
        if any(k.lower().endswith(('.gcode', '.bgcode')) or k.lower().startswith('_xmlsignatures/') for k in names):
            raise Invalid("Projeto já fatiado ou assinado. Use uma versão editável sem trajetórias prontas.")
        if not {"[Content_Types].xml","3D/3dmodel.model", SETTINGS}.issubset(names):
            raise Invalid("O arquivo não contém um projeto editável do Bambu Studio.")
        if z.getinfo(SETTINGS).file_size > 32*1024**2 or sum(f.file_size for f in z.infolist()) > MAX_CONTENT:
            raise Invalid("Projeto grande demais para a conversão local.")
        for f in z.infolist():
            name = f.filename.replace('\\','/')
            if name.startswith('/') or '..' in name.split('/') or stat.S_ISLNK(f.external_attr >> 16) or f.flag_bits & 1:
                raise Invalid("Estrutura de arquivo incompatível.")
        patch = adjust(z.read(SETTINGS))
        with ZipFile(dst, "x") as out:
            out.comment = z.comment
            for entry in z.infolist():
                info = copy.copy(entry)
                if entry.filename == SETTINGS:
                    out.writestr(info,patch)
                else:
                    with z.open(entry) as r, out.open(info,'w') as w:
                        shutil.copyfileobj(r,w,1024**2)
        with ZipFile(dst) as out:
            if (names != out.namelist() or out.read(SETTINGS) != patch or
                any(z.getinfo(k).CRC != out.getinfo(k).CRC for k in names if k != SETTINGS)):
                raise Invalid("A cópia não passou na validação.")
