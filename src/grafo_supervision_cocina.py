"""Bloque 32 - Paso 2: supervision humana para activar el prompt de cocina.

Usa SOLO los archivos _cocina. No toca los del profe.
Lee de docs/registro_prompts_cocina.json (Paso 1).
Guarda la version activa en docs/prompt_activo_cocina.json.
"""
import argparse
import json
from pathlib import Path
from uuid import uuid4

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command
from typing import TypedDict

BASE = Path(__file__).resolve().parents[1]
ARCHIVO_REGISTRO = BASE / "docs" / "registro_prompts_cocina.json"
ARCHIVO_ACTIVO = BASE / "docs" / "prompt_activo_cocina.json"

class EstadoDespliegue(TypedDict):
    huella_nueva: str
    huella_activa: str
    aprobado: bool

def cargar_registro():
    return json.loads(ARCHIVO_REGISTRO.read_text(encoding="utf-8"))

def obtener_activa():
    versiones = cargar_registro()
    if not ARCHIVO_ACTIVO.exists():
        return versiones[0]
    huella = json.loads(ARCHIVO_ACTIVO.read_text(encoding="utf-8"))["huella"]
    for v in versiones:
        if v["huella"] == huella:
            return v
    raise ValueError("La version activa no existe en el registro de cocina")

def supervisar(estado):
    decision = interrupt({
        "motivo": "Revisar diff y aprobar activacion del prompt de cocina",
        "huella_propuesta": estado["huella_nueva"],
        "huella_activa": estado["huella_activa"],
    })
    if type(decision) is not bool:
        raise ValueError("La decision debe ser True o False, nunca un texto")
    return {"aprobado": decision}

def aplicar(estado):
    return {"huella_activa": estado["huella_nueva"]} if estado["aprobado"] else {}

def crear_app():
    grafo = StateGraph(EstadoDespliegue)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    return grafo.compile(checkpointer=InMemorySaver())

def iniciar(app, anterior, nueva):
    config = {"configurable": {"thread_id": "cocina-" + uuid4().hex}}
    resultado = app.invoke(
        {"huella_nueva": nueva, "huella_activa": anterior, "aprobado": False},
        config=config,
    )
    if "__interrupt__" not in resultado or resultado["huella_activa"] != anterior:
        raise RuntimeError("No se verifico la pausa antes de activar")
    return config, resultado

def resolver(app, config, aprobar, huella_revisada):
    if type(aprobar) is not bool:
        raise ValueError("La decision debe ser True o False")
    snapshot = app.get_state(config)
    if not snapshot.next or not snapshot.interrupts:
        raise ValueError("No hay aprobacion pendiente")
    if snapshot.values["huella_nueva"] != huella_revisada:
        raise ValueError("La huella pendiente no coincide con la revisada")
    return app.invoke(Command(resume=aprobar), config=config)

def verificar():
    versiones = cargar_registro()
    anterior, nueva = versiones[0]["huella"], versiones[-1]["huella"]
    app = crear_app()
    for decision in (True, False):
        config, _ = iniciar(app, anterior, nueva)
        final = resolver(app, config, decision, nueva)
        assert final["huella_activa"] == (nueva if decision else anterior)
        print(f"OK decision={decision} -> activa={final['huella_activa']}")
    print("OK: pausa, aprobacion y rechazo verificados. No cambia la version activa.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verificar", action="store_true")
    args = parser.parse_args()

    if args.verificar:
        verificar()
        return

    activa = obtener_activa()
    ultima = cargar_registro()[-1]
    if activa["huella"] == ultima["huella"]:
        print("La ultima version ya esta activa. No hay cambio que aprobar.")
        return

    print("Vas a activar:")
    print(f"De: {activa['huella']} -> A: {ultima['huella']}")
    print("Nota V2:", ultima["nota"])

    app = crear_app()
    config, _ = iniciar(app, activa["huella"], ultima["huella"])
    print("PAUSADO:", app.get_state(config).interrupts[0].value)

    respuesta = input("Escribe aprobar o rechazar: ").strip().lower()
    while respuesta not in {"aprobar", "rechazar"}:
        respuesta = input("Escribe aprobar o rechazar: ").strip().lower()

    final = resolver(app, config, respuesta == "aprobar", ultima["huella"])
    if final["aprobado"]:
        ARCHIVO_ACTIVO.write_text(
            json.dumps({"huella": final["huella_activa"]}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print("Activado. Huella activa:", final["huella_activa"])
    else:
        print("Rechazado. Queda activa:", activa["huella"])
    print("Solo cambia el prompt local de cocina.")

if __name__ == "__main__":
    main()