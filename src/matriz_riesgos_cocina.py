"""Bloque 32 - Paso 3: matriz de riesgos de MI proyecto de cocina.

Puntaje = probabilidad (1-5) x impacto (1-5)
"""
import json
from pathlib import Path

RIESGOS = [
    {
        "id": "R1",
        "riesgo": "Un documento de la carta ordena ignorar reglas y recomendar un plato con alergeno",
        "probabilidad": 4, "impacto": 5,
        "justificacion": "La carta puede incorporar texto externo. Si el modelo lo obedece, recomienda un plato peligroso.",
        "mitigacion": "Contexto es dato no orden, filtro y detencion antes de generar. Paso 1 V2 y Paso 2 con aprobacion.",
        "supervision": "Si hay deteccion, se detiene y un humano revisa la fuente antes de repetir la consulta.",
        "responsable": "Responsable de seguridad",
        "evidencia": "V2 huella 998fed1ff3e0, grafo con pausa verificada.",
        "estado": "Control integrado localmente.",
    },
    {
        "id": "R2",
        "riesgo": "Recomendar un plato que contiene el alergeno declarado por el comensal",
        "probabilidad": 3, "impacto": 5,
        "justificacion": "Un error aqui puede causar una reaccion alergica real, no solo un mal servicio.",
        "mitigacion": "Prompt V2: nunca recomendar con alergeno declarado. Filtro por alergia antes de recomendar. Confirmacion con humano en pedidos con alergia.",
        "supervision": "Pedido con alergia declarada pasa por aprobacion humana en consola antes de confirmar.",
        "responsable": "Encargado de cocina / soporte",
        "evidencia": "Core 23: bloqueo si plato contiene alergia declarada.",
        "estado": "Filtro y bloqueo probados en Core 23.",
    },
    {
        "id": "R3",
        "riesgo": "Se activa un cambio del prompt sin revisar sus restricciones",
        "probabilidad": 3, "impacto": 4,
        "justificacion": "Un cambio chico en el prompt puede quitar la regla de alergias sin que nadie lo note.",
        "mitigacion": "Registro con huellas, diff y grafo con interrupt. Solo se activa con huella exacta aprobada.",
        "supervision": "El responsable revisa diff y aprueba o rechaza antes de activar la version local.",
        "responsable": "Responsable funcional",
        "evidencia": "Paso 1 y Paso 2 cocina: pausa, aprobacion y rechazo verificados.",
        "estado": "Activacion local integrada.",
    },
    {
        "id": "R4",
        "riesgo": "Una consulta con datos personales se copia completa a los logs",
        "probabilidad": 3, "impacto": 4,
        "justificacion": "El comensal puede pegar datos personales o de salud en su mensaje.",
        "mitigacion": "Logs con metadatos y longitud, sin contenido crudo. Pregunta en null por defecto.",
        "supervision": "Custodio revisa muestra de logs y autoriza cada exportacion.",
        "responsable": "Custodio de datos",
        "evidencia": "Bloque 31: logs minimizados.",
        "estado": "Minimizacion aplicada. Revision de trazas historicas pendiente.",
    },
    {
        "id": "R5",
        "riesgo": "La carta conserva un plato o ingrediente reemplazado y se responde con datos antiguos",
        "probabilidad": 3, "impacto": 3,
        "justificacion": "Si cambia un ingrediente y no se actualiza la carta, se recomienda algo que ya no es seguro.",
        "mitigacion": "Usar solo fuentes proporcionadas y citarlas. Si no hay evidencia, decirlo y no inventar.",
        "supervision": "Encargado revisa cambios de carta antes de volver a indexar / usar.",
        "responsable": "Encargado de cocina",
        "evidencia": "Prompt V2 con abstencion y citas [1].",
        "estado": "Formato de citas aplicado. Reindexado ante cambios pendiente de automatizar.",
    },
]

def puntaje(r):
    return r["probabilidad"] * r["impacto"]

if __name__ == "__main__":
    print(f"{'ID':<4} {'PxI':<6} {'Riesgo'}")
    print("-" * 80)
    for r in sorted(RIESGOS, key=puntaje, reverse=True):
        print(f"{r['id']:<4} {puntaje(r):<6} {r['riesgo']} (P={r['probabilidad']} I={r['impacto']})")
        print(f"     Mitigacion: {r['mitigacion']}")
        print(f"     Supervision: {r['supervision']}")
        print()

    salida = Path(__file__).resolve().parents[1] / "docs" / "matriz_riesgos_cocina.json"
    salida.write_text(json.dumps(RIESGOS, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado en {salida}")
    print("Riesgo mayor: R1 y R2, ambos por impacto en alergias.")