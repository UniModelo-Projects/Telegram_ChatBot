import base64
import json
import logging
import re
from openai import OpenAI
from app.config import OPENAI_API_KEY # Assuming OPENAI_API_KEY is available here

logger = logging.getLogger(__name__)
client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """
Eres un asistente experto en análisis visual de documentos. Tu tarea es examinar la imagen proporcionada y describir si contiene elementos característicos de una Credencial para Votar (INE) mexicana. No se te pide validar la autenticidad, solo describir la presencia de estos elementos.

Busca y reporta la presencia de los siguientes elementos en la imagen:
- **Logo INE/IFE:** ¿Se observa el logo del Instituto Nacional Electoral (INE) o Instituto Federal Electoral (IFE)?
- **Textos clave:** ¿Aparecen los textos "INSTITUTO NACIONAL ELECTORAL" o "CREDENCIAL PARA VOTAR"?
- **Formato:** ¿La imagen presenta un formato similar al de una identificación oficial (e.g., rectangular, con foto, texto)?

Devuelve tu respuesta en formato JSON, con los siguientes campos booleanos y una razón descriptiva:
{{
  "has_ine_logo": true/false,
  "has_key_texts": true/false,
  "has_id_format": true/false,
  "description_of_elements": "Una descripción breve de los elementos encontrados o no encontrados."
}}

Tu respuesta debe ser estricta y únicamente el objeto JSON.
"""

def encode_image_to_base64(image_bytes: bytes) -> str:
    """Encodes image bytes to a base64 string."""
    return base64.b64encode(image_bytes).decode("utf-8")

async def validate_ine(photo_bytes: bytes) -> dict:
    """
    Analyzes an INE photo using GPT-4o-mini to describe its elements.
    Determines 'is_valid' programmatically based on the AI's description.
    Returns a dictionary with 'is_valid' (bool) and 'reason' (str).
    """
    try:
        base64_image = encode_image_to_base64(photo_bytes)

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": SYSTEM_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}",
                                "detail": "low",
                            },
                        },
                    ],
                }
            ],
            max_tokens=300,
        )

        content = response.choices[0].message.content
        logger.info(f"INE analysis raw AI response: {content}")

        # Strip markdown code block wrappers if present
        if content.startswith("```json") and content.endswith("```"):
            content = content[len("```json"): -len("```")].strip()
        elif content.startswith("```") and content.endswith("```"):
            content = content[len("```"): -len("```")].strip()

        # Attempt to parse the JSON response
        analysis_result = json.loads(content)

        # Programmatically determine 'is_valid' based on AI's analysis
        is_valid = (
            analysis_result.get("has_ine_logo", False) and
            analysis_result.get("has_key_texts", False) and
            analysis_result.get("has_id_format", False)
        )
        reason = analysis_result.get("description_of_elements", "Análisis incompleto.")

        if not is_valid:
            reason = f"La imagen no parece una INE válida. {reason}"
        else:
            reason = f"La imagen parece una INE válida. {reason}"


        return {"is_valid": is_valid, "reason": reason}

    except json.JSONDecodeError:
        logger.error(f"Failed to decode JSON from AI response: {content}")
        return {"is_valid": False, "reason": "La respuesta de la IA no fue un JSON válido o la imagen no pudo ser procesada."}
    except Exception as e:
        logger.exception(f"Error during INE analysis with AI: {e}")
        return {"is_valid": False, "reason": f"Ocurrió un error interno durante el análisis: {e}"}


