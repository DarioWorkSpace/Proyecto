"""Punto de supervision humana Gate 2 - Servicio de cocina - Bloque 32."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

class EstadoDespliegue(TypedDict):
    huella_nueva: str
    aprobado: bool

def supervisar(estado: EstadoDespliegue):
    decision = interrupt({
        "motivo": "aprobar nueva version del prompt del servicio de cocina antes de usarlo con clientes reales",
        "huella_propuesta": estado["huella_nueva"],
        "servicio": "servicio_rag_cocina",
        "riesgo": "un cambio de prompt podria cambiar que platos recomienda para veganos / celiacos"
    })
    return {"aprobado": decision}

def aplicar(estado: EstadoDespliegue):
    print("prompt cocina", estado["huella_nueva"],
          "activado" if estado["aprobado"] else "rechazado, se mantiene el prompt anterior de cocina")
    return {}

def crear_supervision():
    grafo = StateGraph(EstadoDespliegue)
    grafo.add_node("supervisar", supervisar)
    grafo.add_node("aplicar", aplicar)
    grafo.add_edge(START, "supervisar")
    grafo.add_edge("supervisar", "aplicar")
    grafo.add_edge("aplicar", END)
    app = grafo.compile(checkpointer=InMemorySaver())
    entrada = {"huella_nueva": "prompt-cocina-v2-abc123", "aprobado": False}
    return app, entrada

if __name__ == "__main__":
    app, entrada = crear_supervision()
    config = {"configurable": {"thread_id": "gate2-cocina-despliegue-1"}}
    pausado = app.invoke(entrada, config=config)
    print("pausado:", "__interrupt__" in pausado)
    print("pendiente:", pausado["__interrupt__"][0].value)
    final = app.invoke(Command(resume=True), config=config)
    print("estado final:", final)
    print("Proceso terminado sin errores.")