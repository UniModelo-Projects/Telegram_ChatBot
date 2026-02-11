import logging
from openai import OpenAI
from app.config import OPENAI_API_KEY

logger = logging.getLogger(__name__)
client = OpenAI(api_key=OPENAI_API_KEY)


async def ask_openai(prompt: str) -> str:
    logger.debug("Sending request to OpenAI")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
    )

    logger.debug("Received response from OpenAI")

    return response.choices[0].message.content
