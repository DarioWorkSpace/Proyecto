"""Gate 2 - Metricas de recuperacion sobre corpus de cocina."""

import os
from servicio_rag_cocina import crear_indice, crear_retriever

BASE_DIR = os.path.dirname(__file__)


def precision_at_k(ids_recuperados, ids_relevantes):
    """Fraccion de los recuperados que de verdad son relevantes."""
    if not ids_recuperados:
        return 0.0
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_recuperados)


def recall_at_k(ids_recuperados, ids_relevantes):
    """Fraccion de los relevantes que efectivamente se recuperaron."""
    if not ids_relevantes:
        return 0.0
    acertados = [i for i in ids_recuperados if i in ids_relevantes]
    return len(acertados) / len(ids_relevantes)


def f1(precision, recall):
    """Media armonica de precision y recall."""
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


CASOS = {
    "Soy vegano, que puedo comer?": {"P01", "P03", "P05"},
    "Que plato tiene pollo?": {"P04"},
    "Que puedo comer si soy celiaco?": {"P01", "P04", "P05"},
}


def main():
    vectorstore = crear_indice()
    retriever = crear_retriever(vectorstore)

    lineas = ["=== GATE 2 - Metricas sobre corpus de cocina ==="]
    for pregunta, ids_relevantes in CASOS.items():
        docs = retriever.invoke(pregunta)
        ids_recuperados = [d.metadata.get("plato", "") for d in docs]

        lineas.append(f"\nPregunta: {pregunta}")
        lineas.append(f"Recuperados: {ids_recuperados}")
        lineas.append(f"Relevantes: {sorted(ids_relevantes)}")

        for k in [1, 2, 3]:
            sub = ids_recuperados[:k]
            p = precision_at_k(sub, ids_relevantes)
            r = recall_at_k(sub, ids_relevantes)
            lineas.append(f"k={k}: precision={p:.3f} recall={r:.3f} F1={f1(p, r):.3f}")

    salida_texto = "\n".join(lineas) + "\n"
    print(salida_texto.strip())

    ruta_salida = os.path.join(BASE_DIR, "resultados_metricas_gate2.txt")
    with open(ruta_salida, "w", encoding="utf-8") as f:
        f.write(salida_texto)
    print(f"\nGuardado en {ruta_salida}")


if __name__ == "__main__":
    main()