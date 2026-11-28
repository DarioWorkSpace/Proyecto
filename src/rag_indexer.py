from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

load_dotenv()

def verificar_integridad(chunks, corpus_original):
    #Recorrer todos los chunks con su índice (i), quitamos espacios/saltos de línea
    #Guardo lista de posiciones de cualquier fragmento que haya quedado en blanco
    vacios = [i for i, c in enumerate(chunks) if not c.page_content.strip()]

    #Extraigo el texto plano de cada objeto, lista
    textos = [c.page_content for c in chunks]

    #lista1 = ["manzana", "pera", "manzana", "uvas"]
    #set1 = ["manzana", "pera", "uvas"]

    #Set/Conjunto es una lista de valores únicos
    #Convierto la lista de textos en un set (para eliminar repetidos automáticamente), 
    # y si la longitud es distinta a la original significa que tenemos chunks iguales

    hay_duplicados = len(textos) != len(set(textos))
    if vacios:
        raise ValueError(f"Se detectaron chunks vacíos en los índices: {vacios}")
    if hay_duplicados:
        print("Advertencia: Se detectaron chunks duplicados en el corpus.")

    #Sumar el total de caracteres de todos los chunks generados vs. el total de caracteres del corpus original
    total_chars_chunks = sum(len(c.page_content) for c in chunks)
    total_chars_corpus = sum(len(d) for d in corpus_original)
    print(f"Integridad OK | Chunks: {len(chunks)} | Caracteres (corpus/chunks): {total_chars_corpus}/{total_chars_chunks}")

#Recibir un texto, dividirlo, calcular el embedding (transforma frase a vectores) y guardar en mi vector store
def indexar_corpus(corpus, persist_directory, chunk_size=200, chunk_overlap=30, es_documento=False):
    #Dividir en fragmentos más pequeños corpus/texto
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    if not es_documento:
        #Division
        #chunks = splitter.create_documents(texts=corpus, metadatas=[{"origen": "manual_pdf", "pagina": 2}])
        chunks = splitter.create_documents(corpus) #create_documents: me permite agregar metadatos
    else:
        chunks = splitter.split_documents(corpus)


    #verificar_integridad(chunks, corpus)

    #Embeddings
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

    #Vector Store (si recibe id actualiza los que ya lleva y los que no los crea)
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
        #ids=["id1","id2"]
    )

    #Lo devolvemos por si llegaramos a necesitarlo
    return vector_store

#Funcion que abre/carga la carpeta existente del disco para llerlo. No gasto tokens.
def cargar_vectorstore(persist_directory):
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    return Chroma(persist_directory=persist_directory, embedding_function=embeddings)

def eliminar_por_ids(vectorstore, ids_a_borrar):
    vectorstore.delete(ids=id)

def agregar_documentos(vectorstore, nuevos_textos, prefijo_id, chunk_size=200, chunk_overlap=30):
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    nuevo_chunks = splitter.create_documents(nuevos_textos) #Listas de los fragmentos

    #Crear los ids
    ids_nuevos = [f"{prefijo_id}_{id}" for i in range(len(nuevo_chunks))] #["doc_0", "doc_1", "doc_2"]
    #ids_nuevos = []
    #for i in range(len(nuevo_chunks)):
    #   ids_nuevos.append(f"{prefijo_id}_{i}")

    verificar_integridad(nuevo_chunks, nuevos_textos)

    try:
        vectorstore.add_documents(ids=ids_nuevos, documents=nuevo_chunks)
        print(f"")
    except Exception as error:
        print("Error al agregar los nuevos documentos: ", error)

# 0 a 1 es la comparacion de vectores al momento de consultar
def buscar_similares(vectorstore, pregunta, k=3):
    #El modelo (Gemini) se encarga unicamente de hacer la traduccion de la pregunta a vectores numericos (gasta tokens)
    #Chroma se encarga de regresarme la lista con los chunks más parecidos
    #Chroma mide la distancia Euclidiana (L2). Entre más bajo sea el número, más cercano es el significado. 0.0
    resultados = vectorstore.similarity_search( #with_score regresa también la distancia euclidiana
        query=pregunta, #Gastamos tokens en traducir la pregunta a un vector numerico
        k=k #La cantidad de chunks que quiero que regrese
    )

    #Iterar para imprimir los resultados

    #resultados = [ {"page_content": "CONTENIDO DEL CHUNK", "metadata": {"fuente": "documento.pdf"}}, {}, {} ]

    #iterar para imprimir todos los resultados
    #esultados_optimizados=[]
    for i, (doc,score) in enumerate(resultados, start=1):
        print(f"Resultado {i} Distancia (score): {score:.4f}")
        print(f"Contenido: {doc.page_content}")
        # Condicionamos al modelo para que nos de respuestas similares menos a 0.53, es decir mas cerca de lo parecido
        # if(score < .53):
        #     resultados_optimizados.append(resultados[i-1])
        if doc.metadata:
            print(f"Metadata: {doc.metadata}")

    # return resultados_optimizados
    return resultados

