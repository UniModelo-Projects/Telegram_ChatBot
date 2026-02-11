I have updated the `confirm_appointment` function in `app/handlers/chat.py` to handle various affirmative and negative responses, such as "Sí", "Efectivamente", "Correcto" for confirmation, and "No", "Cancelar", "Equivocado" for cancellation.

This should prevent the bot from incorrectly canceling the appointment when you provide a valid affirmative response.

Please run the bot again using the command:
`.\venv\Scripts\python.exe -m app.main`

Then, go through the appointment booking process and try confirming with different affirmative responses (e.g., "Sí", "Efectivamente") and also try canceling with negative responses. Let me know if it works as expected!