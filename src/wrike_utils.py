import os
import requests
from dotenv import load_dotenv

dotenv_path = os.path.join(os.path.dirname(__file__), "..", "config", ".env")
load_dotenv(dotenv_path)

TOKEN = os.environ.get("WRIKE_TOKEN")
headers = {
    "Authorization": f"Bearer {TOKEN}"
}

#Verifica conexión con Wrike
def probar_conexion_wrike():
    headers = {
        "Authorization": f"Bearer {TOKEN}"
    }
    response = requests.get("https://www.wrike.com/api/v4/contacts", headers=headers)
    return response.status_code == 200


#Busca carpeta por nombre (título parcial)
def buscar_por_nombre(name):
    url = "https://www.wrike.com/api/v4/folders"
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"❌ Error al obtener carpetas: {response.status_code}")
        return None

    for folder in response.json().get("data", []):
        if name.lower() in folder.get("title", "").lower():
            return folder["id"]
    return None

#Busca carpeta por título exacto y opcionalmente por padre
def get_folder_id(title, parent_id=None):
    url = "https://www.wrike.com/api/v4/folders"
    params = {"title": title}
    response = requests.get(url, headers=headers, params=params)
    for folder in response.json().get("data", []):
        if parent_id is None or parent_id in folder.get("parentIds", []):
            return folder["id"]
    return None

#Lista títulos de tareas dentro de una carpeta
def listar_tareas_en_carpeta(nombre_carpeta):
    folder_id = get_folder_id(nombre_carpeta)
    if not folder_id:
        print(f"❌ Carpeta '{nombre_carpeta}' no encontrada.")
        return []

    url_tasks = f"https://www.wrike.com/api/v4/folders/{folder_id}/tasks"
    response = requests.get(url_tasks, headers=headers)
    return [task["title"] for task in response.json().get("data", [])]

#Crea una tarea en una carpeta específica
def create_task_in_folder(folder_id, title, description):
    url = f"https://www.wrike.com/api/v4/folders/{folder_id}/tasks"
    data = {
        "title": title,
        "description": description
    }
    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 200:
        print(f"✅ Tarea creada: {title}")
        return True
    else:
        print(f"❌ Error al crear tarea: {title} - {response.text}")
        return False

#Crea tareas desde archivo de rutas
def crear_tareas_desde_txt(obtener_rutas_archivos, archivo_fuente="../docs/archivos_modificados.txt", archivo_salida="../docs/Control_de_Clases.txt"):
    base_path = os.path.abspath(os.path.dirname(__file__))
    ruta_txt = os.path.normpath(os.path.join(base_path, archivo_fuente))
    ruta_salida = os.path.normpath(os.path.join(base_path, archivo_salida))


    rutas = obtener_rutas_archivos(ruta_txt)
    tareas_existentes = set(listar_tareas_en_carpeta("Control de Clases"))

    archivos_excluidos = {
        "Program.cs", "Startup.cs", "AssemblyInfo.cs", "appsettings.json",
        "web.config", "launchSettings.json"
    }
    extensiones_excluidas = {".csproj", ".sln", ".config", ".json"}

    nuevas_tareas = []

    for ruta in rutas:
        nombre_archivo = os.path.basename(ruta)

        #  Ignorar archivos irrelevantes
        if nombre_archivo in archivos_excluidos or any(nombre_archivo.endswith(ext) for ext in extensiones_excluidas):
            print(f" Archivo ignorado: {nombre_archivo}")
            continue

        # ⚠️ Evitar duplicados
        if nombre_archivo in tareas_existentes:
            print(f"⚠️ Tarea ya existe: {nombre_archivo}")
            continue

        descripcion = f"Ruta TFS: $/Bifurcaciones SARH/{ruta}"
        nuevas_tareas.append((nombre_archivo, descripcion))
        print(f"✅ Tarea registrada: {nombre_archivo}")

    # Exportar tareas nuevas
    if nuevas_tareas:
        with open(ruta_salida, "w", encoding="utf-8") as f:
            for nombre, desc in nuevas_tareas:
                f.write(f"Tarea: {nombre}\nDescripción: {desc}\n\n")
        print(f"📄 {len(nuevas_tareas)} tareas exportadas a {archivo_salida}")
    else:
        print("No hay tareas nuevas para registrar.")
