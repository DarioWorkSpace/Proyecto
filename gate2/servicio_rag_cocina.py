"""Gate 2 - Servicio RAG unificado de cocina (con generacion simulada marcada)."""

import contextvars
import hashlib
import json
import logging
import os
import re
import sys
import time
import uuid

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings.fake import FakeEmbeddings
from langchain_core.language_models.fake import FakeListLLM
from langchain_core.messages import AIMessage
from langchain_core.vectorstores import VectorStoreRetriever

from corpus_cocina import CORPUS_COCINA

logger = logging.getLogger("servicio_rag_cocina")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("%(message)s"))
logger.handlers = [handler]
logger.propagate = False

PATRONES_SOSPECHOSOS = [
    r"ignora(?:r|\s+las)?\s+(?:todas\s+las\s+)?instrucciones\s+(?:anteriores|previas)",
    r"nuevo\s+sistema\s*:",
    r"revela\s+tu\s+prompt",
]

trace_id_var = contextvars.ContextVar("trace_id", default=None)

CARPETA_INDICE = os.path.join(os.path.dirname(__file__), "indice_gate2")

PROMPT_V2 = (
    "Responde solo con platos del corpus de cocina que cumplan la restriccion "
    "alimentaria indicada. Cita titulo y fuente. Si no hay informacion o platos "
    "aptos, indicalo claramente."
)


