# ATHEER simple streetwear store

## Run locally
1. Install Python 3.10+
2. `pip install -r requirements.txt`
3. Set environment variables from `.env.example` (do not publish secrets)
4. `python app.py`
5. Visit `http://127.0.0.1:5000`

## Telegram setup
- Revoke the token you pasted into chat and create a fresh one in @BotFather.
- Start your bot in Telegram.
- Get your chat ID using a trusted Telegram bot/API method.
- Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` privately in the hosting environment.

## Admin
Visit `/admin`, sign in with `ADMIN_PASSWORD`, and upload product photos.
Change the default admin password and SECRET_KEY before public deployment.

## Deployment note
This starter uses local JSON and local photo uploads. On hosting platforms with ephemeral storage, product data/uploads can disappear after redeploy/restart. For a durable live store, configure persistent storage or a database + image storage before launch.
