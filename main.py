import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

import database_terre as db

load_dotenv()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "¡Hola! Soy un bot de búsqueda. Escribe una cédula o un nombre en el chat y buscaré la información."
    )

async def manejar_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto_recibido = update.message.text.strip()
    # Evitamos responder a comandos que empiecen con '/'
    if texto_recibido.startswith('/'):
        return

    # Enviamos un mensaje temporal de "buscando..."
    mensaje_espera = await update.message.reply_text("Buscando en la base de datos...")

    # Realizamos la búsqueda
    resultados = db.buscar_persona(texto_recibido)

    if resultados is None:
        await mensaje_espera.edit_text("❌ Hubo un error al conectar con la base de datos.")
        return

    if not resultados:
        await mensaje_espera.edit_text(f"🔍 No se encontraron resultados para: '{texto_recibido}'")
        return

    # Formateamos la respuesta si hay resultados
    respuesta = "<b>📊 Resultados encontrados:</b>\n\n"
    for fila in resultados:
        nombre, cedula, hospital = fila
        respuesta += f"🪪 <b>Cédula:</b> {cedula}\n"
        respuesta += f"👤 <b>Nombre:</b> {nombre} \n"
        respuesta += f"📞 <b>Hospital:</b> {hospital}\n"
        respuesta += "-------------------------\n"

    # Editamos el mensaje de espera con el resultado final usando formato HTML
    await mensaje_espera.edit_text(respuesta, parse_mode="HTML")

def main():
    # Crear la aplicación con el token
    #application = Application.builder().token(TOKEN_TELEGRAM).build()
    app = ApplicationBuilder().token(os.getenv('TELEGRAM_BOT_TOKEN')).build()

    #app.add_handler(CommandHandler("buscar", cmd_buscar))
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, manejar_mensaje))

    print(" Bot iniciado correctamente")
    app.run_polling()

if __name__ == '__main__':
    main()