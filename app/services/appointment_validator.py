from datetime import datetime, timedelta, time

# Horario de atención: Lunes a Viernes de 9:00 a 18:00
BUSINESS_HOURS = {
    "Lunes": (time(9, 0), time(18, 0)),
    "Martes": (time(9, 0), time(18, 0)),
    "Miércoles": (time(9, 0), time(18, 0)),
    "Jueves": (time(9, 0), time(18, 0)),
    "Viernes": (time(9, 0), time(18, 0)),
}

# Map weekday integer (0=Monday to 6=Sunday) to Spanish names
WEEKDAY_NAMES_ES = {
    0: "Lunes",
    1: "Martes",
    2: "Miércoles",
    3: "Jueves",
    4: "Viernes",
    5: "Sábado",
    6: "Domingo",
}

MAX_FUTURE_DAYS = 90


def validate_appointment(data: dict) -> dict:
    errors = {}

    # Validar fecha
    if not data.get("fecha"):
        errors["fecha"] = "La fecha es obligatoria."
    else:
        try:
            date_obj = datetime.fromisoformat(data["fecha"]).date()
            today = datetime.now().date()
            
            # Get Spanish day name using locale-independent method
            day_of_week_spanish = WEEKDAY_NAMES_ES[date_obj.weekday()]

            if date_obj < today:
                errors["fecha"] = "La fecha no puede estar en el pasado."
            elif date_obj > today + timedelta(days=MAX_FUTURE_DAYS):
                errors["fecha"] = f"No puedes agendar con más de {MAX_FUTURE_DAYS} días de anticipación."
            elif day_of_week_spanish not in BUSINESS_HOURS:
                errors["fecha"] = "Lo siento, no trabajamos los fines de semana."

        except ValueError:
            errors["fecha"] = "El formato de la fecha debe ser YYYY-MM-DD."

    # Validar hora
    if not data.get("hora"):
        errors["hora"] = "La hora es obligatoria."
    else:
        try:
            time_obj = time.fromisoformat(data["hora"])
            
            # Get Spanish day name from current session data if date is valid
            date_from_session = data.get("fecha")
            day_of_week_spanish_for_time = None
            if date_from_session:
                date_obj_for_time = datetime.fromisoformat(date_from_session).date()
                day_of_week_spanish_for_time = WEEKDAY_NAMES_ES[date_obj_for_time.weekday()]

            if day_of_week_spanish_for_time and day_of_week_spanish_for_time in BUSINESS_HOURS:
                open_time, close_time = BUSINESS_HOURS[day_of_week_spanish_for_time]
                if not (open_time <= time_obj < close_time):
                    errors["hora"] = f"Nuestro horario es de {open_time.strftime('%H:%M')} a {close_time.strftime('%H:%M')}."
            # else: If date was invalid or not provided, time validation will proceed without business hours check.
            # This is acceptable as date validation covers the 'no working days' case.

        except ValueError:
            errors["hora"] = "El formato de la hora debe ser HH:MM."

    # Validar título
    if not data.get("titulo"):
        errors["titulo"] = "El título de la cita es obligatorio."

    # Validar número de personas
    if not data.get("personas"):
        errors["personas"] = "El número de personas es obligatorio."
    else:
        try:
            personas = int(data["personas"])
            if personas <= 0:
                errors["personas"] = "El número de personas debe ser un número positivo."
        except (ValueError, TypeError):
            errors["personas"] = "El número de personas debe ser un número entero."

    return errors
