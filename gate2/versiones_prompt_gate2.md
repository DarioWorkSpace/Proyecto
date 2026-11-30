# Versiones de prompt - Gate 2 - Servicio de cocina

## v1 - prompt-cocina-v1
- Prompt: "Responde solo con la informacion del contexto. Si no sabes, di que no tienes informacion."
- Problema: Devolvia los 3 platos mas parecidos sin filtrar por restriccion dietetica.

## v2 - prompt-cocina-v2-abc123 (actual, con supervision)
- Prompt: Igual que v1, pero con supervision humana antes de desplegar.
- Resultado ensayo: vegano 4/5, celiaco 5/5, alergia mani 5/5.
- Hallazgo: sigue listando Pollo a la Plancha a un vegano porque el retriever trae top-3 sin filtrar.

## v3 - propuesta futura (NO desplegada)
- Idea: Filtrar por campo Vegano: si / Alergenos: antes de responder, no solo en el texto.
- Estado: No se despliega en Gate 2, queda como mejora para Gate 3.