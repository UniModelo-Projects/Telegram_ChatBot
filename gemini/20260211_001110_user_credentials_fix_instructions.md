Thank you for providing the error log.

The `ValueError: Client secrets must be for a web or installed app.` indicates that the `credentials.json` file you are using is not configured for the correct application type.

When you created the OAuth 2.0 Client ID in the Google Cloud Console, you need to select "Desktop app" as the application type. It seems like you might have selected "Web application" or another type by mistake.

**To fix this:**

1.  Go back to the Google Cloud Console: https://console.cloud.google.com/
2.  Navigate to "APIs & Services" > "Credentials".
3.  **Delete** the existing OAuth 2.0 Client ID that caused this error.
4.  **Create new credentials**, ensuring you select **"Desktop app"** as the application type, as instructed in the `google_credentials_setup.txt` file.
5.  Download the new `credentials.json` file and replace the old one in the **root directory** of your project.
6.  Run the bot again: `.\venv\Scripts\python.exe -m app.main`

Please let me know if you encounter any further issues after updating your `credentials.json` file.