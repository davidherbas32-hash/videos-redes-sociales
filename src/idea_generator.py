import json
from datetime import date
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]


def _load(name):
    with open(CONFIG_DIR / name, encoding="utf-8") as f:
        return json.load(f)


def _siguiente_producto(ofertas, estado):
    if not ofertas:
        return None
    ultimo = estado.get("ultimo_producto_index", -1)
    indice = (ultimo + 1) % len(ofertas)
    estado["ultimo_producto_index"] = indice
    return ofertas[indice]


def generar_idea(fecha=None):
    fecha = fecha or date.today()
    calendario = _load("calendario.json")
    ofertas = _load("ofertas.json")

    estado_path = CONFIG_DIR / "estado.json"
    estado = json.loads(estado_path.read_text(encoding="utf-8")) if estado_path.exists() else {}

    dia = DIAS[fecha.weekday()]
    tema = calendario[dia]
    producto = _siguiente_producto(ofertas, estado)

    estado_path.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "fecha": fecha.isoformat(),
        "dia": dia,
        "tema": tema["tema"],
        "tema_nombre": tema["nombre"],
        "producto": producto,
    }


if __name__ == "__main__":
    print(json.dumps(generar_idea(), ensure_ascii=False, indent=2))
