import logging
import os
import re
from datetime import datetime
from telegram import Update
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from app.handlers.conversation_states import (
    ASK_DATE,
    ASK_TIME,
    ASK_TITLE,
    ASK_PEOPLE,
    ASK_INE,
    ASK_EMAIL,
    CONFIRM_APPOINTMENT,
)
from app.services.session_service import get_session, update_data, reset_session, add_to_history
from app.services.appointment_parser import extract_appointment_data
from app.services.appointment_validator import WEEKDAY_NAMES_ES, validate_appointment
from app.services.ine_validator import validate_ine
from app.services.google_calendar_service import create_calendar_event

logger = logging.getLogger(__name__)


def format_date_friendly(date_str: str) -> str:
    """Formats a date string into a friendly format, e.g., 'jueves 13'."""
    try:
        date_obj = datetime.fromisoformat(date_str).date()
        day_of_week = WEEKDAY_NAMES_ES[date_obj.weekday()]
        return f"{day_of_week} {date_obj.day}"
    except (ValueError, KeyError):
        return date_str  # Fallback to the original string if parsing fails


async def _continue_conversation(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int) -> int:
    """Helper function to continue the conversation by asking for the next missing piece of information."""
    session = get_session(user_id)
    last_updated_fields = session.get("last_updated_fields", [])
    
    # Validate the current data
    errors = validate_appointment(session["data"])

    # If there are errors, handle them first
    if errors:
        error_field = list(errors.keys())[0]
        error_message = errors[error_field]
        
        # Acknowledge any corrected information if applicable
        ack_message = ""
        if 'fecha' in last_updated_fields and error_field != 'fecha':
            friendly_date = format_date_friendly(session['data']['fecha'])
            ack_message += f"¡Ok, lo cambiamos para el {friendly_date}! 👍 "
        if 'hora' in last_updated_fields and error_field != 'hora':
             ack_message += f"¡A las {session['data']['hora']}! Anotado. ✍️ "
        
        error_message = ack_message + error_message
        await update.message.reply_text(error_message)
        
        # Return the state corresponding to the error field
        if error_field == "fecha":
            return ASK_DATE
        if error_field == "hora":
            return ASK_TIME
        if error_field == "titulo":
            return ASK_TITLE
        if error_field == "personas":
            return ASK_PEOPLE

    # Check for missing fields
    missing_fields = [
        field
        for field in ["fecha", "hora", "titulo", "personas"]
        if not session["data"].get(field)
    ]

    # If no errors, check for missing fields and ask for the next one
    if missing_fields:
        next_field = missing_fields[0]
        reply_text = ""
        
        # Acknowledge the last piece of information if it was just provided
        if 'fecha' in last_updated_fields:
            friendly_date = format_date_friendly(session['data']['fecha'])
            reply_text += f"¡Super, para el {friendly_date} queda! 👍 "
        if 'hora' in last_updated_fields:
            reply_text += f"¡A las {session['data']['hora']}! Anotado. ✍️ "
        if 'titulo' in last_updated_fields:
            reply_text += "¡Lindo nombre! ✨ "
        if 'personas' in last_updated_fields:
            reply_text += "¡Genial! "

        if next_field == "fecha":
            reply_text += "¿Para qué fecha quieres agendar tu cita para crear tu peluche? 📅"
        elif next_field == "hora":
            reply_text += "¿A qué hora te gustaría empezar a crear tu peluche? Atendemos de 9:00 a 18:00. ⏰"
        elif next_field == "titulo":
            reply_text += "¿Qué nombre le pondremos a tu creación? 📝"
        elif next_field == "personas":
            reply_text += "¿Cuántos creadores de peluches serán? 👥"

        await update.message.reply_text(reply_text)
        add_to_history(user_id, "assistant", reply_text)
        
        if next_field == "fecha":
            return ASK_DATE
        elif next_field == "hora":
            return ASK_TIME
        elif next_field == "titulo":
            return ASK_TITLE
        elif next_field == "personas":
            return ASK_PEOPLE
            
    # If no missing fields and no errors, proceed to INE verification
    reply_text = "¡Fantástico! Ya casi estamos. Para confirmar, ¿me envías una foto de tu INE? 📸"
    await update.message.reply_text(reply_text)
    add_to_history(user_id, "assistant", reply_text)
    return ASK_INE


