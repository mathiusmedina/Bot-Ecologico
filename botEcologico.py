# bot.py
# -*- coding: utf-8 -*-
import discord
from discord.ext import commands
from difflib import get_close_matches
import re

# =========================
# ⚠️ PON TU TOKEN ACÁ
# =========================
TOKEN = "tu token"

# ---------- Utils ----------
def norm(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^\w\sáéíóúüñ]", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s

def closest_key(query: str, keys, cutoff=0.6):
    query = norm(query)
    matches = get_close_matches(query, [norm(k) for k in keys], n=1, cutoff=cutoff)
    if matches:
        # devolver la key original (no normalizada)
        normalized_to_original = {norm(k): k for k in keys}
        return normalized_to_original[matches[0]]
    return None

# =========================
# 📦 Base de conocimiento
# =========================

# 1) Manualidades (reutilización de plásticos)
MANUALIDADES = {
    "botella de plástico": {
        "titulo": "Maceta auto-riego con botella PET",
        "materiales": ["1 botella PET (1.5L)", "Tijeras o cúter", "Cuerda o mecha de algodón", "Tierra + planta/semillas"],
        "pasos": [
            "Corta la botella a la mitad.",
            "Haz un agujero en la tapa y pasa la mecha de algodón.",
            "Llena la parte inferior con agua.",
            "Coloca la parte superior invertida con tierra y planta; la mecha mantendrá la humedad."
        ],
        "dificultad": "Fácil",
        "tiempo": "15–20 min",
        "tip": "Decora con pintura acrílica o washi tape. Si usas PET transparente, evita sol directo fuerte."
    },
    "tapones": {
        "titulo": "Posavasos/alfombrilla con tapones",
        "materiales": ["Tapones plásticos", "Silicona caliente o pegamento fuerte", "Base de cartón/foam (opcional)"],
        "pasos": [
            "Ordena los tapones por tamaño/colores.",
            "Pega formando un círculo o hexágono compacto.",
            "Refuerza bordes con más pegamento.",
            "Deja secar y ¡listo!"
        ],
        "dificultad": "Muy fácil",
        "tiempo": "10–15 min",
        "tip": "Combina colores para patrones bonitos; añade corcho abajo para antideslizante."
    },
    "envase de detergente": {
        "titulo": "Organizador con asa",
        "materiales": ["Envase plástico grande (detergente/suavizante)", "Marcador", "Tijeras/cúter", "Lija fina (opcional)"],
        "pasos": [
            "Dibuja una boca amplia en el costado opuesto al asa.",
            "Corta con cuidado, redondea esquinas.",
            "Lija bordes para evitar rebabas.",
            "Usa para guardar pinzas, herramientas o juguetes."
        ],
        "dificultad": "Fácil",
        "tiempo": "10–20 min",
        "tip": "Lava bien el envase y deja secar antes de trabajar."
    },
}

# sinónimos para manualidades
MANU_ALIAS = {
    "botella": "botella de plástico",
    "botella plastico": "botella de plástico",
    "botella pet": "botella de plástico",
    "tapón": "tapones",
    "tapas": "tapones",
    "envase detergente": "envase de detergente",
    "garrafa": "envase de detergente",
}

# 2) Clasificación de residuos
CLASIFICACION = {
    # plásticos
    "botella de plástico": {
        "categoria": "Reciclaje (Plástico PET)",
        "contenedor": "Amarillo (plásticos y latas)",
        "tip": "Aplástala y quita el tapón si tu municipio lo pide; limpia residuos de bebida."
    },
    "bolsa de plástico": {
        "categoria": "Reciclaje (Plástico)",
        "contenedor": "Amarillo",
        "tip": "Reutiliza cuando puedas; si está sucia de comida/aceite, puede ir a basura común."
    },
    "tetrabrik": {
        "categoria": "Reciclaje (Envases tipo brik)",
        "contenedor": "Amarillo",
        "tip": "Enjuaga y pliega para ahorrar espacio."
    },
    # papel/cartón
    "papel": {
        "categoria": "Reciclaje (Papel/Cartón)",
        "contenedor": "Azul",
        "tip": "Evita mojarlo o ensuciarlo con comida; servilletas sucias van a orgánico/basura."
    },
    "caja de cartón": {
        "categoria": "Reciclaje (Papel/Cartón)",
        "contenedor": "Azul",
        "tip": "Pliega las cajas para ahorrar espacio."
    },
    # vidrio
    "botella de vidrio": {
        "categoria": "Reciclaje (Vidrio)",
        "contenedor": "Verde",
        "tip": "Quita tapones/corchos; NO metas cerámica o espejos en el contenedor de vidrio."
    },
    "frascos de vidrio": {
        "categoria": "Reciclaje (Vidrio)",
        "contenedor": "Verde",
        "tip": "Enjuaga restos de comida."
    },
    # metales
    "lata de aluminio": {
        "categoria": "Reciclaje (Metal/Aluminio)",
        "contenedor": "Amarillo",
        "tip": "Aplasta para ahorrar espacio."
    },
    # orgánico
    "cáscara de plátano": {
        "categoria": "Orgánico/Compost",
        "contenedor": "Orgánico/Compost",
        "tip": "Excelente para compost casero."
    },
    "restos de comida": {
        "categoria": "Orgánico/Compost",
        "contenedor": "Orgánico/Compost",
        "tip": "Evita mezclar con plásticos o metales."
    },
    # punto limpio (peligrosos o especiales)
    "pilas": {
        "categoria": "Punto limpio (peligroso)",
        "contenedor": "Puntos de recogida específicos",
        "tip": "Nunca a la basura común; llévalas a contenedores de pilas en tiendas o puntos limpios."
    },
    "electrónicos": {
        "categoria": "Punto limpio (RAEE)",
        "contenedor": "Punto limpio/tiendas con recogida",
        "tip": "Aprovecha campañas de recogida de RAEE en tu ciudad."
    },
    # no reciclable
    "cerámica rota": {
        "categoria": "No reciclable",
        "contenedor": "Basura común",
        "tip": "Envuelve los trozos para evitar cortes."
    },
    "papel sucio de aceite": {
        "categoria": "No reciclable (o orgánico según municipio)",
        "contenedor": "Basura común / Orgánico",
        "tip": "Si es muy graso, va a común; si tu ciudad acepta, puede ir a orgánico."
    },
}

