import os
from dotenv import load_dotenv

from wrike_utils import crear_tareas_desde_txt, probar_conexion_wrike
from tfs import obtener_rutas_archivos



BASE_PATH = os.path.abspath(os.path.dirname(__file__))
dotenv_path = os.path.join(BASE_PATH, "..", "config", ".env")
load_dotenv(dotenv_path)



ARCHIVOS_MODIFICADOS_PATH = os.path.join(BASE_PATH, "src", "archivos_modificados.txt")
# ESTRUCTURA_PATH = os.path.join(BASE_PATH, "src", "estructura.txt")

def main():
    """
    # Punto de entrada principal del script.
    # - Obtiene rutas de archivos modificados desde TFS.
    # - Genera tareas en Wrike a partir de esas rutas.
    # """
    print(f"📄 Archivo de modificados: {ARCHIVOS_MODIFICADOS_PATH}")
    
    crear_tareas_desde_txt(
    obtener_rutas_archivos,
    archivo_fuente="../docs/archivos_modificados.txt",
    archivo_salida="../docs/Control_de_Clases.txt"
)

  

    if probar_conexion_wrike():
        print("✅ Conexión con Wrike exitosa.")
    else:
        print("❌ Falló la conexión con Wrike.")


if __name__ == "__main__":
    main()
