IDs almacenados:  ['doc_nuevo_<built-in function id>', '25984be6-59ae-4b74-acbf-f4920f54673f', '19966b7a-eedc-45f8-861d-969642b48856', '6e119c26-cb85-4f1b-9dac-092eccd9a35b', '110b6972-35fe-4adc-bc1f-b38c48459595', 'd665d265-9b70-484a-8dee-ea1358968001', 'cea9df57-8c37-4e0b-bdf5-37b7f92b023f', '43ccfbfc-df7d-48da-98a8-af6d484e2c8d', 'a9b3534c-3df2-4e13-bc95-7d51ba1bfb1e', '6fc09871-d3cf-40dc-8737-a15e9510abe3', '286174e4-39c6-4c6c-95d3-5fce4bda053b', '784743c5-323c-4c16-89c1-8e14aab032ce', 'c73ede1b-37a4-46c0-b6a9-56344c61cc6f', '40bde798-2758-4fe5-a4c7-ac1fd5d7dbcc', '12b14050-3160-4470-b54c-b90425d672d4', '10a71c5e-bc7e-4d9f-a9b6-867f62b1c66e', '6a177021-a9aa-4564-929f-5bccdd52cdcf', '0dac9f48-2a9d-4417-9626-ffcb6fc3e66a', '16a51afb-0af9-4126-88b4-9ee031cab206', '79d8c99e-a35b-4e88-a215-536b11bddfe0']
Chunks almacenados:  ['Los envios internacionales tienen un tiempo estimado de entrega de 15 a 20 dias habiles.', '# Manual de Integración y Operación - API de Pagos y Notificaciones v2.4', '## 1. Política de Reintentos y Conexión de Red', 'El cliente HTTP reintenta las solicitudes de manera automática ante la presencia de un TimeoutError o fallos temporales de conexión (códigos de estado 502, 503 y 504). El sistema aplica una política', 'sistema aplica una política de espera exponencial con un máximo de 3 intentos:', '- Primer reintento: espera de 2 segundos.\n- Segundo reintento: espera de 4 segundos.\n- Tercer reintento: espera de 8 segundos.', 'Si tras el tercer intento la conexión no se restablece, el cliente arroja una excepción NetworkConnectionError y registra el incidente en el log de auditoría.', '## 2. Errores de Autenticación y Autorización', 'Los errores asociados a credenciales inválidas (códigos HTTP 401 Unauthorized y 403 Forbidden) no activan ningún mecanismo de reintento automático. La ejecución finaliza de inmediato arrojando un', 'de inmediato arrojando un AuthenticationError. Para resolver este problema:', '- Confirme que el parámetro API_KEY esté correctamente declarado en el entorno de ejecución.\n- Verifique que el token de acceso no haya expirado (vigencia estándar de 24 horas).', '- Revise que la cuenta emisora posea permisos de escritura sobre la colección solicitada.', '## 3. Límites de Tasa (Rate Limiting) y Cuotas\nEl entorno estándar permite hasta un máximo de 60 peticiones por minuto por cada clave de API individual. Cuando se excede este volumen:', '- El servidor responderá con el código HTTP 429 Too Many Requests.', "- La cabecera 'Retry-After' indicará el número de segundos que el cliente debe suspender el envío de tráfico antes de retomar la operación.", '- El cliente debe pausar su hilo de ejecución durante dicho intervalo para evitar el bloqueo temporal de la dirección IP.', '## 4. Control de Costos y Facturación de Sesión\nEl consumo computacional de cada llamada se contabiliza en una variable de sesión en memoria durante la ejecución activa del proceso.', '- Las consultas de solo lectura consumen 1 unidad de crédito por cada bloque de 100 registros recuperados.', '- Las operaciones de escritura y actualización consumen 5 unidades de crédito por transacción confirmada.', 'Al cerrar la sesión del cliente mediante el método client.close(), se emite un reporte consolidado con el total de unidades consumidas y se sincroniza con el módulo de facturación central.']
---CONTEXTO FORMATEADO---
[1] - Primer reintento: espera de 2 segundos.
- Segundo reintento: espera de 4 segundos.
- Tercer reintento: espera de 8 segundos.

