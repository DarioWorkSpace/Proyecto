"""Gate 2 - Corpus de cocina.

Este es el corpus PROPIO del Gate 2.

Cada Document es 1 plato de tu carta P01-P05. El campo
metadata["fuente"] es clave: es lo que despues va a citar
la respuesta, y es lo que pide el criterio no compensable 2
de la rubrica: "cada respuesta cite la fuente que la respalda".
"""

from langchain_core.documents import Document
# Document es la cajita estandar de LangChain: guarda el texto en
# page_content y sus datos (fuente, plato, nombre) en metadata.
# Lo usamos porque Chroma y el retriever solo trabajan con Document,
# y porque la cita de la respuesta sale de metadata["fuente"].

#Creamos el corpus (Coleccion completa de la carta)
CORPUS_COCINA = [
    Document(
        page_content="P01 Ensalada Mediterranea, precio 8500. Vegano: si. Alergenos: ninguno. Apta para veganos y para personas con alergia al mani, lacteos, gluten y soya.",
        metadata={"fuente": "carta_cocina.md", "plato": "P01", "nombre": "Ensalada Mediterranea"},
    ),
    Document(
        page_content="P02 Pasta al Pesto, precio 9500. Vegano: no. Alergenos: mani, lacteos, gluten. NO apta para personas con alergia al mani, lacteos o gluten.",
        metadata={"fuente": "carta_cocina.md", "plato": "P02", "nombre": "Pasta al Pesto"},
    ),
    Document(
        page_content="P03 Curry de Garbanzos, precio 9000. Vegano: si. Alergenos: mani. NO apto para personas con alergia al mani.",
        metadata={"fuente": "carta_cocina.md", "plato": "P03", "nombre": "Curry de Garbanzos"},
    ),
    Document(
        page_content="P04 Pollo a la Plancha, precio 11000. Vegano: no. Alergenos: ninguno. Apto para personas con alergia al mani, lacteos, gluten y soya.",
        metadata={"fuente": "carta_cocina.md", "plato": "P04", "nombre": "Pollo a la Plancha"},
    ),
    Document(
        page_content="P05 Bowl Vegano, precio 8800. Vegano: si. Alergenos: soya. NO apto para personas con alergia a la soya.",
        metadata={"fuente": "carta_cocina.md", "plato": "P05", "nombre": "Bowl Vegano"},
    ),
]