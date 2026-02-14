from telegram import Update
from telegram.ext import ContextTypes

async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_message = (
        "¡Hola! 🧸 Soy tu asistente para crear peluches.\n\n"
        "Puedes decirme qué tienes en mente, por ejemplo: 'Quiero hacer un osito de peluche para mi sobrina el próximo martes a las 3pm'.\n\n"
        "Para poder confirmar tu cita, te pediré una foto de tu INE. ¡Es para asegurarnos de que todo esté en orden para tu gran día de creación! ✨"
    )
    await update.message.reply_text(welcome_message)
