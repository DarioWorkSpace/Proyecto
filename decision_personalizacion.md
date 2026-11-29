# Decisión de Personalización - Recomendador de Platos

## 1. El problema
El programa debe recomendar platos de una sola carta según la consulta del comensal, respetando sus alergias y preferencias, como ser vegano o celíaco. Sin acceso a la carta actualizada, el modelo puede recomendar un plato que no existe o que no es apto para la alergia o preferencia del comensal.

## 2. Resultado del método de decisión
Al ejecutar `recomendar_estrategia()` con las respuestas del proyecto, el puntaje fue:
- RAG: 2 puntos
- PEFT: 1 punto
- Fine-tuning: 0 puntos

Puntajes: {'RAG': 2, 'PEFT': 1, 'Fine-tuning': 0}

Respuestas utilizadas:
- `informacion_cambia_seguido = False`: la carta cambia cada 1 o 2 meses, se agrega o se quita un plato. No cambia al menos 1 vez al mes, por lo que no cumple el umbral del método.
- `problema_de_formato_o_tono = False`: no hay evidencia de que 3 o más de 20 respuestas fallen en formato o tono. Las alergias, preferencias e ingredientes ya vienen en la información de cada plato en la carta.
- `dataset_grande_y_de_calidad = False`: el proyecto aún no está construido y tengo 0 ejemplos etiquetados. El método exige al menos 200 ejemplos etiquetados para marcar True.
- `presupuesto_limitado_o_iterar_rapido = True`: no pude realizar tuning porque el costo en Claude fue prohibitivo para mí y varios compañeros, situación conocida por los evaluadores. Puedo pagar máximo 0 a 2 intentos de entrenamiento y necesito ver el efecto en menos de 1 día.
- `necesita_multiples_variantes = False`: es un solo modelo y una sola carta. No se necesitan versiones separadas por dieta, porque la información de apto para vegano, alergias e ingredientes va dentro de cada plato.

No hubo empate. Ganó RAG por 2 a 1 a 0.

## 3. Técnica elegida y por qué
Técnica elegida: RAG.

Se elige RAG porque con la situación actual es la única técnica viable sin necesidad de entrenar. Permite que el modelo consulte la carta actual antes de responder, por lo que si se agrega un plato nuevo, su información de alergias, ingredientes y si es apto para vegano ya viene incluida y el modelo la usa sin tener que reentrenarlo.

No se elige PEFT porque aunque sumó 1 punto por presupuesto limitado, no resuelve el problema principal, que es que el modelo conozca la carta. PEFT serviría para ajustar formato o tono, y no hay evidencia de que ese sea el problema.

No se elige Fine-tuning porque obtuvo 0 puntos: no tengo los 200 ejemplos etiquetados que exige, no tengo presupuesto para entrenar, y no necesito reentrenar el modelo cada vez que la carta cambie cada 1 o 2 meses.

## 4. Qué necesitarías para ejecutarla
Para ejecutar RAG, que es la técnica elegida, necesito:
- 1 carta en formato texto con 1 entrada por plato, donde cada plato indique: nombre, ingredientes, alergenos y si es apto para vegano / celíaco. Hoy tengo 0 platos cargados porque el proyecto aún no está construido, necesito cargar la carta completa para probarlo.
- 1 base vectorial para indexar esa carta, que ya sé usar del Core 28.

Para poder ejecutar PEFT en el futuro, me faltarían:
- 200 ejemplos etiquetados del tipo consulta -> recomendación correcta. Hoy tengo 0, me faltan 200.
- Presupuesto para al menos 1 intento de entrenamiento, que hoy no tengo por el costo en Claude.

Para poder ejecutar Fine-tuning, me faltarían lo mismo que para PEFT, más presupuesto para al menos 2 intentos de entrenamiento.
