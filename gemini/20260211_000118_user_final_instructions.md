I have addressed both issues you reported!

1.  **"La fecha debe ser obligatoria" error:** This was caused by a `KeyError` in `app/services/appointment_parser.py` due to unescaped curly braces in the `SYSTEM_PROMPT`. This has been fixed, and testing showed that "mañana" is now correctly extracted by the AI.
2.  **`json.JSONDecodeError` in INE validation:** This occurred because the AI was wrapping its JSON response in markdown code blocks (```json...```). I've updated `app/services/ine_validator.py` to strip these wrappers before parsing the JSON, which should resolve the error.

You can find the most up-to-date summary of all changes and instructions in the `Final_Report.md` file.

**To run the bot with all fixes:**

1.  **Set up Google Calendar API Credentials:**
    Follow the instructions in `google_credentials_setup.txt`. Ensure `credentials.json` is in the **root directory** of your project. The `token.json` file will be created automatically upon first successful authentication.
2.  **Create a `.env` file:**
    In the **root directory**, create a file named `.env` and add your Telegram Bot Token and OpenAI API Key:
    ```
    TELEGRAM_BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
    OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
    ```
3.  **Run the bot:**
    ```bash
    .\venv\Scripts\python.exe -m app.main
    ```

Please test both the appointment scheduling with relative dates and the INE photo validation. Thank you for your patience and for helping to catch these issues!