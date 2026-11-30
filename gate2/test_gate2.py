"""Pruebas automatizadas del Gate 2 - Servicio RAG de cocina."""

import io
import logging
from langgraph.types import Command

from grafo_supervision_gate2 import crear_supervision
from servicio_rag_cocina import buscar_y_citar, crear_indice, crear_retriever, logger as servicio_logger

CORREO = "ana.perez@example.com"
PREGUNTA = f"Soy vegano, que puedo comer? Mi correo es {CORREO}"

_vectorstore = None
_retriever = None


def ejecutar_servicio(pregunta: str) -> tuple[str, list[str]]:
    """Ejecuta el servicio RAG y devuelve (respuesta, fuentes)."""
    global _vectorstore, _retriever
    if _retriever is None:
        _vectorstore = crear_indice()
        _retriever = crear_retriever(_vectorstore)
    resultado = buscar_y_citar(pregunta, _retriever)
    fuentes = [c["fuente"] for c in resultado["citas"]]
    return resultado["respuesta"], fuentes


def test_1_pipeline_sin_excepciones():
    respuesta, _ = ejecutar_servicio(PREGUNTA)
    assert respuesta.strip(), "el servicio devolvio una respuesta vacia"


def test_2_respuesta_cita_fuente():
    respuesta, fuentes = ejecutar_servicio(PREGUNTA)
    assert fuentes, "el servicio no devolvio ninguna fuente"
    assert any(f in respuesta for f in fuentes), "la respuesta no menciona su fuente"


def test_3_logs_sin_contenido_crudo(caplog):
    stream = io.StringIO()
    handler_temporal = logging.StreamHandler(stream)
    handler_temporal.setLevel(logging.DEBUG)
    servicio_logger.addHandler(handler_temporal)

    try:
        with caplog.at_level(logging.DEBUG):
            ejecutar_servicio(PREGUNTA)
    finally:
        servicio_logger.removeHandler(handler_temporal)

    texto_logs = stream.getvalue() + " " + " ".join(
        r.getMessage() + " " + str(r.__dict__) for r in caplog.records
    )
    assert CORREO not in texto_logs, "el correo aparece en los logs"
    assert PREGUNTA not in texto_logs, "la consulta completa aparece en los logs"


def test_4_supervision_pausa_y_reanuda():
    app_sup, entrada = crear_supervision()
    config = {"configurable": {"thread_id": "test-gate2-cocina"}}
    pausado = app_sup.invoke(entrada, config=config)
    assert "__interrupt__" in pausado, "el grafo no se detuvo en el punto de supervision"
    final = app_sup.invoke(Command(resume=True), config=config)
    assert "__interrupt__" not in final, "el grafo sigue pausado despues de reanudar"
    assert final["aprobado"] is True, "la decision no quedo registrada"