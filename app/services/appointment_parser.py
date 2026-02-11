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
- El campo "titulo" es obligatorio. Si el usuario no lo menciona, debes preguntar por él.
- El campo "personas" debe ser un número entero. Si el usuario no lo especifica, asume 1.
- Si un dato no se encuentra en el texto, su valor en el JSON debe ser `null`.
- NUNCA incluyas texto adicional fuera del objeto JSON. Tu respuesta debe ser únicamente el JSON.
"""

async def extract_appointment_data(message: str) -> dict:
    try:
        # Get current date to help the model resolve relative dates
        from datetime import datetime
        current_date = datetime.now().strftime('%Y-%m-%d')
        
        prompt = SYSTEM_PROMPT.format(current_date=current_date)

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": message},
            ],
        )

        content = response.choices[0].message.content
        logger.info(f"Extraction raw: {content}")

        return json.loads(content)

    except Exception:
        logger.exception("Error extracting appointment data")
        return {}
