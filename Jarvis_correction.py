import datetime
import json
import os
import random
import subprocess
import wikipedia
import re
from difflib import get_close_matches

voz_activa = True
modo_manos_libres = False
modo_conversacion = True
rol = "amigo"

nivel_jarvis = 1
experiencia = 0

# ---------------- MEMORIA ----------------

try:
    with open("memoria.json", "r") as f:
        memoria = json.load(f)
except:
    memoria = {}

nombre = memoria.get("nombre", "usuario")
personalidad = memoria.get("personalidad", "formal")
gustos = memoria.get("gustos", {})
aprendizaje = memoria.get("aprendizaje", {})
progreso_programacion = memoria.get("progreso_programacion", {"nivel": 1})
datos_personales = memoria.get("datos_personales", {})

def guardar_memoria():
    memoria["nombre"] = nombre
    memoria["personalidad"] = personalidad
    memoria["gustos"] = gustos
    memoria["aprendizaje"] = aprendizaje
    memoria["progreso_programacion"] = progreso_programacion
    memoria["datos_personales"] = datos_personales

    with open("memoria.json", "w") as f:
        json.dump(memoria, f)

# ---------------- VOZ ----------------

def hablar(texto):
    print(f"Jarvis ({rol}): {texto}")

    if voz_activa:
        try:
            os.system(f'termux-tts-speak -l es "{texto}"')
        except:
            pass

# ---------------- ESCUCHAR ----------------

def escuchar():
    try:
        resultado = subprocess.check_output(
            ["termux-speech-to-text"]
        ).decode("utf-8").lower()

        print(f"{nombre}:", resultado)

        return resultado

    except:
        return ""

# ---------------- EXPERIENCIA ----------------

def ganar_exp():

    global experiencia, nivel_jarvis

    experiencia += 1

    if experiencia >= 5:

        nivel_jarvis += 1

        experiencia = 0

        hablar(f"He subido a nivel {nivel_jarvis}")

# ---------------- ENTRETENIMIENTO ----------------

chistes = [
"¿Por qué la computadora fue al doctor? Porque tenía un virus.",
"¿Qué hace una abeja en el gimnasio? Zum-ba.",
"¿Qué le dice un bit al otro bit? Nos vemos en el bus."
]

datos_curiosos = [
"Los pulpos tienen tres corazones.",
"El espacio es completamente silencioso.",
"Un día en Venus dura más que un año en Venus."
]

preguntas_juego = [
"¿Prefieres volar o ser invisible?",
"¿Prefieres vivir en Marte o bajo el mar?",
"¿Prefieres nunca dormir o nunca comer?"
]

# ---------------- EMOCIONES ----------------

def detectar_emocion(texto):

    if "triste" in texto:
        return "triste"

    if "feliz" in texto:
        return "feliz"

    return None

# ---------------- SALUDOS ----------------

def respuesta_hola():

    saludos = {

        "formal": [f"Hola {nombre}", "Saludos"],
        "divertido": [f"¡Qué onda {nombre}!", "¡Hey!"],
        "gracioso": ["Holaaa 😎", "¡Ey ey ey!"],
        "profesor": ["Hola estudiante"],
        "hacker": ["Acceso concedido"],
        "anime": ["Konichiwa"]

    }

    return random.choice(saludos.get(personalidad, [f"Hola {nombre}"]))

# ---------------- WIKIPEDIA ----------------

wikipedia.set_lang("es")

def buscar_fecha(pregunta):

    try:

        resultados = wikipedia.search(pregunta, results=1)

        if resultados:

            resumen = wikipedia.summary(resultados[0], sentences=2)

            return resumen

        return "No encontré información"

    except:

        return "Error en la búsqueda"

# ---------------- AUTOCORRECTOR ----------------

def autocorregir(texto):

    palabras = texto.split()

    corregidas = []

    for palabra in palabras:

        coincidencia = get_close_matches(
            palabra,
            ["si","no","hola"],
            n=1,
            cutoff=0.8
        )

        if coincidencia:
            corregidas.append(coincidencia[0])
        else:
            corregidas.append(palabra)

    return " ".join(corregidas)

