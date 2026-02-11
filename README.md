# Telegram Appointment ChatBot

This project is a Telegram bot designed to schedule appointments. It uses OpenAI's GPT-4o-mini for natural language understanding (NLU) and Google Calendar API for event management. It also includes a basic AI-powered (GPT-4o-mini) validation for Mexican INE photos for demonstration purposes.

## Features

-   **Multilingual (Spanish):** All user interactions are in Spanish.
-   **Intelligent Appointment Scheduling:** Extracts date, time, title, and number of attendees from natural language input.
-   **Relative Date Handling:** Understands phrases like "mañana" (tomorrow), "próximo Lunes" (next Monday), etc.
-   **Business Hour Validation:** Ensures appointments are scheduled within predefined business hours (Monday-Friday, 9:00-18:00).
-   **INE Photo Analysis (School Project):** Uses GPT-4o-mini to analyze uploaded images and determine if they visually resemble a Mexican INE.
-   **Google Calendar Integration:** Creates events directly in a Google Calendar once an appointment is confirmed.
-   **Robust Conversation Flow:** Guides the user through collecting necessary information, re-prompts for invalid data, and remembers previously provided valid details.

## Setup Instructions

### 1. Clone the Repository

First, clone this repository to your local machine:

```bash
git clone <repository_url>
cd Telegram_ChatBot
```

### 2. Set Up Python Virtual Environment

It's recommended to use a Python virtual environment to manage dependencies:

```bash
python -m venv venv
.\venv\Scripts\activate # On Windows
# source venv/bin/activate # On macOS/Linux
```

### 3. Install Dependencies

Install the required Python packages:

```bash
.\venv\Scripts\pip.exe install -r requirements.txt
```

### 4. Configure Environment Variables

Create a file named `.env` in the **root directory** of your project and add the following:

```
TELEGRAM_BOT_TOKEN="YOUR_TELEGRAM_BOT_TOKEN"
OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
```

-   **`TELEGRAM_BOT_TOKEN`**: Obtain this from BotFather on Telegram.
-   **`OPENAI_API_KEY`**: Get this from your OpenAI API dashboard.

### 5. Set Up Google Calendar API Credentials

The bot integrates with Google Calendar to create events. You need to set up credentials for this:

1.  **Enable the Google Calendar API:**
    *   Go to the Google Cloud Console: [https://console.cloud.google.com/](https://console.cloud.google.com/)
    *   Create a new project or select an existing one.
    *   In the search bar, type "Google Calendar API" and select it.
    *   Click the "Enable" button.
2.  **Create OAuth 2.0 Client ID:**
    *   In the Google Cloud Console, navigate to "APIs & Services" > "Credentials".
    *   Click "Create Credentials" and select "OAuth client ID".
    *   If prompted, configure the OAuth consent screen (select "External" user type and fill in required details).
    *   For the application type, **select "Desktop app"**.
    *   Give the client a name (e.g., "Telegram Bot").
    *   Click "Create".
    *   Download the `credentials.json` file.
3.  **Place `credentials.json`:** Put the downloaded `credentials.json` file in the **root directory** of your project.

#### First-time Google Authentication

The first time the bot attempts to create a calendar event, it will open a browser window for you to log in with your Google account and grant permissions. After this, a `token.json` file will be created in your project's root directory for future authentications.

### 6. Run the Bot

Once all configurations are complete, start the bot from your project's root directory:

```bash
.\venv\Scripts\python.exe -m app.main
```

You can now interact with your Telegram bot! Start by sending the `/start` command in your Telegram chat.
