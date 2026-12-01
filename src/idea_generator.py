import json
from datetime import date
from pathlib import Path

DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]


def _load(canal_dir, name):
    ruta = canal_dir / name
    if not ruta.exists():
        return None
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def _siguiente(items, estado, clave):
    if not items:
        return None
    indices = estado.setdefault("ultimo_index", {})
    ultimo = indices.get(clave, -1)
    indice = (ultimo + 1) % len(items)
    indices[clave] = indice
    return items[indice]


def generar_idea(canal_dir, fecha=None):
    canal_dir = Path(canal_dir)
    fecha = fecha or date.today()

    canal = _load(canal_dir, "canal.json")
    calendario = _load(canal_dir, "calendario.json")
    dia = DIAS[fecha.weekday()]
    tema = calendario[dia]

    estado_path = canal_dir / "estado.json"
    estado = json.loads(estado_path.read_text(encoding="utf-8")) if estado_path.exists() else {}

    idea = {
        "fecha": fecha.isoformat(),
        "dia": dia,
        "tipo": canal["tipo"],
        "tema": tema["tema"],
        "tema_nombre": tema["nombre"],
    }

    if canal["tipo"] == "ofertas":
        ofertas = _load(canal_dir, "ofertas.json") or []
        idea["producto"] = _siguiente(ofertas, estado, "_global")
    elif canal["tipo"] == "datos":
        temas = _load(canal_dir, "temas.json") or []
        candidatos = [t for t in temas if t["categoria"] == tema["tema"]] or temas
        idea["dato"] = _siguiente(candidatos, estado, tema["tema"])

    estado_path.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")
    return idea


if __name__ == "__main__":
    import sys

    canal_dir = Path(__file__).resolve().parent.parent / "canales" / (sys.argv[1] if len(sys.argv) > 1 else "ciencia-tecnologia")
    print(json.dumps(generar_idea(canal_dir), ensure_ascii=False, indent=2))
