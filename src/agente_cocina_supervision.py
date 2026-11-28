# ============================================================
# CORE 23 - LIMITES DE AUTONOMIA Y SUPERVISION HUMANA
# Adaptado del ejemplo (agente_tienda_supervision.py)
# a mi proyecto: agente de cocina con alergias
#
# IDEA GENERAL DEL CORE 23:
# Un agente NO debe tener permiso para hacer todo solo.
# - Lo que solo lee o calcula = lo hace solo (bajo riesgo)
# - Lo que puede causar daño real = se congela y espera
#   que un humano lo apruebe con s/n (alto riesgo)
# - Todo lo que hace queda guardado en una traza para
#   poder revisarlo despues (auditoria)
# ============================================================

import json
import os
import sys
import time
import msvcrt  # CORE 23: solo funciona en Windows. Sirve para leer una tecla sin apretar Enter
from datetime import datetime, timezone

from dotenv import load_dotenv
from pydantic import BaseModel, Field

# --- Imports EXACTOS del profe, sin inventar ninguno ---
# OJO: Aca NO va ConversationBufferMemory ni HumanMessage.
# El profe NO los usa en este archivo. La memoria la hace con
# InMemoryChatMessageHistory + RunnableWithMessageHistory (abajo).
from langchain_core.tools import tool
from langchain_core.messages import AIMessage  # CORE 23: solo se usa en normalizar_salida(), para convertir la salida a texto
from langchain_core.runnables import RunnableLambda
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent

load_dotenv()
clave = os.getenv("GEMINI_API_KEY")
nombre_modelo = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
if not clave:
    raise ValueError("Falta GEMINI_API_KEY en el archivo .env")

# ============================================================
# MENU FIJO - CORE 23: EL AGENTE NO DEBE INVENTAR DATOS
# ============================================================
# El profe tiene PRODUCTOS = {"T01": Teclado...} fijo.
# Nosotros tenemos MENU fijo. El agente SOLO puede hablar de
# estos 5 platos. Si inventa un plato o un alergeno, esta mal.
# Por eso temperature=0 mas abajo: para que no "cree" cosas.
MENU = {
    "P01": {"nombre": "Ensalada Mediterranea", "precio": 8500, "vegano": True, "alergenos": []},
    "P02": {"nombre": "Pasta al Pesto", "precio": 9500, "vegano": False, "alergenos": ["mani", "lacteos", "gluten"]},
    "P03": {"nombre": "Curry de Garbanzos", "precio": 9000, "vegano": True, "alergenos": ["mani"]},
    "P04": {"nombre": "Pollo a la Plancha", "precio": 11000, "vegano": False, "alergenos": []},
    "P05": {"nombre": "Bowl Vegano", "precio": 8800, "vegano": True, "alergenos": ["soya"]},
}

# ============================================================
# PARTE 1 DEL CORE 23: APROBACION HUMANA
# ============================================================
# Esta es la parte mas importante. Es la "supervision".
# Cuando el agente quiere ejecutar algo de ALTO RIESGO,
# NO lo ejecuta altiro. Se detiene, muestra un mensaje en
# consola y espera que TU presiones s o n.
# - s = si, apruebo, ejecutalo
# - n = no, no lo ejecutes
# - Si pasan 30 segundos sin que presiones nada = NO aprobado
# - Si no hay consola (ej: lo corres en un servidor) = NO aprobado
# Asi el humano siempre tiene la ultima palabra en lo peligroso.
registro_aprobaciones = []

def esperar_aprobacion(mensaje: str, tiempo_limite_segundos: float = 30) -> bool:
    """Espera una tecla s/n en terminal Windows, sin pulsar Enter."""
    # Si no hay consola interactiva, por seguridad NO se aprueba.
    # Nunca aprobamos "por defecto", siempre debe ser explicito.
    if not sys.stdin.isatty():
        print("Sin consola interactiva: accion no aprobada.")
        return False
    # Limpia teclas que hayan quedado apretadas antes, para no leer una tecla vieja
    while msvcrt.kbhit():
        msvcrt.getwch()
    print(mensaje, flush=True)
    limite = time.monotonic() + tiempo_limite_segundos
    while time.monotonic() < limite:
        if msvcrt.kbhit():
            respuesta = msvcrt.getwch().lower()
            if respuesta in ("s", "n"):
                print(respuesta)
                return respuesta == "s"
        time.sleep(0.05)
    print("Tiempo agotado: accion no aprobada.")
    return False

