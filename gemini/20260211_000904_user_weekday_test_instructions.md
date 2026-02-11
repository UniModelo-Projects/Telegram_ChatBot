I have updated the `app/services/appointment_validator.py` file to fix the issue where weekdays were being incorrectly identified as non-business days.

The problem was related to how the day of the week was being determined, which could be affected by the system's locale. I've now implemented a locale-independent method to map dates to Spanish weekday names, ensuring correct comparison against the `BUSINESS_HOURS`.

Please run the bot again using the command:
`.\venv\Scripts\python.exe -m app.main`

Then, try asking for appointments on "Lunes que viene", "viernes", and other weekdays. Let me know if the bot now correctly recognizes these days as business days.