async def chat_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Starts the conversation and asks for appointment details."""
    user_id = update.effective_user.id
    message = update.message.text
    session = get_session(user_id)
    
    # Add user message to history
    add_to_history(user_id, "user", message)
    
    # Extract data from the message, providing history for context
    extracted_data = await extract_appointment_data(message, history=session["history"])
    
    # If no data was extracted, assume it's a greeting and provide a welcome message.
    if all(value is None for value in extracted_data.values()):
        reply_text = "¡Hola! 🧸 Soy tu asistente para crear peluches. Para empezar, dime qué tienes en mente. Por ejemplo, 'Quiero hacer un osito de peluche para mi sobrina el próximo martes a las 3pm'."
        await update.message.reply_text(reply_text)
        add_to_history(user_id, "assistant", reply_text)
        
        # Now, explicitly ask for the date to start collecting data
        # This will transition to ASK_DATE
        reply_text_date = "Para empezar, ¿para qué día te gustaría agendar tu cita para crear tu peluche? 📅"
        await update.message.reply_text(reply_text_date)
        add_to_history(user_id, "assistant", reply_text_date)
        return ASK_DATE # Transition to ASK_DATE

    update_data(user_id, extracted_data)

    return await _continue_conversation(update, context, user_id)


async def ask_date(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the date and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    session = get_session(user_id)
    
    # Add user message to history
    add_to_history(user_id, "user", message)
    
    # Extract data from the message, providing history for context
    extracted_data = await extract_appointment_data(message, history=session["history"])
    update_data(user_id, extracted_data)
    
    return await _continue_conversation(update, context, user_id)


async def ask_time(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the time and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    session = get_session(user_id)
    
    # Add user message to history
    add_to_history(user_id, "user", message)
    
    # Extract data from the message, providing history for context
    extracted_data = await extract_appointment_data(message, history=session["history"])
    update_data(user_id, extracted_data)
    
    return await _continue_conversation(update, context, user_id)


async def ask_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the title and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    session = get_session(user_id)
    
    add_to_history(user_id, "user", message)
    
    # Extract data from the message, providing history for context
    extracted_data = await extract_appointment_data(message, history=session["history"])
    update_data(user_id, extracted_data)

    return await _continue_conversation(update, context, user_id)


async def ask_people(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the number of people and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    session = get_session(user_id)
    
    # Add user message to history
    add_to_history(user_id, "user", message)
    
    # Extract data from the message, providing history for context
    extracted_data = await extract_appointment_data(message, history=session["history"])
    update_data(user_id, extracted_data)

    return await _continue_conversation(update, context, user_id)

async def ask_ine(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Receives the INE photo and validates it."""
    user_id = update.effective_user.id
    photo_file = await update.message.photo[-1].get_file()
    photo_bytes = await photo_file.download_as_bytearray()

    # Save the photo for review
    photo_path = os.path.join("app", "assets", "INEs", f"{user_id}.jpg")
    with open(photo_path, "wb") as f:
        f.write(photo_bytes)

    # Validate the INE
    validation_result = await validate_ine(bytes(photo_bytes))
    is_valid = validation_result.get("is_valid", False)
    reason = validation_result.get("reason", "No se pudo determinar la validez.")

    if not is_valid:
        reply_text = f"Hmm, no pude leer bien tu INE. 😅 Razón: {reason}. ¿Puedes intentar con una foto más clara? ¡Queremos asegurarnos de que eres tú! 😉"
        await update.message.reply_text(reply_text)
        add_to_history(user_id, "assistant", reply_text)
        return ASK_INE

    reply_text = "¡Super! Tu INE está verificada. 🎉 Ahora, ¿a qué correo te envío la invitación para esta aventura de peluche? 📧"
    await update.message.reply_text(reply_text)
    add_to_history(user_id, "assistant", reply_text)
    return ASK_EMAIL


async def ask_email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the user's email and validates it."""
    user_id = update.effective_user.id
    email = update.message.text

    # Simple email validation
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        reply_text = "Oops, ese correo no parece válido. ❌ ¿Puedes verificarlo?"
        await update.message.reply_text(reply_text)
        add_to_history(user_id, "assistant", reply_text)
        return ASK_EMAIL

    update_data(user_id, {"email": email})
    session = get_session(user_id)
    current_data = session["data"]

    reply_text = (
        "¡Ya casi! Revisa que los datos para tu creación de peluche estén correctos: ✨\n\n"
        f"📅 Fecha: {current_data['fecha']}\n"
        f"⏰ Hora: {current_data['hora']}\n"
        f"📝 Creación: {current_data['titulo']}\n"
        f"👥 Creadores: {current_data['personas']}\n"
        f"📧 Correo: {current_data['email']}\n\n"
        "Escribe 'sí' para confirmar o 'cancelar' para empezar de nuevo."
    )
    await update.message.reply_text(reply_text)
    add_to_history(user_id, "assistant", reply_text)
    return CONFIRM_APPOINTMENT