def formatear_contexto(chunks_recuperados):
    lineas = []
    citas = {}
    """
    chunks_recuperados = [
        {
            "page_content": "El usuario puede iniciar 3 veces sesión",
            "metadata": {
                "fuente": "manual_de_usuario.txt",
                "fecha": "2026-11-13"
                }
            },
        {},
        {}
    ]
    """


    for i, doc in enumerate(chunks_recuperados, start=1):
        #Si el chunk no se indexó con metadata["fuente"], devolverá "desconocida"
        fuente = doc.metadata.get("fuente", "desconocida") #"manual_de_usuario.txt"
        lineas.append(f"[{i}] {doc.page_content}") #[1] "Elusuario puede iniciar 3 veces sesión"
        citas[i] = fuente #{1: "manual_de_usuario.txt"}
    contexto = "\n\n".join(lineas)
    return contexto, citas

def  inspeccionar_chunks(vectorestore):
    datos=vectorestore.get()
    #datos["ids"], datos["documents"], datos["metadatas"]
    total = len(datos["ids"])
    print(f"--- INVENTARIO DE CHUNKS EN CHROMA (Total: {total})---")

    # [ (8cbaea9-00b4-4e32-9f14-39a02ecee0fc, "Se reintenta 3 veces", {"fuente": "manual_de_usuario.txt"}, ...]
    for i, (chunk_id, texto, meta) in enumerate(zip(datos["ids"], datos["documents"], datos["metadatas"]), start=1):
        print(f"[{i}] ID: {chunk_id}")
        print(f"Fuente/Meta: {meta}")
        resumen = texto.replace("\n", " ")[:100] #Quita los saltos de línea y obten solo los primeros 100 caracteres
        print(f"Contenido: {resumen}...")

if __name__ == "__main__":
    CARPETA_DB = "vectorstore_ejemplo"
    # corpus = [
    #     "El cliente reintenta hasta 3 veces ante un TimeoutError, con espera creciente.",
    #     "El costo de cada llamada se calcula a partir de totalTokenCount.",
    #     "Las pruebas unitarias del cliente usan mocks y corren en menos de un segundo.",
    # ]

    # #Comentar esta linea para no indexar siempre ==============================>
    # #indexar_corpus(corpus=corpus, persist_directory=CARPETA_DB, chunk_size=250, chunk_overlap=35)

    # vs = cargar_vectorstore(CARPETA_DB) #Carga carpeta para poder consultarlo o actualizarla mas adelante
    # print("Chunks indexados: ",vs._collection.count()) #Chunks indexados

    # #eliminar_por_ids(["579517b3-b962-4d38-aaae-def944b4e486"])
    # nueva_politica = ["Los envios internacionales tienen un tiempo estimado de entrega de 15 a 20 dias habiles."]
    # #agregar_documentos(vs, nueva_politica, "doc_nuevo", 150, 20)
    # agregar_documentos(
    #     vectorstore=vs,
    #     nuevos_textos=nueva_politica,
    #     prefijo_id="doc_nuevo",
    #     chunk_size=150,
    #     chunk_overlap=20
    # )

    # datos = vs.get()
    # print("IDs almacenados: ", datos["ids"])
    # print("Chunks almacenados: ", datos["documents"])

    vs = cargar_vectorstore(CARPETA_DB)
    # pregunta = "¿Que hace el sistema cuando hay un fallo de red o tiempo de espera?"

    # chunks_recuperados = buscar_similares(vs, pregunta, k=2)
    # #K es la cantidad de chunks que empatan con el resultado / al poner K1 te dara una respuesta en ves de 2
    # retriever = vs.as_retriever(search_kwargs={"k":2}) #Adapta lo que tenia en chrome para poder utilizarlo en langchain
    # #Ventaja principal: Cadena o agente |
    # resultados = retriever.invoke("¿Cuánto tarda un envío en el mismo país?")
    # for r in resultados:
    #     print(r.page_content)

    #Instalacion adicional si queremos leer pdf, docs, etc...
    with open("manual_de_usuario.txt", "r", encoding="utf-8") as f: #r: read, a: append, w: write
        contenido = f.read()
    #Poner fecha con un datetime.now() la profe lo puso asi para simplificar
    documentos = [Document(page_content=contenido, metadata={"fuente": "manual_de_usuario.txt", "fecha": "2026-11-13"})]

    indexar_corpus(documentos, CARPETA_DB, es_documento=True)

    datos = vs.get()
    print("IDs almacenados: ", datos["ids"])
    print("Chunks almacenados: ", datos["documents"])

    retriever = vs.as_retriever(search_kwargs = {"k": 2})
    chunks_recuperados = retriever.invoke("¿Cuantos reintentos tengo ante un error?")
    contexto, citas = formatear_contexto(chunks_recuperados)
    print("---CONTEXTO FORMATEADO---")
    print(contexto)
    print("---DICCIONARIO DE CITAS---")
    print(citas)

    inspeccionar_chunks(vs)

    #consulta: "Cuáles son los errores de credenciales inválidas?"
    #ids_relevantes = {"a4bc644f-ffa9-4219-94b2-5fd7cff818be"}

"""
##Estructura de de la vectore store##
    Colecciones (Llamado langchain por defecto)
        Chunks (separaciones del texto)
            id (identificador)
            vectores (coordenadas numericas)
"""