CLASIF_ALIAS = {
    "botella pet": "botella de plástico",
    "botella plastico": "botella de plástico",
    "brik": "tetrabrik",
    "tetra pak": "tetrabrik",
    "lata": "lata de aluminio",
    "cascara de platano": "cáscara de plátano",
    "baterias": "pilas",
    "electrodomesticos": "electrónicos",
    "vidrio": "botella de vidrio",
    "frasco de vidrio": "frascos de vidrio",
}

# 3) Descomposición (rangos aproximados)
DESCOMPOSICION = {
    "botella de plástico": {"tiempo": "≈ 450 años", "impacto": "Riesgo para fauna; microplásticos; alto volumen en océanos."},
    "bolsa de plástico": {"tiempo": "≈ 10–100 años", "impacto": "Se fragmenta en microplásticos; riesgo para fauna."},
    "lata de aluminio": {"tiempo": "≈ 80–200 años", "impacto": "Su reciclaje ahorra ~95% de la energía frente a producir aluminio nuevo."},
    "papel": {"tiempo": "≈ 2–6 semanas", "impacto": "Baja persistencia; reciclaje reduce tala y consumo de agua."},
    "caja de cartón": {"tiempo": "≈ 2–3 meses", "impacto": "Biodegradable; reciclar ahorra recursos."},
    "botella de vidrio": {"tiempo": "≈ miles de años (prácticamente no se degrada)", "impacto": "Inerte pero persistente; reciclar ahorra arena y energía."},
    "colilla de cigarro": {"tiempo": "≈ 1–5 años", "impacto": "Filtros con microplásticos y toxinas; muy contaminantes."},
    "cáscara de plátano": {"tiempo": "≈ 2–5 semanas", "impacto": "Ideal para compost; nutrientes al suelo."},
    "tetrabrik": {"tiempo": "≈ 30 años", "impacto": "Material compuesto; su reciclaje requiere separación industrial."},
    "pilas": {"tiempo": "No aplica (liberan metales pesados)", "impacto": "Altamente contaminantes; siempre a punto limpio."},
}

DECOMP_ALIAS = {
    "botella plastico": "botella de plástico",
    "botella pet": "botella de plástico",
    "cascara de platano": "cáscara de plátano",
    "lata": "lata de aluminio",
    "vidrio": "botella de vidrio",
    "carton": "caja de cartón",
    "brik": "tetrabrik",
    "tetra pak": "tetrabrik",
}

# =========================
# 🤖 Bot y comandos
# =========================

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='$', intents=intents, help_command=None)

@bot.event
async def on_ready():
    print("♻️ Bot eco conectado como", bot.user)

def resolve_item(query: str, dataset: dict, alias: dict):
    qn = norm(query)
    # alias exacto
    for k, v in alias.items():
        if norm(k) == qn:
            return v
    # coincidencia directa
    for k in dataset.keys():
        if norm(k) == qn:
            return k
    # aproximada
    ck = closest_key(query, list(dataset.keys()) + list(alias.keys()))
    if ck:
        return alias.get(ck, ck)
    return None

