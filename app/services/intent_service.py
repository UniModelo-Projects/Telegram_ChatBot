import logging
from openai import OpenAI
from app.config import OPENAI_API_KEY

logger = logging.getLogger(__name__)

client = OpenAI(api_key=OPENAI_API_KEY)


SYSTEM_PROMPT = """
Eres un sistema de clasificación de intención para un chatbot.

Tu tarea es analizar el mensaje del usuario y devolver un JSON válido con esta estructura:

{
  "intent": "saludo | reserva | cita | cancelacion | consulta | otro",
  "confidence": 0.0-1.0,
  "details": {
      "fecha": null,
      "hora": null,
      "personas": null
  }
}

Reglas:
- Solo devuelve JSON válido.
- No agregues texto adicional.
- Si no estás seguro, usa "otro".
- Si el usuario quiere reservar mesa o hacer una reserva, usa "reserva".
- Si quiere agendar reunión o turno médico, usa "cita".
- Extrae fecha, hora o número de personas si están presentes.
"""


async def analyze_intent(message: str) -> dict:
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
            temperature=0,
        )

        content = response.choices[0].message.content

        logger.info(f"Intent raw response: {content}")

        import json
        return json.loads(content)

    except Exception as e:
        logger.exception("Error analyzing intent")
        return {
            "intent": "otro",
            "confidence": 0.0,
            "details": {}
        }
