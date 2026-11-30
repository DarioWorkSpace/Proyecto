# Decision de personalizacion - Gate 2 - Servicio de cocina

## Decision
NO personalizar con datos del usuario en Gate 2. El servicio responde igual para todos, solo con el corpus de cocina.

## Por que
- En cocina, personalizar con alergias / enfermedades es riesgoso: si el sistema recuerda mal una alergia, puede recomendar un plato peligroso.
- En Gate 2 aun no tenemos consentimiento explicito ni almacenamiento seguro para datos de salud.
- El objetivo de Gate 2 es que el RAG cite bien y no invente, no recordar preferencias.

## Que hacemos en su lugar
- El usuario dice su restriccion en cada pregunta: "Soy vegano", "Soy celiaco", "Tengo alergia al mani".
- El sistema filtra y responde solo con platos del corpus que cumplen esa restriccion.
- No guardamos el correo ni la restriccion en logs ni en memoria entre sesiones.

## Cuando si personalizariamos
- En Proyecto Final, con consentimiento, perfil guardado y supervision humana, y con validacion de que el plato recomendado cumple la restriccion guardada.