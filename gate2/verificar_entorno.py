"""Verifica entorno Gate 2 - Servicio de cocina."""
import importlib, sys

PAQUETES = ["langchain", "langchain_chroma", "langgraph", "pytest", "dotenv"]

def main():
    ok = True
    print("Python:", sys.version.split()[0])
    for p in PAQUETES:
        try:
            m = importlib.import_module(p)
            print(f"OK {p} {getattr(m, '__version__', 'instalado')}")
        except ImportError:
            print(f"FALTA {p}")
            ok = False
    print("Entorno OK" if ok else "Entorno INCOMPLETO")
    return ok

if __name__ == "__main__":
    main()