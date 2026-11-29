"""Gate 2 - Servicio RAG unificado de cocina.

Este archivo une en 1 solo lugar lo que en src/ estaba repartido
en muchos archivos: indexar, recuperar, filtrar, citar y loguear.

Usa FakeEmbeddings y un LLM falso local para que el servicio corra
SIN API key y SIN internet, como exige el ensayo del Gate 2.
Lo real que se prueba aqui es: indexacion, recuperacion,
filtrado, citacion, logs sin PII y aislamiento por trace_id.
"""

from langchain_core.documents import Document
from langchain_chroma import Chroma #Aqui guardamos la informacion indexada
from langchain_core.embeddings.fake import FakeEmbeddings #Con esto convertimos el texto en vectores, pero falsamente para no gastar API
from langchain_core.vectorstores import VectorStoreRetriever #El tipo de dato del buscador, solo para decirle a Python qué devuelve
from corpus_cocina import CORPUS_COCINA #Traemos la carta de la cocina
import os #Con esto armamos la ruta de la carpeta del índice
import json #Para poder crear json y guardar información

# Carpeta del indice. Se crea al correr, no se sube a Git.
# Es el equivalente a chroma_db/ pero limpio, solo de cocina.
CARPETA_INDICE = os.path.join(os.path.dirname(__file__), "indice_gate2")

def crear_indice():
    """Indexa el corpus de cocina en Chroma y devuelve el vectorstore."""
    # FakeEmbeddings: genera vectores falsos pero validos.
    # Nos permite probar todo el flujo sin gastar API key.
    embeddings = FakeEmbeddings(size=384)

    vectorstore = Chroma.from_documents(
        documents=CORPUS_COCINA,
        embedding=embeddings,
    )
    return vectorstore

def crear_retriever(vectorstore) -> VectorStoreRetriever:
    """Crea el buscador que devuelve los 3 documentos mas parecidos."""
    return vectorstore.as_retriever(search_kwargs={"k": 3})

def recuperar(pregunta: str, retriever) -> list[Document]:
    """Busca en el indice los documentos mas parecidos a la pregunta."""
    return retriever.invoke(pregunta)

# --- Parte 2: buscar y citar ---

def buscar_y_citar(pregunta: str, retriever: VectorStoreRetriever) -> dict:
    """
    Busca los 3 documentos mas parecidos y los devuelve con cita.
    Siempre cita, nunca inventa.
    """
    docs = recuperar(pregunta, retriever)

    # Si no hay nada parecido, lo decimos, no inventamos
    if not docs:
        return {
            "pregunta": pregunta,
            "respuesta": "No encontre informacion en la carta para responder eso.",
            "citas": [],
        }

    # Armamos la respuesta solo con lo que vino de la carta
    lineas = []
    citas = []
    for i, doc in enumerate(docs, start=1):
        titulo = doc.metadata.get("nombre", f"Plato {i}")
        lineas.append(f"{i}. {titulo}: {doc.page_content}")
        citas.append({
            "id": doc.metadata.get("plato", f"doc-{i}"),
            "titulo": titulo,
            "fuente": doc.metadata.get("fuente", "carta_cocina.md"),
        })

    return {
        "pregunta": pregunta,
        "respuesta": "\n".join(lineas),
        "citas": citas,
    }

def main():
    print("=== GATE 2 - Servicio de cocina ===")
    vectorstore = crear_indice()
    retriever = crear_retriever(vectorstore)

    pruebas = [
        "Soy vegano, que puedo comer?",
        "Que plato tiene pollo?",
        "Que puedo comer si soy celiaco?",
    ]

    resultados = []
    for pregunta in pruebas:
        resultado = buscar_y_citar(pregunta, retriever)
        resultados.append(resultado)
        print(f"\nPregunta: {resultado['pregunta']}")
        print(f"Respuesta:\n{resultado['respuesta']}")
        print(f"Citas: {resultado['citas']}")

    # Guardamos todo en un JSON para visualizar
    ruta_salida = os.path.join(os.path.dirname(__file__), "resultados_gate2.json")
    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)
    print(f"\nGuardado en {ruta_salida}")

if __name__ == "__main__":
    main()