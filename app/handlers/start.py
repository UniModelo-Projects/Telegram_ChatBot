from telegram import Update
from telegram.ext import ContextTypes

async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_message = (
        "¡Hola! Soy tu asistente virtual para agendar citas. 🚀\n\n"
        "Puedes decirme qué necesitas, por ejemplo: 'Quiero agendar una cita para mañana a las 3 de la tarde para 2 personas'.\n\n"
        "Para poder confirmar tu cita, te pediré una foto de tu INE. Esto es para verificar tu identidad y asegurar la cita."
    )
    await update.message.reply_text(welcome_message)
