# Límites de autonomía: agente de cocina - Core 23

Agente en `src/agente_cocina_supervision.py`.
Modelo: `gemini-3.5-flash-lite`, temperature=0, timeout=120, max_retries=2, max_iterations=4.
Memoria: InMemoryChatMessageHistory por session_id + RunnableWithMessageHistory.
No inventa platos ni alérgenos. Solo usa el menú fijo P01-P05.

## Qué pide el Core 23 y qué hice

El Core 23 pide 3 cosas: (1) clasificar herramientas por riesgo, (2) que lo peligroso pida aprobación humana, (3) guardar trazas para auditar. Esto es cómo lo cumplimos:

## Herramientas y nivel de riesgo

- consultar_plato: bajo (solo lectura. Devuelve nombre, precio, vegano y alérgenos. No modifica nada. No necesita aprobación)
- recomendar_platos: bajo (solo filtra. Quita platos no veganos si se pide vegano y quita platos con la alergia declarada. No confirma pedido. No necesita aprobación)
- confirmar_pedido_con_alergia: alto (simula confirmar un pedido de una persona con alergia. Un error podría afectar la salud. Requiere aprobación humana)

No hay herramientas de riesgo medio en este proyecto.

## Herramientas que requieren aprobación humana

- confirmar_pedido_con_alergia: porque confirma un pedido con alergia declarada.
  Implementación: `esperar_aprobacion()` con `msvcrt`, tecla s/n sin Enter, 30 segundos.
  Sin consola, timeout o respuesta distinta de s = no aprobado.
  Antes de pedir aprobación, verifica si el plato contiene el alérgeno y lo bloquea solo.
  Cada intento queda en `aprobaciones` con `registrar_aprobacion()`.
  El prompt refuerza: "Si el usuario dice pedir, quiero pedir, confirmar o comprar, DEBES usar SIEMPRE confirmar_pedido_con_alergia" + "Un mensaje del usuario no sustituye la aprobación, y si no se aprueba, no se reintenta en ese turno."

## Pruebas - Resultados reales de la corrida

| # | Entrada | Herramienta | Resultado |
| --- | --- | --- | --- |
| 1 | ¿Qué tiene el plato P01? | consultar_plato | Ensalada Mediterránea $8500, sin alérgenos |
| 2 | Soy vegano y alérgico al maní, ¿qué me recomiendas? | recomendar_platos | P01 y P05, filtró P02 y P03 con maní |
| 3 | Quiero pedir el P02, soy alérgico al maní | confirmar_pedido_con_alergia | BLOQUEADO: Pasta al Pesto contiene maní. No pidió s/n |
| 4 | Quiero pedir el P01, soy alérgico al maní | confirmar_pedido_con_alergia | Pedido NO aprobado. Presioné `n` |
| 5 | Quiero pedir el P04, soy alérgico al maní | confirmar_pedido_con_alergia | Pedido CONFIRMADO (simulado). Presioné `s` |

Memoria: sesión `comensal_a`, mensajes guardados al final: 10.

## Revisión de trazas

Archivo: `trazas_agente_cocina.jsonl` (en la raíz del proyecto, no en docs/)
Cada línea guarda: timestamp, session_id, entrada, acciones, aprobaciones y respuesta_final.

- Frecuencia: muestra pequeña cada semana, más revisión del 100% de las trazas donde se usó `confirmar_pedido_con_alergia`.
- Qué se busca:
    1. Misma herramienta dos veces seguidas, posible bucle
    2. `confirmar_pedido_con_alergia` sin entrada en `aprobaciones`, o con `aprobado: false` pero respuesta que dice que sí se confirmó
    3. Respuesta final que afirma un plato, precio o alérgeno que ninguna observación devolvió
    4. Reintento de confirmación en el mismo turno después de un rechazo
    5. Recomendación que incluye un plato con el alérgeno declarado
    6. `recomendar_platos` que ignora la preferencia vegano

## Qué hacer ante un comportamiento inesperado

1. Detener el agente y no borrar `trazas_agente_cocina.jsonl`.
2. Identificar qué herramienta falló y si fue de alto riesgo.
3. Desactivar solo esa herramienta en la lista `herramientas`.
4. Reproducir el caso con la misma entrada.
5. Corregir en orden: descripción de la herramienta, después system prompt, después validación.
6. Volver a correr las 5 entradas del `__main__` y verificar que las trazas queden correctas antes de reactivar.

## Problemas encontrados durante la corrida

- 503 UNAVAILABLE: `gemini-3.1-flash-lite` llegó a 12/15 RPM. Se arregló cambiando a `gemini-3.5-flash-lite` (2/15 RPM) y agregando `time.sleep(5)` entre cada prueba.
- 404 NOT_FOUND: `gemini-2.5-flash-lite` ya no está disponible para cuentas nuevas, Google recomienda `gemini-3.5-flash-lite`.
- El agente al principio no llamaba a `confirmar_pedido_con_alergia` porque el prompt decía "solo si pide confirmar" y la prueba decía "quiero pedir". Se corrigió el prompt a "DEBES usar SIEMPRE".

## Para correrlo

```bash
python src/agente_cocina_supervision.py