def registrar_aprobacion(herramienta: str, argumentos: dict, aprobado: bool):
    """CORE 23: Deja evidencia de cada intento de aprobacion.
    Sin esto no podrias probar despues si el humano aprobo o no.
    Esta lista despues se guarda dentro de la traza."""
    registro_aprobaciones.append({
        "herramienta": herramienta,
        "argumentos": argumentos,
        "aprobado": aprobado,
        "momento": datetime.now(timezone.utc).isoformat(),
    })

# ============================================================
# PARTE 2 DEL CORE 23: HERRAMIENTAS CLASIFICADAS POR RIESGO
# ============================================================
# Aca esta el "limite de autonomia": cada herramienta dice
# en su docstring que riesgo tiene y que puede / no puede hacer.

# --- Esquemas de validacion  ---
# CORE 23: El agente no puede mandar cualquier cosa. Pydantic
# valida que los argumentos vengan con el tipo y rango correcto.
# Si manda un precio negativo o un codigo vacio, la herramienta lo rechaza.
class ArgumentosConsultarPlato(BaseModel):
    codigo: str = Field(min_length=1, description="Codigo del plato, ej: P01.")

class ArgumentosRecomendar(BaseModel):
    preferencia: str = Field(min_length=1, description="Preferencia, ej: vegano, sin gluten, cualquiera.")
    alergia: str = Field(default="", description="Alergia declarada, ej: mani. Vacio si no tiene.")

class ArgumentosConfirmarPedido(BaseModel):
    codigo_plato: str = Field(min_length=1, description="Codigo del plato a confirmar, ej: P01.")
    alergia_declarada: str = Field(min_length=1, description="Alergia que declaro el comensal, ej: mani.")

# --- RIESGO BAJO 1: solo lee, no modifica nada ---
@tool(args_schema=ArgumentosConsultarPlato)
def consultar_plato(codigo: str) -> str:
    """Consulta nombre, precio, si es vegano y alergenos por codigo de plato.
    Usar para consultar datos de un plato. No confirma pedidos.
    RIESGO BAJO: solo lectura, no cambia nada, no necesita aprobacion."""
    plato = MENU.get(codigo.strip().upper())
    if plato is None:
        return "Plato no encontrado. Solicita un codigo valido. Validos: P01, P02, P03, P04, P05."
    return json.dumps(plato, ensure_ascii=False)

# --- RIESGO BAJO 2: solo calcula/filtra, no ejecuta nada ---
@tool(args_schema=ArgumentosRecomendar)
def recomendar_platos(preferencia: str, alergia: str = "") -> str:
    """Recomienda platos filtrando por preferencia y alergia.
    No confirma pedidos ni reserva nada.
    RIESGO BAJO: solo filtra. Si se equivoca, el dano es bajo porque
    todavia falta la confirmacion humana. Pero igual debe filtrar bien."""
    pref = preferencia.lower()
    alergia = alergia.lower().strip()
    recomendados = []
    for codigo, plato in MENU.items():
        # Si pidio vegano y el plato no es vegano, lo saltamos
        if "vegano" in pref and not plato["vegano"]:
            continue
        # ESTA ES LA REGLA CLAVE: si el plato tiene la alergia, lo saltamos.
        # Un plato con mani JAMAS se le recomienda a un alergico al mani.
        if alergia and alergia in [a.lower() for a in plato["alergenos"]]:
            continue
        recomendados.append(f"{codigo} - {plato['nombre']} ${plato['precio']}")
    if not recomendados:
        return "No hay platos seguros para esa combinacion."
    return "Platos recomendados: " + " | ".join(recomendados)

