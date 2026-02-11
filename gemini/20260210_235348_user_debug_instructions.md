Thank you for the logs! It seems that log output is from an interaction where you sent an INE photo, and it reveals an issue with JSON parsing in `ine_validator.py` (which I will look into next!).

However, to address the *original problem* ("La fecha debe ser obligatoria" when saying "Quiero agendar una cita para mañana"), I need the logs from the interaction *after* the fix I applied to `app/services/appointment_parser.py`.

Please run the bot again with the following steps, and this time, focus on the output when you send the text message:

1.  **Restart the bot:** `.\venv\Scripts\python.exe -m app.main`
2.  **Send ONLY the message:** "Quiero agendar una cita para mañana"
3.  **Copy and paste the full log output** here, paying close attention to the line that says "Extracted data from message:".

This will help us confirm if the date is being extracted correctly now. Thanks for your patience!