async def confirm_appointment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Confirms the appointment and creates the calendar event."""
    user_id = update.effective_user.id
    message = update.message.text.lower() # Convert to lowercase for case-insensitive comparison

    affirmative_responses = ["sí", "si", "efectivamente", "correcto", "confirmar", "ok"]
    negative_responses = ["no", "cancelar", "equivocado", "negativo"]

    if message in affirmative_responses:
        session = get_session(user_id)
        current_data = session["data"]

        from datetime import datetime, timedelta

        # Construct start and end times
        start_datetime = datetime.fromisoformat(f"{current_data['fecha']}T{current_data['hora']}")
        end_datetime = start_datetime + timedelta(hours=1)

        start_time_iso = start_datetime.isoformat()
        end_time_iso = end_datetime.isoformat()

        # Create calendar event
        summary = f"{current_data['titulo']} tendrá un nuevo peluche :D"
        success = create_calendar_event(
            summary=summary,
            start_time=start_time_iso,
            end_time=end_time_iso,
            attendees=[{"email": current_data["email"]}],
        )

        if success:
            reply_text = "¡Listo! Tu cita para crear un peluche ha sido agendada. ¡Prepárate para la diversión! 🧸🎉"
            await update.message.reply_text(reply_text)
            add_to_history(user_id, "assistant", reply_text)
        else:
            reply_text = "Oh no, algo salió mal y no pude agendar tu cita. 😟 ¿Lo intentamos de nuevo en un ratito?"
            await update.message.reply_text(reply_text)
            add_to_history(user_id, "assistant", reply_text)

        reset_session(user_id)
        return ConversationHandler.END
    elif message in negative_responses:
        reply_text = "Ok, cancelamos la cita. 😔 ¡Espero verte pronto para crear un amiguito de peluche!"
        await update.message.reply_text(reply_text)
        add_to_history(user_id, "assistant", reply_text)
        reset_session(user_id)
        return ConversationHandler.END
    else:
        reply_text = "No te entendí. 🤔 ¿Confirmamos la cita con un 'sí' o la cancelamos con un 'no'?"
        await update.message.reply_text(reply_text)
        add_to_history(user_id, "assistant", reply_text)
        return CONFIRM_APPOINTMENT # Stay in the same state, asking for clarification


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels and ends the conversation."""
    user_id = update.effective_user.id
    reset_session(user_id)
    reply_text = "Conversación cancelada. ¡Cuando quieras crear un peluche, aquí estaré! 👋"
    await update.message.reply_text(reply_text)
    add_to_history(user_id, "assistant", reply_text)
    return ConversationHandler.END


async def handle_text_while_waiting_for_ine(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handles a text message when the bot is waiting for an INE photo, allowing for corrections."""
    user_id = update.effective_user.id
    message = update.message.text
    session = get_session(user_id)
    
    # Add user message to history
    add_to_history(user_id, "user", message)
    
    # Extract data from the message, providing history for context
    extracted_data = await extract_appointment_data(message, history=session["history"])
    update_data(user_id, extracted_data)

    return await _continue_conversation(update, context, user_id)


async def unrecognized_command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles unrecognized commands or message types to avoid conversation dead ends."""
    reply_text = "No te he entendido. ¿Podrías decírmelo de otra forma? 🤔"
    await update.message.reply_text(reply_text)
    # We don't want to end the conversation, so we don't return anything.
    # The bot will remain in the same state.


chat_handler = ConversationHandler(
    entry_points=[MessageHandler(filters.TEXT & ~filters.COMMAND, chat_entry)],
    states={
        ASK_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_date)],
        ASK_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_time)],
        ASK_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_title)],
        ASK_PEOPLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_people)],
        ASK_INE: [
            MessageHandler(filters.PHOTO, ask_ine),
            MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_while_waiting_for_ine),
        ],
        ASK_EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_email)],
        CONFIRM_APPOINTMENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_appointment)],
    },
    fallbacks=[
        CommandHandler("cancelar", cancel),
        MessageHandler(filters.ALL & ~filters.COMMAND, unrecognized_command_handler)
    ],
)
