import logging
from telegram.ext import ApplicationBuilder, CommandHandler

from app.config import TELEGRAM_TOKEN
from app.handlers.start import start_handler
from app.handlers.chat import chat_handler, cancel
from app.utils.logger import setup_logger


def main():
    setup_logger()
    logger = logging.getLogger(__name__)

    logger.info("Starting bot...")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(chat_handler)  # chat_handler is now a ConversationHandler
    app.add_handler(CommandHandler("cancelar", cancel))

    logger.info("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
