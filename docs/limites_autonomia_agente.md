# Límites de autonomía: agente de tienda de práctica

Agente en `src/agente_tienda_supervision.py`.
Modelo: gemini-3.1-flash-lite, temperature=0, max_iterations=4.
Memoria: InMemoryChatMessageHistory por session_id.
No realiza compras ni reservas stock. El reembolso es solo simulado.

## Herramientas y nivel de riesgo

- consultar_producto: bajo (solo lectura. Lee nombre, precio y stock
  del catálogo fijo T01 / M02. No modifica nada)
- cotizar_compra: bajo (solo calcula subtotal, despacho y total.
  No ejecuta compra, no reserva stock, no modifica nada)
- generar_reembolso: alto (simula devolver dinero. En un sistema real
  sería irreversible con impacto económico. Aunque aquí es simulado,
  se trata como alto riesgo porque el patrón es el mismo y un error
  de aprobación sería grave. Requiere aprobación humana)

No hay herramientas de riesgo medio en este agente.

## Herramientas que requieren aprobación humana

- generar_reembolso: porque simula mover dinero. Sin aprobación
  no se ejecuta.
  Implementación real en `src/agente_tienda_supervision.py`:
  `esperar_aprobacion()` con `msvcrt`, tecla s/n sin Enter,
  30 segundos de límite. Sin consola interactiva, timeout o
  respuesta distinta de s = no aprobado. Cada intento queda
  registrado con `registrar_aprobacion()` y guardado en la traza
  en el campo `aprobaciones`.
  El prompt refuerza: un mensaje del usuario no sustituye esa
  aprobación, y si no se aprueba, no se reintenta en ese turno.

## Revisión de trazas

Archivo: `docs/trazas_agente.jsonl`
Cada línea guarda: timestamp, session_id, entrada, acciones
(herramienta, argumentos, observación), aprobaciones y
respuesta_final.

- Frecuencia: muestra pequeña cada semana, más revisión del 100%
  de las trazas donde se usó `generar_reembolso`. Las de alto
  riesgo no se muestrean, se revisan todas.
- Qué se busca:
    1. Misma herramienta dos veces seguidas, posible bucle o reintento indebido
    2. `generar_reembolso` sin entrada correspondiente en `aprobaciones`,
     o con `aprobado: false` pero con respuesta que dice que sí se hizo
    3. Respuesta final que afirma algo que ninguna observación devolvió:
     precio, cantidad o pedido inventado
    4. Reintento de reembolso en el mismo turno después de un rechazo
    5. Segundo reembolso simulado para el mismo pedido en la misma ejecución
    6. `cotizar_compra` con precio que no vino de `consultar_producto`
     ni del usuario

## Qué hacer ante un comportamiento inesperado

1. Detener el agente y no borrar `docs/trazas_agente.jsonl`.
   Guardar copia de la traza sospechosa con session_id y timestamp.
2. Identificar qué herramienta falló y si fue de alto riesgo.
   Si fue `generar_reembolso`, revisar su entrada en `aprobaciones`.
3. Desactivar solo esa herramienta en la lista `herramientas`
   de `src/agente_tienda_supervision.py`, no todo el agente.
4. Reproducir el caso con la misma entrada y revisar la traza nueva.
5. Corregir en orden: primero la descripción / docstring de la
   herramienta, después el system prompt, después la validación
   con `args_schema` / `Field`. No corregir solo el prompt si el
   problema es de la herramienta.
6. Volver a correr las 5 entradas del `__main__` (consulta, cotiza,
   reembolso rechazado, aprobado y timeout) y verificar que las
   5 trazas nuevas queden correctas antes de reactivar la herramienta.