from telegram.ext import Updater, CommandHandler
from googleapiclient.discovery import build
import logging
import os

# Токены берём из переменных окружения Railway
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

LEAGUES = {
    "Premier League": "UCna7ezooiDo5U_Dzcf4Rz1A",
    "Bundesliga": "UCqZQlzSHbVJrwrn5XvzrzcA",
    "La Liga": "UCVj2OJg79pB6vnoKD_hOZ0Q"
}

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def get_latest_video(channel_id):
    try:
        yt = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)
        resp = yt.search().list(
            part="snippet",
            channelId=channel_id,
            order="date",
            maxResults=1,
            type="video"
        ).execute()
    except Exception as e:
        logging.error("YouTube API error: %s", e)
        return None

    items = resp.get("items", []) or []
    if not items:
        return None

    video = items[0]
    video_id = video.get("id", {}).get("videoId")
    if not video_id:
        return None

    title = video.get("snippet", {}).get("title", "Видео")
    return f"{title}\nhttps://youtube.com/watch?v={video_id}"

def start(update, context):
    text = "Последние футбольные хайлайты:\n\n"
    for league, channel in LEAGUES.items():
        v = get_latest_video(channel)
        if v:
            text += f"⚽ {league}: {v}\n\n"
    if text.strip() == "Последние футбольные хайлайты:":
        text += "Пока ничего не нашёл 🤷‍♂️"
    context.bot.send_message(chat_id=update.effective_chat.id, text=text)

def main():
    updater = Updater(TELEGRAM_TOKEN, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    updater.start_polling()
    logging.info("Bot started. Waiting for /start …")
    updater.idle()

if __name__ == "__main__":
    main()