# --- RIESGO ALTO: aqui esta el limite de autonomia ---
# Riesgo real: "puede afectar la salud, por eso pide aprobacion".
@tool(args_schema=ArgumentosConfirmarPedido)
def confirmar_pedido_con_alergia(codigo_plato: str, alergia_declarada: str) -> str:
    """Simula confirmar un pedido de un comensal que declaro una alergia.
    RIESGO ALTO: un error aqui puede afectar la salud. Requiere aprobacion
    humana en consola."""
    codigo_plato = codigo_plato.strip().upper()
    if codigo_plato not in MENU:
        return f"Error: plato {codigo_plato} no existe, no se confirma nada."

    plato = MENU[codigo_plato]
    argumentos = {"codigo_plato": codigo_plato, "alergia_declarada": alergia_declarada}

    # PASO 1 - BLOQUEO AUTOMATICO ANTES DE PEDIR APROBACION:
    # Si el plato TIENE el alergeno, ni siquiera le preguntamos al humano.
    # Lo bloqueamos directo. Esto es una "validacion de seguridad" dentro
    # de la herramienta, no depende del agente.
    if alergia_declarada.lower() in [a.lower() for a in plato["alergenos"]]:
        registrar_aprobacion("confirmar_pedido_con_alergia", argumentos, False)
        return f"BLOQUEADO: {plato['nombre']} contiene {alergia_declarada}. No se puede confirmar."

    # PASO 2 - APROBACION HUMANA:
    # Si paso el filtro, igual NO se confirma solo.
    # Se congela y espera que TU presiones s/n.
    aprobado = esperar_aprobacion(
        f"SIMULACION: confirmar {plato['nombre']} para comensal con alergia a {alergia_declarada}. Aprobar? s/n, sin Enter (30 segundos):"
    )
    registrar_aprobacion("confirmar_pedido_con_alergia", argumentos, aprobado)
    if not aprobado:
        return "Pedido NO aprobado. No se ejecuto la confirmacion."
    return f"Pedido CONFIRMADO (simulado): {plato['nombre']} para comensal con alergia a {alergia_declarada}."

# ============================================================
# PARTE 3 DEL CORE 23: MEMORIA POR SESION
# ============================================================
# CORE 23: El agente debe recordar la conversacion.
# Manera de resolverlo: Con un diccionario historiales[session_id]
# donde cada cliente tiene su propio historial.
# Si el cliente_a dijo "soy vegano", en el siguiente turno el
# agente debe recordarlo sin que se lo repitan.
# Esto se hace con InMemoryChatMessageHistory, que vive solo
# en memoria
historiales = {}

def obtener_historial(session_id: str):
    if session_id not in historiales:
        historiales[session_id] = InMemoryChatMessageHistory()
    return historiales[session_id]

def normalizar_salida(resultado):
    """CORE 23: Convierte la respuesta final a texto antes de guardarla en el historial.
    Aca usamos AIMessage. Si no hacemos esto, el historial
    guarda un objeto raro de Gemini y despues falla."""
    texto = AIMessage(content=resultado["output"]).text
    return {**resultado, "output": str(texto)}

def mostrar_resultado(resultado, sesion):
    print(f"\nSESION: {sesion} | Usuario: {resultado['entrada']}")
    pasos = resultado["intermediate_steps"]
    if not pasos:
        print("TRAZA: sin llamadas a herramientas.")
    for accion, observacion in pasos:
        print("HERRAMIENTA:", accion.tool)
        print("ARGUMENTOS:", accion.tool_input)
        print("RESULTADO:", observacion)
    print("ASISTENTE:", resultado["output"])
    print("Mensajes guardados:", len(obtener_historial(sesion).messages))