@bot.command()
async def ayuda(ctx):
    embed = discord.Embed(
        title="🌍 EcoBot – Ayuda",
        description=(
            "**$manualidad [objeto]** → Ideas DIY para reutilizar plástico.\n"
            "• Ej: `$manualidad botella`, `$manualidad tapones`\n\n"
            "**$clasificar [objeto]** → Te dice a qué contenedor va.\n"
            "• Ej: `$clasificar lata`, `$clasificar tetrabrik`\n\n"
            "**$descomposicion [objeto]** → Tiempo de degradación + impacto.\n"
            "• Ej: `$descomposicion botella de vidrio`"
        ),
        color=0x2ecc71
    )
    embed.set_footer(text="Tip: escribe objetos en singular. Si no reconoce, te sugiero el más parecido 😉")
    await ctx.send(embed=embed)

@bot.command()
async def manualidad(ctx, *, objeto: str):
    item = resolve_item(objeto, MANUALIDADES, MANU_ALIAS)
    if not item:
        # sugerencias
        sug = get_close_matches(norm(objeto), [norm(k) for k in MANUALIDADES.keys()], n=3, cutoff=0.5)
        sug_orig = []
        inv_map = {norm(k): k for k in MANUALIDADES.keys()}
        for s in sug:
            sug_orig.append(inv_map.get(s, s))
        txt_sug = (", ".join(sug_orig)) if sug_orig else "botella de plástico, tapones, envase de detergente"
        await ctx.send(f"No encontré manualidad para **{objeto}**. ¿Quizá quisiste decir: {txt_sug}?")
        return

    data = MANUALIDADES[item]
    embed = discord.Embed(
        title=f"🛠️ {data['titulo']}",
        description=f"**Objeto:** {item.capitalize()}",
        color=0x1abc9c
    )
    embed.add_field(name="Materiales", value="• " + "\n• ".join(data["materiales"]), inline=False)
    embed.add_field(name="Pasos", value="\n".join([f"{i+1}. {p}" for i, p in enumerate(data["pasos"])]), inline=False)
    embed.add_field(name="Dificultad", value=data["dificultad"])
    embed.add_field(name="Tiempo estimado", value=data["tiempo"])
    embed.set_footer(text=f"Tip: {data['tip']}")
    await ctx.send(embed=embed)

@bot.command()
async def clasificar(ctx, *, objeto: str):
    item = resolve_item(objeto, CLASIFICACION, CLASIF_ALIAS)
    if not item:
        sug = get_close_matches(norm(objeto), [norm(k) for k in CLASIFICACION.keys()], n=3, cutoff=0.5)
        inv_map = {norm(k): k for k in CLASIFICACION.keys()}
        sug_orig = [inv_map.get(s, s) for s in sug]
        txt_sug = (", ".join(sug_orig)) if sug_orig else "botella de plástico, papel, botella de vidrio, pilas"
        await ctx.send(f"No reconozco **{objeto}**. Prueba con: {txt_sug}.")
        return

    data = CLASIFICACION[item]
    embed = discord.Embed(
        title=f"🧩 Clasificación: {item.capitalize()}",
        color=0xf1c40f
    )
    embed.add_field(name="Categoría", value=data["categoria"], inline=False)
    embed.add_field(name="Contenedor/recogida", value=data["contenedor"], inline=False)
    embed.add_field(name="Consejo", value=data["tip"], inline=False)
    embed.set_footer(text="Nota: puede variar según tu municipio/país. Consulta normas locales si dudas.")
    await ctx.send(embed=embed)

@bot.command()
async def descomposicion(ctx, *, objeto: str):
    item = resolve_item(objeto, DESCOMPOSICION, DECOMP_ALIAS)
    if not item:
        sug = get_close_matches(norm(objeto), [norm(k) for k in DESCOMPOSICION.keys()], n=3, cutoff=0.5)
        inv_map = {norm(k): k for k in DESCOMPOSICION.keys()}
        sug_orig = [inv_map.get(s, s) for s in sug]
        txt_sug = (", ".join(sug_orig)) if sug_orig else "botella de plástico, papel, lata de aluminio, botella de vidrio, pilas"
        await ctx.send(f"No tengo el dato para **{objeto}**. Intenta con: {txt_sug}.")
        return

    data = DESCOMPOSICION[item]
    embed = discord.Embed(
        title=f"⏳ Descomposición de: {item.capitalize()}",
        color=0x3498db
    )
    embed.add_field(name="Tiempo aproximado", value=data["tiempo"], inline=False)
    embed.add_field(name="Impacto ambiental", value=data["impacto"], inline=False)
    embed.set_footer(text="Tiempos orientativos. Mejor: reducir, reutilizar y reciclar. 🌱")
    await ctx.send(embed=embed)

# Comando de cortesía
@bot.command()
async def ping(ctx):
    await ctx.send("Pong 🏓 (sí, sigo vivo y reciclado)")

# Ayuda corta si alguien escribe sin args
@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if message.content.strip() == "$help":
        await ayuda(message.channel)  # redirige a nuestra ayuda
        return await bot.process_commands(message)
    await bot.process_commands(message)

# Run
if __name__ == "__main__":
    bot.run(TOKEN)