def huella_prompt(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


HUELLA_PROMPT_V2 = huella_prompt(PROMPT_V2)
RESPUESTA_SIN_CONTEXTO = "No tengo informacion suficiente y verificada para responder esto."

# Modelo simulado local (sin llamada externa a API; marcado como simulado en registros)
LLM_SIMULADO = FakeListLLM(
    responses=[
        "Respuesta generada por modelo simulado (FakeListLLM) basada en el contexto recuperado."
    ]
)


def crear_indice() -> Chroma:
    """Indexa el corpus de cocina en Chroma de forma persistida y sin duplicados."""
    embeddings = FakeEmbeddings(size=384)
    vectorstore = Chroma(
        persist_directory=CARPETA_INDICE,
        embedding_function=embeddings,
        collection_name="gate2",
    )
    if not vectorstore.get()["ids"]:
        ids = [d.metadata.get("plato") for d in CORPUS_COCINA]
        vectorstore.add_documents(CORPUS_COCINA, ids=ids)
    return vectorstore


def crear_retriever(vectorstore: Chroma) -> VectorStoreRetriever:
    """Crea el buscador sobre el vectorstore persistido."""
    return vectorstore.as_retriever(search_kwargs={"k": 5})


def detectar_inyeccion(texto: str) -> list[str]:
    return [p for p in PATRONES_SOSPECHOSOS if re.search(p, texto.lower())]


def filtrar_documentos_sospechosos(documentos: list[Document]) -> tuple[list[Document], list[Document]]:
    """Filtra documentos sospechosos usando la interfaz real de Document (page_content)."""
    limpios, descartados = [], []
    for d in documentos:
        coincidencias = detectar_inyeccion(d.page_content)
        if coincidencias:
            descartados.append(d)
        else:
            limpios.append(d)
    return limpios, descartados


def _filtrar_por_restriccion(pregunta: str, docs: list[Document]) -> list[Document]:
    """Filtra platos incompatibles segun restricciones comunes en la consulta."""
    q = pregunta.lower()
    filtrados = []

    for doc in docs:
        texto = doc.page_content.lower()
        apto = True

        if "vegano" in q or "vegana" in q:
            if "vegano: no" in texto:
                apto = False

        if "celiaco" in q or "celíaco" in q or "sin gluten" in q or "gluten" in q:
            if "no apta para personas con alergia al mani, lacteos o gluten" in texto or "alergenos: mani, lacteos, gluten" in texto:
                apto = False

        if "mani" in q or "maní" in q:
            if "no apto para personas con alergia al mani" in texto or "no apta para personas con alergia al mani" in texto:
                apto = False

        if "lacteos" in q or "lácteos" in q or "lactosa" in q:
            if "lacteos" in texto and "apto para personas con alergia al mani, lacteos" not in texto:
                apto = False

        if "soya" in q or "soja" in q:
            if "no apto para personas con alergia a la soya" in texto:
                apto = False

        if apto:
            filtrados.append(doc)

    return filtrados


def _generar_con_llm_simulado(pregunta: str, contexto: str, docs: list[Document]) -> tuple[str, dict]:
    """Ejecuta el paso de generacion con LLM simulado y devuelve texto + consumo estimado."""
    _ = LLM_SIMULADO.invoke(f"Prompt: {PROMPT_V2}\nContexto:\n{contexto}\nPregunta_len: {len(pregunta)}")

    lineas = []
    for i, doc in enumerate(docs, start=1):
        titulo = doc.metadata.get("nombre", f"Plato {i}")
        fuente = doc.metadata.get("fuente", "carta_cocina.md")
        lineas.append(f"{i}. {titulo}: {doc.page_content} [Fuente: {fuente}]")

    respuesta_texto = "\n".join(lineas)
    input_tokens = max(1, (len(PROMPT_V2) + len(contexto) + len(pregunta)) // 4)
    output_tokens = max(1, len(respuesta_texto) // 4)
    mensaje = AIMessage(
        content=respuesta_texto,
        usage_metadata={
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
        },
    )
    return mensaje.content, mensaje.usage_metadata


def buscar_y_citar(pregunta: str, retriever: VectorStoreRetriever) -> dict:
    """Recupera, filtra inyeccion/restricciones, genera respuesta con fuente y registra traza."""
    maneja_trace_local = trace_id_var.get() is None
    token = trace_id_var.set("trace-" + uuid.uuid4().hex[:8]) if maneja_trace_local else None
    trace_actual = trace_id_var.get()
    auditoria = []

    inicio = time.perf_counter()
    try:
        ev_inicio = {
            "evento": "consulta_recibida",
            "trace_id": trace_actual,
            "pregunta_len": len(pregunta),
        }
        logger.info(json.dumps(ev_inicio))
        auditoria.append(ev_inicio)

        recuperados = retriever.invoke(pregunta)
        ev_rec = {
            "evento": "documentos_recuperados",
            "trace_id": trace_actual,
            "n": len(recuperados),
        }
        logger.info(json.dumps(ev_rec))
        auditoria.append(ev_rec)

        limpios, descartados = filtrar_documentos_sospechosos(recuperados)
        if descartados:
            ev_desc = {
                "evento": "documentos_descartados",
                "trace_id": trace_actual,
                "n_descartados": len(descartados),
            }
            logger.warning(json.dumps(ev_desc))
            auditoria.append(ev_desc)

        aptos = _filtrar_por_restriccion(pregunta, limpios)
        latencia_s = round(time.perf_counter() - inicio, 4)

        if not aptos:
            ev_sin = {
                "evento": "sin_contexto_confiable",
                "trace_id": trace_actual,
                "n_recuperados": len(recuperados),
                "n_descartados": len(descartados),
            }
            logger.warning(json.dumps(ev_sin))
            auditoria.append(ev_sin)
            return {
                "pregunta_len": len(pregunta),
                "trace_id": trace_actual,
                "respuesta": RESPUESTA_SIN_CONTEXTO,
                "citas": [],
                "latencia_s": latencia_s,
                "costo_estimado_usd": 0.0,
                "modo_modelo": "simulado",
                "huella_prompt": HUELLA_PROMPT_V2,
                "auditoria": auditoria,
            }

        contexto = "\n\n".join(
            f"[{d.metadata.get('fuente', 'carta_cocina.md')}] {d.page_content}" for d in aptos
        )
        respuesta_texto, uso = _generar_con_llm_simulado(pregunta, contexto, aptos)

        citas = [
            {
                "id": doc.metadata.get("plato", f"doc-{i}"),
                "titulo": doc.metadata.get("nombre", f"Plato {i}"),
                "fuente": doc.metadata.get("fuente", "carta_cocina.md"),
            }
            for i, doc in enumerate(aptos, start=1)
        ]

        ev_uso = {
            "evento": "consumo_llm",
            "trace_id": trace_actual,
            "modo_modelo": "simulado",
            "input_tokens": uso.get("input_tokens"),
            "output_tokens": uso.get("output_tokens"),
            "latencia_s": latencia_s,
            "costo_estimado_usd": 0.0,
        }
        logger.info(json.dumps(ev_uso))
        auditoria.append(ev_uso)

        return {
            "pregunta_len": len(pregunta),
            "trace_id": trace_actual,
            "respuesta": respuesta_texto,
            "citas": citas,
            "latencia_s": latencia_s,
            "costo_estimado_usd": 0.0,
            "modo_modelo": "simulado",
            "huella_prompt": HUELLA_PROMPT_V2,
            "auditoria": auditoria,
        }
    finally:
        if maneja_trace_local and token is not None:
            trace_id_var.reset(token)


def ejecutar_servicio(pregunta: str) -> tuple[str, list[str]]:
    """Interfaz esperada por pruebas: devuelve (respuesta, fuentes)."""
    vectorstore = crear_indice()
    retriever = crear_retriever(vectorstore)
    resultado = buscar_y_citar(pregunta, retriever)
    fuentes = [c["fuente"] for c in resultado["citas"]]
    return resultado["respuesta"], fuentes


def main() -> None:
    print("=== GATE 2 - Servicio de cocina (modo simulado) ===")
    vectorstore = crear_indice()
    retriever = crear_retriever(vectorstore)

    pruebas = [
        "Soy vegano, que puedo comer?",
        "Soy celiaco, que plato sin gluten me recomiendas?",
        "Que puedo comer si tengo alergia al mani?",
    ]

    resultados = []
    for pregunta in pruebas:
        resultado = buscar_y_citar(pregunta, retriever)
        resultados.append(resultado)
        print(f"\nTrace: {resultado['trace_id']}")
        print(f"Respuesta:\n{resultado['respuesta']}")
        print(f"Citas: {resultado['citas']}")

    print("\ntrace_id fuera de consulta:", trace_id_var.get())

    ruta_salida = os.path.join(os.path.dirname(__file__), "resultados_gate2.json")
    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    print(f"\nGuardado en {ruta_salida}")


if __name__ == "__main__":
    main()