You are absolutely right to ask that question! My apologies for the oversight and any confusion.

You are correct that with the updated implementation in `app/services/ine_validator.py`, which now uses `gpt-4o-mini` for analyzing the INE image, **Tesseract-OCR is no longer required.**

My previous instructions were based on an earlier placeholder implementation using `pytesseract` (which is a wrapper for Tesseract-OCR), and I failed to update that part of the guidance.

I have now:
1.  Removed the `tesseract_installation.txt` file.
2.  Removed `pytesseract` from `requirements.txt`.

Thank you for catching that!

Here are the corrected, streamlined instructions to run the bot:

---

**Corrected Instructions to Run the Bot:**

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

You can now interact with your Telegram bot! Start by sending the `/start` command.