# ---------------- APPS ----------------

apps_disponibles = {

"youtube":"com.google.android.youtube",
"whatsapp":"com.whatsapp",
"tiktok":"com.zhiliaoapp.musically",
"spotify":"com.spotify.music",
"roblox":"com.roblox.client"

}

# ---------------- PANEL ESTADO ----------------

def estado():

    hablar(f"""
Nombre: {nombre}
Personalidad: {personalidad}
Nivel IA: {nivel_jarvis}
Aprendizajes: {len(aprendizaje)}
Gustos guardados: {len(gustos)}
""")

# ---------------- INICIO ----------------

hablar(f"Hola {nombre}, soy Jarvis y estoy listo")

while True:

    if modo_manos_libres:
        comando = escuchar()
    else:
        comando = input(f"{nombre}: ").lower()

    comando = autocorregir(comando)

# ---------------- EMOCIONES ----------------

    emocion = detectar_emocion(comando)

    if emocion == "triste":

        hablar("Lo siento. ¿Quieres hablar?")

        continue

# ---------------- ENTRETENIMIENTO ----------------

    if "chiste" in comando or "cuenta un chiste" in comando:

        hablar(random.choice(chistes))

        continue

    if "dato curioso" in comando:

        hablar(random.choice(datos_curiosos))

        continue

    if "pregunta" in comando:

        hablar(random.choice(preguntas_juego))

        continue

# ---------------- ESTADO ----------------

    if "estado del sistema" in comando:

        estado()

        continue

# ---------------- CONTROL VOZ ----------------

    if "jarvis silencio" in comando:

        voz_activa = False

        continue

    if "jarvis activa voz" in comando:

        voz_activa = True

        continue

# ---------------- SALIR ----------------

    if comando in ["salir","adios","cerrar jarvis"]:

        hablar("Hasta luego")

        break

# ---------------- SALUDO ----------------

    if "hola" in comando:

        hablar(respuesta_hola())

        continue

# ---------------- HORA ----------------

    if "hora" in comando:

        hablar(datetime.datetime.now().strftime("La hora es %H:%M"))

        continue

# ---------------- FECHA ----------------

    if "fecha" in comando:

        hablar(datetime.datetime.now().strftime("Hoy es %d/%m/%Y"))

        continue

# ---------------- GUSTOS ----------------

    if "me gusta" in comando:

        gusto = comando.replace("me gusta","").strip()

        categoria = input("categoria: ").lower()

        if categoria not in gustos:

            gustos[categoria] = []

        gustos[categoria].append(gusto)

        guardar_memoria()

        hablar("Gusto guardado")

        continue

    if "mis gustos" in comando or "que me gusta" in comando:

        if gustos:

            for c,l in gustos.items():

                hablar(f"{c}: {', '.join(l)}")

        else:

            hablar("No tengo gustos guardados")

        continue

# ---------------- MEMORIA PERSONAL ----------------

    if comando.startswith("recuerda que"):

        dato = comando.replace("recuerda que","").strip()

        datos_personales[str(len(datos_personales))] = dato

        guardar_memoria()

        hablar("Lo recordaré")

        continue

    if "que recuerdas de mi" in comando:

        if datos_personales:

            for d in datos_personales.values():

                hablar(d)

        else:

            hablar("Aún no recuerdo nada sobre ti")

        continue

# ---------------- BUSQUEDA ----------------

    if "busca" in comando or "quien es" in comando:

        hablar(buscar_fecha(comando))

        continue

# ---------------- APRENDIZAJE ----------------

    if comando in aprendizaje:

        hablar(aprendizaje[comando])

        continue

    if modo_conversacion:

        hablar("No sé responder eso")

        nueva = input("¿Qué debería decir? ")

        aprendizaje[comando] = nueva

        guardar_memoria()

        ganar_exp()

        hablar("Aprendido")