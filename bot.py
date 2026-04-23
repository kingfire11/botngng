import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "8778052231:AAFYoWr4wayExTzQq-elaz0TPEyUww4AiV8")
GNGN_API_URL = "https://api.gngn.my/v1/key/info"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Отправь мне API ключ и я покажу его баланс."
    )


async def check_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    api_key = update.message.text.strip()

    if not api_key.startswith("sk-"):
        await update.message.reply_text("Отправь валидный API ключ (начинается с sk-)")
        return

    try:
        response = requests.get(
            GNGN_API_URL,
            headers={"x-api-key": api_key},
            timeout=10
        )
        data = response.json()

        if "error" in data:
            await update.message.reply_text(f"Ошибка: {data.get('error')}")
            return

        usage = data.get("usage", {})
        tokens_used = usage.get("tokens_used", 0)
        tokens_limit = usage.get("tokens_limit", 0)
        tokens_remaining = usage.get("tokens_remaining", 0)
        requests_used = usage.get("requests_used", 0)
        requests_limit = usage.get("requests_limit", 0)
        period_resets = usage.get("period_resets", "N/A")

        message = (
            f"📊 Баланс ключа\n\n"
            f"Статус: {data.get('status', 'N/A')}\n"
            f"План: {data.get('plan', 'N/A')}\n"
            f"Модели: {', '.join(data.get('models', []))}\n\n"
            f"Токены: {tokens_used:,} / {tokens_limit:,}\n"
            f"Осталось: {tokens_remaining:,}\n"
            f"Запросов: {requests_used:,} / {requests_limit:,}\n"
            f"RPM лимит: {data.get('rate_limits', {}).get('rpm', 'N/A')}\n"
            f"Сброс: {period_resets[:10] if period_resets != 'N/A' else 'N/A'}"
        )

        await update.message.reply_text(message)
    except Exception as e:
        await update.message.reply_text(f"Ошибка при получении баланса: {e}")


def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_balance))
    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
