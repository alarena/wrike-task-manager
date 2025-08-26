import os
import re

# Explora el proyecto y detecta clases útiles en archivos .cs
def explorar_proyecto(ruta_base):
    """
    Recorre la ruta base y devuelve una lista de clases encontradas.
    Cada clase es un dict con nombre y ruta relativa.
    """
    clases_encontradas = []

    for root, _, files in os.walk(ruta_base):
        for file in files:
            if file.endswith(".cs") and es_clase_util(file):
                ruta_relativa = os.path.relpath(os.path.join(root, file), ruta_base)
                clases_encontradas.append({
                    "nombre": file.replace(".cs", ""),
                    "ruta": ruta_relativa
                })

    return clases_encontradas

#Extrae nombres de proyectos desde estructura visual tipo tree
def obtener_proyectos(estructura_txt):
    proyectos = []
    with open(estructura_txt, "r", encoding="utf-8") as f:
        for linea in f:
            if linea.startswith(("├───", "└───")):
                nombre = linea.split("───")[-1].strip()
                proyectos.append(nombre)
    return proyectos

#Filtra clases irrelevantes por nombre
def es_clase_util(nombre_archivo):
    excluidos = ["Program.cs", "Startup.cs", "AssemblyInfo.cs"]
    return nombre_archivo.endswith(".cs") and not any(ex in nombre_archivo for ex in excluidos)

#Extrae rutas relevantes desde archivo tipo tree.txt
def extraer_rutas_desde_tree(tree_txt, archivo_salida):
    carpetas_permitidas = [
        "Controllers", "Models", "Services", "Interfaces", "Validators", "Helpers",
        "Repositories", "Areas", "Data", "Clases", "Utils", "Pages", "Modals", "FigloDafi"
    ]
    carpetas_excluidas = [
        "bin", "obj", ".vs", "node_modules", "wwwroot", "Properties", "Connected Services",
        "__pycache__", ".git", ".vscode", "Migrations", "Test", "Tests"
    ]

    rutas = []
    pila = []

    try:
        with open(tree_txt, "r", encoding="utf-8") as f:
            for linea in f:
                linea = linea.rstrip()
                nivel = linea.count("│") + linea.count(" ") // 4
                if "───" in linea:
                    nombre = linea.split("───")[-1].strip()
                    if nivel < len(pila):
                        pila = pila[:nivel]
                    pila.append(nombre)

                    ruta_relativa = os.path.join(*pila)

                    if any(ex in ruta_relativa for ex in carpetas_excluidas):
                        continue
                    if nombre in carpetas_permitidas:
                        rutas.append(ruta_relativa)
                        print(f"Ruta agregada: {ruta_relativa}")

        with open(archivo_salida, "w", encoding="utf-8") as f_out:
            for ruta in rutas:
                f_out.write(ruta + "\n")

        print(f"✅ Rutas extraídas desde tree: {archivo_salida}")
    except Exception as e:
        print(f"❌ Error procesando tree.txt: {e}")

# Lee rutas desde archivo txt y las convierte en absolutas
def leer_txt(ruta_txt):
    carpetas = []
    base_dir = os.path.dirname(__file__)
    try:
        with open(ruta_txt, "r", encoding="utf-8") as f:
            for linea in f:
                linea = linea.strip()
                if linea and not linea.endswith(".cs"):
                    ruta_absoluta = os.path.abspath(os.path.join(base_dir, linea))
                    carpetas.append(ruta_absoluta)
        return carpetas
    except Exception as e:
        print(f"❌ Error leyendo {ruta_txt}: {e}")
        return []

# Genera archivo txt con carpetas relevantes encontradas
def generar_txt_de_carpetas(ruta_base, archivo_salida):
    carpetas_permitidas = ["Controllers", "Models", "Services", "Interfaces", "Validators", "Helpers", "Repositories"]
    rutas = []

    for root, dirs, _ in os.walk(ruta_base):
        for carpeta in dirs:
            if carpeta in carpetas_permitidas:
                ruta_relativa = os.path.relpath(os.path.join(root, carpeta), start=ruta_base)
                rutas.append(ruta_relativa)

    with open(archivo_salida, "w", encoding="utf-8") as f:
        for ruta in rutas:
            f.write(ruta + "\n")

    print(f"✅ Archivo generado: {archivo_salida}")

# Limpia rutas excluyendo carpetas irrelevantes
def limpiar_rutas(rutas):
    carpetas_excluidas = ["bin", "obj", "runtimes", "lib", "native", "net5.0", "netcoreapp3.1", "Release", "Debug"]
    carpetas_permitidas = ["Controllers", "Models", "Services", "Interfaces", "Validators", "Helpers", "Repositories"]

    rutas_limpias = []
    for ruta in rutas:
        partes = os.path.normpath(ruta).split(os.path.sep)
        if any(ex in partes for ex in carpetas_excluidas):
            continue
        if any(per in partes for per in carpetas_permitidas):
            rutas_limpias.append(os.path.normpath(ruta))

    return rutas_limpias

# Validadores de carpetas
def carpeta_valida(ruta):
    carpetas_excluidas = ["bin", "obj", "runtimes", "lib", "native", "net5.0", "netcoreapp3.1", "Release", "Debug"]
    return not any(ex in ruta for ex in carpetas_excluidas)

def carpeta_relevante(ruta):
    carpetas_permitidas = ["Controllers", "Models", "Services", "Interfaces", "Validators", "Helpers", "Repositories"]
    partes = os.path.normpath(ruta).split(os.path.sep)
    return any(nombre in partes for nombre in carpetas_permitidas)

# Busca clases en archivos .cs dentro de rutas dadas
def encontrar_clases_en_carpetas(rutas):
    clases = []
    patron_clase = re.compile(r'\b(class|interface|struct)\s+(\w+)', re.IGNORECASE)

    for ruta in rutas:
        for root, _, files in os.walk(ruta):
            for file in files:
                if file.endswith(".cs"):
                    ruta_archivo = os.path.join(root, file)
                    try:
                        with open(ruta_archivo, "r", encoding="utf-8", errors="ignore") as f:
                            contenido = f.read()
                            coincidencias = patron_clase.findall(contenido)
                            for tipo, nombre_clase in coincidencias:
                                clases.append({
                                    "nombre": nombre_clase,
                                    "tipo": tipo,
                                    "ruta": os.path.relpath(ruta_archivo)
                                })
                    except Exception as e:
                        print(f"❌ Error leyendo {ruta_archivo}: {e}")
    return clases
