import logging
import json
from openai import OpenAI
from app.config import OPENAI_API_KEY

logger = logging.getLogger(__name__)
client = OpenAI(api_key=OPENAI_API_KEY)


SYSTEM_PROMPT = """
Eres un asistente inteligente especializado en extraer datos para agendar citas a partir de texto en español.

Tu única función es devolver un objeto JSON válido con la siguiente estructura:

{{
  "fecha": "YYYY-MM-DD o null",
  "hora": "HH:MM o null",
  "titulo": "string o null",
  "personas": "number o null"
}}

Reglas estrictas que debes seguir:
- La fecha siempre debe estar en formato YYYY-MM-DD.
- Interpreta fechas relativas como "mañana", "pasado mañana", "en 3 días", "el próximo lunes". Hoy es {current_date}.
- Si el usuario no especifica un año, asume el año actual.
- La hora siempre debe estar en formato de 24 horas (HH:MM).
- El campo "titulo" DEBE SER UN NOMBRE PROPIO ESPECÍFICO (ej. "Juan", "María", "Mi peluche especial"). SOLO extrae el nombre si el usuario lo menciona explícitamente como el nombre de la cita o de la persona que agendará. Si el usuario dice frases genéricas como "quiero una cita" o "agendar", NO debes extraer un título. De lo contrario, su valor es null.
- El campo "personas" DEBE SER UN NÚMERO ENTERO. SOLO extrae el número si el usuario lo menciona explícitamente (ej. "2 personas", "somos 3"). De lo contrario, su valor es null.
- Si un dato no se encuentra en el texto, su valor en el JSON debe ser `null`.
- **Prioriza la información del último mensaje del usuario.** No re-extraigas valores de la historia si no son mencionados de nuevo en el último mensaje.
- **Presta especial atención a los últimos mensajes del usuario** para entender si está corrigiendo información.
- NUNCA incluyas texto adicional fuera del objeto JSON. Tu respuesta debe ser únicamente el JSON.
"""

async def extract_appointment_data(message: str, history: list = None) -> dict:
    try:
        # Get current date to help the model resolve relative dates
        from datetime import datetime
        current_date = datetime.now().strftime('%Y-%m-%d')

        prompt = SYSTEM_PROMPT.format(current_date=current_date)

        messages = [{"role": "system", "content": prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": message})

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0,
            messages=messages,
        )

        content = response.choices[0].message.content
        logger.info(f"Extraction raw: {content}")

        # Find the JSON object in the response
        import re
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        else:
            logger.error("No JSON object found in the response from OpenAI.")
            return {}

    except Exception:
        logger.exception("Error extracting appointment data")
        return {}
