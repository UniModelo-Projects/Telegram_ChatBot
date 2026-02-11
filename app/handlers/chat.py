import logging
import os
import re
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
from app.services.session_service import get_session, update_data, reset_session
from app.services.appointment_parser import extract_appointment_data
from app.services.appointment_validator import validate_appointment
from app.services.ine_validator import validate_ine
from app.services.google_calendar_service import create_calendar_event

logger = logging.getLogger(__name__)


async def chat_entry(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Starts the conversation and asks for appointment details."""
    user_id = update.effective_user.id
    message = update.message.text
    session = get_session(user_id)
    
    # Extract data from the first message
    extracted_data = await extract_appointment_data(message)
    update_data(user_id, extracted_data)

    # Validate the data
    errors = validate_appointment(session["data"])

    # Check for missing fields
    missing_fields = [
        field
        for field in ["fecha", "hora", "titulo", "personas"]
        if not session["data"].get(field)
    ]

    if not missing_fields and not errors:
        await update.message.reply_text(
            "¡Genial! Ya tengo todos los datos para tu cita. "
            "Ahora, por favor, envíame una foto de tu INE para verificar tu identidad."
        )
        return ASK_INE

    if "fecha" in missing_fields:
        await update.message.reply_text("¿Para qué fecha te gustaría la cita?")
        return ASK_DATE
    if "hora" in missing_fields:
        await update.message.reply_text("¿A qué hora?")
        return ASK_TIME
    if "titulo" in missing_fields:
        await update.message.reply_text("¿Cuál es el motivo de la cita?")
        return ASK_TITLE
    if "personas" in missing_fields:
        await update.message.reply_text("¿Para cuántas personas?")
        return ASK_PEOPLE
    
    # If there are errors, ask for the first field with an error
    if errors:
        error_field = list(errors.keys())[0]
        await update.message.reply_text(errors[error_field])
        if error_field == "fecha":
            return ASK_DATE
        if error_field == "hora":
            return ASK_TIME
        if error_field == "titulo":
            return ASK_TITLE
        if error_field == "personas":
            return ASK_PEOPLE

    return ConversationHandler.END


async def ask_date(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the date and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    extracted_data = await extract_appointment_data(message)
    update_data(user_id, extracted_data)

    session = get_session(user_id)
    errors = validate_appointment(session["data"])

    if errors.get("fecha"):
        await update.message.reply_text(errors["fecha"])
        return ASK_DATE
    
    # Check if other fields are now valid and missing, or if all needed fields are filled
    missing_fields = [
        field
        for field in ["hora", "titulo", "personas"]
        if not session["data"].get(field)
    ]
    if not missing_fields and not errors: # Should not have errors on fields that are present
        await update.message.reply_text(
            "¡Genial! Ya tengo todos los datos para tu cita. "
            "Ahora, por favor, envíame una foto de tu INE para verificar tu identidad."
        )
        return ASK_INE
    elif "hora" in missing_fields:
        await update.message.reply_text("👍 Fecha anotada. ¿A qué hora?")
        return ASK_TIME
    elif "titulo" in missing_fields:
        await update.message.reply_text("Perfecto. ¿Cuál es el motivo de la cita?")
        return ASK_TITLE
    elif "personas" in missing_fields:
        await update.message.reply_text("¡Entendido! ¿Para cuántas personas es la cita?")
        return ASK_PEOPLE


async def ask_time(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the time and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    extracted_data = await extract_appointment_data(message)
    update_data(user_id, extracted_data)

    session = get_session(user_id)
    errors = validate_appointment(session["data"])

    if errors.get("hora"):
        await update.message.reply_text(errors["hora"])
        return ASK_TIME
    
    # Check if other fields are now valid and missing, or if all needed fields are filled
    missing_fields = [
        field
        for field in ["titulo", "personas"]
        if not session["data"].get(field)
    ]
    if not missing_fields and not errors: # Should not have errors on fields that are present
        await update.message.reply_text(
            "¡Genial! Ya tengo todos los datos para tu cita. "
            "Ahora, por favor, envíame una foto de tu INE para verificar tu identidad."
        )
        return ASK_INE
    elif "titulo" in missing_fields:
        await update.message.reply_text("Perfecto. ¿Cuál es el motivo de la cita?")
        return ASK_TITLE
    elif "personas" in missing_fields:
        await update.message.reply_text("¡Entendido! ¿Para cuántas personas es la cita?")
        return ASK_PEOPLE


async def ask_title(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the title and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    update_data(user_id, {"titulo": message})

    session = get_session(user_id)
    errors = validate_appointment(session["data"])

    if errors.get("titulo"):
        await update.message.reply_text(errors["titulo"])
        return ASK_TITLE

    await update.message.reply_text("¡Entendido! ¿Para cuántas personas es la cita?")
    return ASK_PEOPLE


async def ask_people(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the number of people and validates it."""
    user_id = update.effective_user.id
    message = update.message.text
    extracted_data = await extract_appointment_data(message)
    update_data(user_id, extracted_data)

    session = get_session(user_id)
    errors = validate_appointment(session["data"])

    if errors.get("personas"):
        await update.message.reply_text(errors["personas"])
        return ASK_PEOPLE

    await update.message.reply_text(
        "¡Genial! Ya tengo todos los datos. "
        "Ahora, por favor, envíame una foto de tu INE para verificar tu identidad."
    )
    return ASK_INE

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
        await update.message.reply_text(
            f"No he podido verificar tu INE. Razón: {reason}. Por favor, asegúrate de que la foto sea clara y legible. "
            "Inténtalo de nuevo."
        )
        return ASK_INE

    await update.message.reply_text(
        "¡INE verificada con éxito! Ahora, por favor, dime tu correo electrónico para enviarte la invitación."
    )
    return ASK_EMAIL


async def ask_email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Asks for the user's email and validates it."""
    user_id = update.effective_user.id
    email = update.message.text

    # Simple email validation
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        await update.message.reply_text("Por favor, introduce un correo electrónico válido.")
        return ASK_EMAIL

    update_data(user_id, {"email": email})
    session = get_session(user_id)
    current_data = session["data"]

    await update.message.reply_text(
        "¡Gracias! Por favor, confirma los datos de tu cita:\n\n"
        f"📅 Fecha: {current_data['fecha']}\n"
        f"⏰ Hora: {current_data['hora']}\n"
        f"📝 Título: {current_data['titulo']}\n"
        f"👥 Personas: {current_data['personas']}\n"
        f"📧 Correo: {current_data['email']}\n\n"
        "Escribe 'sí' para confirmar o 'cancelar' para empezar de nuevo."
    )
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
        success = create_calendar_event(
            summary=current_data["titulo"],
            start_time=start_time_iso,
            end_time=end_time_iso,
            attendees=[{"email": current_data["email"]}],
        )

        if success:
            await update.message.reply_text("¡Tu cita ha sido agendada con éxito! 🎉")
        else:
            await update.message.reply_text(
                "Lo siento, ha ocurrido un error al agendar tu cita. Por favor, inténtalo de nuevo más tarde."
            )

        reset_session(user_id)
        return ConversationHandler.END
    elif message in negative_responses:
        await update.message.reply_text("Cita cancelada. Si quieres, podemos empezar de nuevo.")
        reset_session(user_id)
        return ConversationHandler.END
    else:
        await update.message.reply_text("No entendí tu respuesta. Por favor, escribe 'sí' para confirmar o 'no' para cancelar.")
        return CONFIRM_APPOINTMENT # Stay in the same state, asking for clarification


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels and ends the conversation."""
    user_id = update.effective_user.id
    reset_session(user_id)
    await update.message.reply_text("Conversación cancelada. ¡Hasta la próxima!")
    return ConversationHandler.END


chat_handler = ConversationHandler(
    entry_points=[MessageHandler(filters.TEXT & ~filters.COMMAND, chat_entry)],
    states={
        ASK_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_date)],
        ASK_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_time)],
        ASK_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_title)],
        ASK_PEOPLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_people)],
        ASK_INE: [MessageHandler(filters.PHOTO, ask_ine)],
        ASK_EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_email)],
        CONFIRM_APPOINTMENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_appointment)],
    },
    fallbacks=[CommandHandler("cancelar", cancel)],
)