[2] sistema aplica una política de espera exponencial con un máximo de 3 intentos:
---DICCIONARIO DE CITAS---
{1: 'manual_de_usuario.txt', 2: 'manual_de_usuario.txt'}
--- INVENTARIO DE CHUNKS EN CHROMA (Total: 20)---
[1] ID: doc_nuevo_<built-in function id>
Fuente/Meta: None
Contenido: Los envios internacionales tienen un tiempo estimado de entrega de 15 a 20 dias habiles....
[2] ID: 25984be6-59ae-4b74-acbf-f4920f54673f
Fuente/Meta: {'fuente': 'manual_de_usuario.txt', 'fecha': '2026-11-13'}
Contenido: # Manual de Integración y Operación - API de Pagos y Notificaciones v2.4...
[3] ID: 19966b7a-eedc-45f8-861d-969642b48856
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: ## 1. Política de Reintentos y Conexión de Red...
[4] ID: 6e119c26-cb85-4f1b-9dac-092eccd9a35b
Fuente/Meta: {'fuente': 'manual_de_usuario.txt', 'fecha': '2026-11-13'}
Contenido: El cliente HTTP reintenta las solicitudes de manera automática ante la presencia de un TimeoutError ...
[5] ID: 110b6972-35fe-4adc-bc1f-b38c48459595
Fuente/Meta: {'fuente': 'manual_de_usuario.txt', 'fecha': '2026-11-13'}
Contenido: sistema aplica una política de espera exponencial con un máximo de 3 intentos:...
[6] ID: d665d265-9b70-484a-8dee-ea1358968001
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - Primer reintento: espera de 2 segundos. - Segundo reintento: espera de 4 segundos. - Tercer reinte...
[7] ID: cea9df57-8c37-4e0b-bdf5-37b7f92b023f
Fuente/Meta: {'fuente': 'manual_de_usuario.txt', 'fecha': '2026-11-13'}
Contenido: Si tras el tercer intento la conexión no se restablece, el cliente arroja una excepción NetworkConne...
[8] ID: 43ccfbfc-df7d-48da-98a8-af6d484e2c8d
Fuente/Meta: {'fuente': 'manual_de_usuario.txt', 'fecha': '2026-11-13'}
Contenido: ## 2. Errores de Autenticación y Autorización...
[9] ID: a9b3534c-3df2-4e13-bc95-7d51ba1bfb1e
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: Los errores asociados a credenciales inválidas (códigos HTTP 401 Unauthorized y 403 Forbidden) no ac...
[10] ID: 6fc09871-d3cf-40dc-8737-a15e9510abe3
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: de inmediato arrojando un AuthenticationError. Para resolver este problema:...
[11] ID: 286174e4-39c6-4c6c-95d3-5fce4bda053b
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - Confirme que el parámetro API_KEY esté correctamente declarado en el entorno de ejecución. - Verif...
[12] ID: 784743c5-323c-4c16-89c1-8e14aab032ce
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - Revise que la cuenta emisora posea permisos de escritura sobre la colección solicitada....
[13] ID: c73ede1b-37a4-46c0-b6a9-56344c61cc6f
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: ## 3. Límites de Tasa (Rate Limiting) y Cuotas El entorno estándar permite hasta un máximo de 60 pet...
[14] ID: 40bde798-2758-4fe5-a4c7-ac1fd5d7dbcc
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - El servidor responderá con el código HTTP 429 Too Many Requests....
[15] ID: 12b14050-3160-4470-b54c-b90425d672d4
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - La cabecera 'Retry-After' indicará el número de segundos que el cliente debe suspender el envío de...
[16] ID: 10a71c5e-bc7e-4d9f-a9b6-867f62b1c66e
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - El cliente debe pausar su hilo de ejecución durante dicho intervalo para evitar el bloqueo tempora...
[17] ID: 6a177021-a9aa-4564-929f-5bccdd52cdcf
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: ## 4. Control de Costos y Facturación de Sesión El consumo computacional de cada llamada se contabil...
[18] ID: 0dac9f48-2a9d-4417-9626-ffcb6fc3e66a
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - Las consultas de solo lectura consumen 1 unidad de crédito por cada bloque de 100 registros recupe...
[19] ID: 16a51afb-0af9-4126-88b4-9ee031cab206
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: - Las operaciones de escritura y actualización consumen 5 unidades de crédito por transacción confir...
[20] ID: 79d8c99e-a35b-4e88-a215-536b11bddfe0
Fuente/Meta: {'fecha': '2026-11-13', 'fuente': 'manual_de_usuario.txt'}
Contenido: Al cerrar la sesión del cliente mediante el método client.close(), se emite un reporte consolidado c...