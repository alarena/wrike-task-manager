import os

def obtener_rutas_archivos(ruta_archivo, mostrar=False):
    """
    Extrae rutas de archivos desde un archivo de texto codificado en UTF-16.
    Solo considera líneas que comienzan con 'Archivo:'.

    Parámetros:
    - ruta_archivo (str): Ruta al archivo de entrada.
    - mostrar (bool): Si es True, imprime cada ruta encontrada.

    Retorna:
    - List[str]: Lista de rutas extraídas.
    """
    rutas = []

    if not os.path.exists(ruta_archivo):
        print(f"❌ Archivo no encontrado: {ruta_archivo}")
        return rutas

    try:
        with open(ruta_archivo, encoding='utf-16') as f:
            for linea in f:
                if linea.startswith("Archivo:"):
                    archivo = linea.replace("Archivo:", "").strip()
                    rutas.append(archivo)
                    if mostrar:
                        print(f"📄 {archivo}")
    except UnicodeDecodeError:
        print("⚠️ Error de codificación. Verifica si el archivo está en UTF-16.")

    return rutas
