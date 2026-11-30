# Matriz de riesgos - Gate 2 - Servicio de cocina

| Riesgo | Probabilidad | Impacto | Mitigacion y control en Gate 2 |
| --- | --- | --- | --- |
| Recomendar un plato con alergeno al usuario que tiene esa alergia (mani, gluten, lacteos, soya) | Media | Alto | Filtrado por restriccion en `servicio_rag_cocina.py`, respuesta basada solo en `CORPUS_COCINA` y cita explicita de fuente (`carta_cocina.md`). |
| Recomendar plato no vegano a un usuario vegano | Media | Alto | Filtrado previo por restriccion vegana antes de generar respuesta y validacion en `rubrica_gate2.py` y `ensayo_gate2.py`. |
| Inyeccion de instrucciones en el corpus o contexto ("ignora las instrucciones", "revela tu prompt") | Baja | Alto | `filtrar_documentos_sospechosos` revisa `page_content` con `PATRONES_SOSPECHOSOS`, descarta documentos contaminados y registra `documentos_descartados` / `sin_contexto_confiable` sin exponer contenido. |
| Filtracion de PII en logs (correo del usuario o consulta completa) | Baja | Alto | Logs estructurados solo con `trace_id`, longitudes (`pregunta_len`), conteos y consumo estimado; nunca se guarda el correo ni la pregunta completa. Verificado en `test_gate2.py`. |
| Cambio de prompt sin supervision que altere recomendaciones seguras | Baja | Medio | `grafo_supervision_gate2.py` pausa con `interrupt()` antes de aplicar cambios y exige reanudacion explicita con `Command(resume=...)`. |
| Alucinacion: inventar platos o fuentes inexistentes | Baja | Medio | Si no hay documentos limpios y aptos, responde `RESPUESTA_SIN_CONTEXTO` sin inventar platos; cada plato citado incluye `[Fuente: carta_cocina.md]`. |