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
        errors["fecha"] = "Para empezar, ¿para qué día te gustaría agendar tu cita para crear tu peluche? 📅"
    else:
        try:
            date_obj = datetime.fromisoformat(data["fecha"]).date()
            today = datetime.now().date()
            
            # Get Spanish day name using locale-independent method
            day_of_week_spanish = WEEKDAY_NAMES_ES[date_obj.weekday()]

            if date_obj < today:
                errors["fecha"] = "¡Oops! Parece que esa fecha ya pasó. ¿Podrías darme una fecha futura? 🗓️"
            elif date_obj > today + timedelta(days=MAX_FUTURE_DAYS):
                errors["fecha"] = f"Puedes agendar con hasta {MAX_FUTURE_DAYS} días de anticipación. ¿Qué te parece una fecha más cercana? 😊"
            elif day_of_week_spanish not in BUSINESS_HOURS:
                errors["fecha"] = "Solo abrimos de Lunes a Viernes. ¿Te gustaría agendar en alguno de esos días?"

        except ValueError:
            errors["fecha"] = "No entendí la fecha. ¿Podrías decírmela de nuevo, por favor?"

    # Validar hora
    if not data.get("hora"):
        errors["hora"] = "¡Súper! ¿A qué hora te queda bien? Atendemos de 9:00 a 18:00. ⏰"
    else:
        try:
            time_obj = time.fromisoformat(data["hora"])
            
            date_from_session = data.get("fecha")
            day_of_week_spanish_for_time = None
            if date_from_session:
                try:
                    date_obj_for_time = datetime.fromisoformat(date_from_session).date()
                    day_of_week_spanish_for_time = WEEKDAY_NAMES_ES[date_obj_for_time.weekday()]
                except ValueError:
                    # If date is invalid, we can't check business hours, but date validation will catch it.
                    pass

            if day_of_week_spanish_for_time and day_of_week_spanish_for_time in BUSINESS_HOURS:
                open_time, close_time = BUSINESS_HOURS[day_of_week_spanish_for_time]
                if time_obj == close_time:
                    errors["hora"] = f"¡Justo a esa hora cerramos! 😅 ¿Podrías elegir una hora antes de las {close_time.strftime('%H:%M')}, por favor?"
                elif not (open_time <= time_obj < close_time):
                    errors["hora"] = f"Nuestro horario de creación de peluches es de {open_time.strftime('%H:%M')} a {close_time.strftime('%H:%M')}. ¿Te gustaría elegir una hora dentro de ese rango? 😄"

        except ValueError:
            errors["hora"] = "No entendí la hora. ¿Podrías decírmela de nuevo, por favor?"

    # Validar título
    if not data.get("titulo"):
        errors["titulo"] = "¡Genial! ¿A nombre de quién agendamos la cita para crear el peluche? 😊"

    # Validar número de personas
    if not data.get("personas"):
        errors["personas"] = "¿Cuántas personas vendrán a crear su peluche? 👥"
    else:
        try:
            personas = int(data["personas"])
            if personas <= 0:
                errors["personas"] = "El número de creadores de peluches debe ser al menos 1. 😉"
        except (ValueError, TypeError):
            errors["personas"] = "No entendí cuántas personas serán. ¿Podrías decírmelo con un número? 😊"

    return errors
