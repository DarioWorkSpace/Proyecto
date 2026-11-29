def recomendar_estrategia(informacion_cambia_seguido, problema_de_formato_o_tono,
                          dataset_grande_y_de_calidad, presupuesto_limitado_o_iterar_rapido,
                          necesita_multiples_variantes):
    puntajes = {"RAG": 0, "PEFT": 0, "Fine-tuning": 0}

    if informacion_cambia_seguido:
        puntajes["RAG"] += 3
    if problema_de_formato_o_tono:
        puntajes["PEFT"] += 2
        puntajes["Fine-tuning"] += 1
    if dataset_grande_y_de_calidad:
        puntajes["Fine-tuning"] += 2
        puntajes["PEFT"] += 1
    if presupuesto_limitado_o_iterar_rapido:
        puntajes["RAG"] += 2
        puntajes["PEFT"] += 1
    if necesita_multiples_variantes:
        puntajes["PEFT"] += 2

    return puntajes

# --- CASO: Recomendador de platos ---
# Carta cambia cada 1-2 meses (menos de 1 vez al mes) -> False
# Sin evidencia de falla de formato, info viene en la carta -> False
# Proyecto no completado, 0 ejemplos etiquetados -> False
# Tuning en Claude caro, no se pudo hacer, max 0-2 intentos -> True
# Un solo modelo, una sola carta -> False

resultado = recomendar_estrategia(
    informacion_cambia_seguido=False,
    problema_de_formato_o_tono=False,
    dataset_grande_y_de_calidad=False,
    presupuesto_limitado_o_iterar_rapido=True,
    necesita_multiples_variantes=False
)

print(resultado)

# Genera el esqueleto del documento
with open("decision_personalizacion.md", "w", encoding="utf-8") as f:
    f.write("# Decisión de Personalización - Recomendador de Platos\n\n")
    f.write("## 1. El problema\n[COMPLETAR: ...]\n\n")
    f.write("## 2. Resultado del método de decisión\n")
    f.write(f"Puntajes: {resultado}\n")
    f.write("[COMPLETAR: ...]\n\n")
    f.write("## 3. Técnica elegida y por qué\n[COMPLETAR: ...]\n\n")
    f.write("## 4. Qué necesitarías para ejecutarla\n[COMPLETAR: ...]\n")

print("Archivo decision_personalizacion.md generado")