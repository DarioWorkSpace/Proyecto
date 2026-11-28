from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
#pip install langchain-chroma chromadb (se instala en el entorno virtual)
#pip install "langchain-chroma==1.1.0" "chromadb==1.5.9" (instalar el chroma)
from langchain_chroma import Chroma 
load_dotenv()

embedding = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

try:
    vector = embedding.embed_query("Hola, cómo estás?")
    vector2 = embedding.embed_query("Qué tal, cómo va todo?")
except Exception as error:
    mensaje = str(error)
    if "429" in mensaje or "RESOURCE_EXHAUSTED" in mensaje:
        print("Límite de peticiones alcanzado.")
    else:
        print("No se pudo generar el embedding:", mensaje)

# print("Dimension: ", len(vector))
print("Primeros valores: ", vector)
print("*****")
# print("Dimension: ", len(vector2))
# print("Primeros valores: ", vector2[:5])

#Inicializando el vector store
vector_store = Chroma(
    collection_name="ejemplo_rag", #Si yo no le doy un nombre por defecto se va a llamar langchain
    embedding_function=embedding,
    persist_directory="./chroma_db" #Ahi se meten los vectores
)
#Agrega un fragmento de texto (chunk) a mi vector_store
#Cuando se usa una vez, debemos comentar para que no ingrese a la coleccion el mismo texto

#vector_store.add_texts(["El cliente realiza hasta 3 intentos en caso de error de red"])

#To do: Agregar un documento completo

datos = vector_store.get() #obtengo mi coleccion completa
print("IDs almacenados: ", datos["ids"])
print("Texto guardados: ", datos["documents"])

#Consulta/Busqueda
consulta="¿Que ocurre si mi red falla?"
documentos_recuperados = vector_store.similaritary_search(consulta, k=2) #K=2 es que recupere dos documentos

for doc in documentos_recuperados:
    print("Contenido encontrado: ",doc.page_content)