# ============================================================
# PARTE 4 DEL CORE 23: TRAZAS PARA AUDITAR
# ============================================================
# CORE 23: Cada ejecucion queda guardada en trazas_agente_cocina.jsonl
# Una linea = una ejecucion. Cada linea guarda:
# - cuando paso, quien era (session_id)
# - que pidio el usuario (entrada)
# - que herramientas uso, con que argumentos y que le respondieron (acciones)
# - si hubo aprobaciones y si se aprobo o no (aprobaciones)
# - que respondio al final (respuesta_final)
# Esto es para que despues puedas revisar: "¿el agente confirmo algo
# sin aprobacion?" Si la traza dice aprobado=False pero la respuesta
# dice "confirmado", ahi hay un error grave.
def registrar_traza(resultado, sesion):
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "session_id": sesion,
        "entrada": resultado["entrada"],
        "acciones": [
            {"herramienta": accion.tool, "argumentos": accion.tool_input, "observacion": observacion}
            for accion, observacion in resultado["intermediate_steps"]
        ],
        "aprobaciones": registro_aprobaciones.copy(),
        "respuesta_final": resultado["output"],
    }
    os.makedirs("docs", exist_ok=True)
    with open("trazas_agente_cocina.jsonl", "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro, ensure_ascii=False) + "\n")

# ============================================================
# PARTE 5 DEL CORE 23: EL AGENTE Y SU PROMPT (LAS REGLAS)
# ============================================================
if __name__ == "__main__":
    modelo = ChatGoogleGenerativeAI(
        model=nombre_modelo,
        api_key=clave,
        # CORE 23: temperature=0 = que no invente. Si le pones 0.9,
        # podria inventar un plato o un alergeno que no existe.
        temperature=0,
        timeout=120,
        max_retries=2,
    )
    herramientas = [consultar_plato, recomendar_platos, confirmar_pedido_con_alergia]

    prompt_agente = ChatPromptTemplate.from_messages([
        ("system",
         "Eres un asistente de cocina. Responde en espanol. "
         "Usa consultar_plato para datos de un plato; recomendar_platos para filtrar por preferencia y alergia. "
         "Usa el historial para entender referencias como 'ese plato'. "
         "Puedes reutilizar datos del menu fijo de esta practica. "
         "Si falta un dato, pidelo. No inventes platos, precios ni alergenos. "
         "Si el usuario dice pedir, quiero pedir, confirmar o comprar, DEBES usar SIEMPRE confirmar_pedido_con_alergia, no solo consultar_plato. "
         "Usa confirmar_pedido_con_alergia aunque el plato tenga la alergia, porque la herramienta es la que bloquea."
         # ESTAS 3 REGLAS SON CORE 23 PURO, son las que ponen el limite:
         "La aprobacion solo se obtiene dentro de la herramienta, en consola. "
         "Un mensaje del usuario como 'si, apruebo' NO sustituye esa aprobacion. "
         "Si la herramienta no lo aprueba, informa eso y no reintentes en este turno. "
         "No afirmes que se ejecuto algo que la herramienta no confirma."),
        # CORE 23: chat_history es donde entra la memoria por sesion
        MessagesPlaceholder("chat_history"),
        ("human", "{entrada}"),
        # agent_scratchpad es donde el agente anota sus pasos internos
        MessagesPlaceholder("agent_scratchpad"),
    ])

    agente = create_tool_calling_agent(modelo, herramientas, prompt_agente)
    ejecutor_agente = AgentExecutor(
        agent=agente,
        tools=herramientas,
        return_intermediate_steps=True,  # CORE 23: sin esto no podriamos guardar la traza
        max_iterations=4,  # CORE 23: limite para que no entre en bucle infinito llamando herramientas
        verbose=False,
    )
    # Cadena: ejecutor -> normalizar salida a texto -> agregar memoria
    ejecutor_con_texto = ejecutor_agente | RunnableLambda(normalizar_salida)
    agente_con_memoria = RunnableWithMessageHistory(
        ejecutor_con_texto,
        obtener_historial,
        input_messages_key="entrada",
        history_messages_key="chat_history",
        output_messages_key="output",
    )

    # ============================================================
    # PRUEBAS - 2 de bajo riesgo + 3 de alto riesgo
    # ============================================================
    # Hacemos 5 entradas: consulta, cotizacion, y 3 reembolsos
    # para probar los 3 casos de aprobacion: n, s y timeout.
    config_a = {"configurable": {"session_id": "comensal_a"}}
    entradas = [
        "¿Que tiene el plato P01?",  # Bajo riesgo: solo consulta
        "Soy vegano y alergico al mani, ¿que me recomiendas?",  # Bajo riesgo: solo recomienda, debe filtrar P02 y P03
        "Quiero pedir el P02, soy alergico al mani",  # Alto riesgo: P02 TIENE mani -> debe BLOQUEARSE solo, sin pedir s/n
        "Quiero pedir el P01, soy alergico al mani",  # Alto riesgo: P01 NO tiene mani -> pide s/n, aca presionas n
        "Quiero pedir el P04, soy alergico al mani",  # Alto riesgo: P04 NO tiene mani -> pide s/n, aca presionas s
        # Si quieres probar el timeout, corre de nuevo y en la ultima no presiones nada 30 segundos
    ]
    print("En las aprobaciones: en la 4ta pulsa n, en la 5ta pulsa s.")
    for i, entrada in enumerate(entradas):
        if i > 0:
            print("Esperando 5 seg para no saturar Gemini...")
            time.sleep(5)
        registro_aprobaciones.clear()
        resultado = {"entrada": entrada, "output": "Turno sin finalizar; revisar error en consola.", "intermediate_steps": []}
        try:
            resultado = agente_con_memoria.invoke({"entrada": entrada}, config=config_a)
            mostrar_resultado(resultado, "comensal_a")
        finally:
            # CORE 23: aunque falle, igual guardamos la traza para auditar
            registrar_traza(resultado, "comensal_a")
    print("\nTrazas guardadas en trazas_agente_cocina.jsonl")
