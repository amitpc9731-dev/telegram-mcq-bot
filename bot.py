from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, PollAnswerHandler, filters, ContextTypes
import pandas as pd
import os

BOT_TOKEN = "8525676307:AAGkYSNg0Q9jt14Uv267ORT09dgks_xDXFk"
ADMIN_IDS = [8525676307]

scores = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📥 Admin can upload CSV / Excel\n"
        "📊 /score to see scoreboard"
    )

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Only admin can upload files")
        return

    file = await update.message.document.get_file()
    filename = update.message.document.file_name
    await file.download_to_drive(filename)

    if filename.endswith(".csv"):
        df = pd.read_csv(filename)
    else:
        df = pd.read_excel(filename)

    for _, row in df.iterrows():
        options = [row['option_a'], row['option_b'], row['option_c'], row['option_d']]
        correct = ord(row['correct_option'].upper()) - 65

        msg = await context.bot.send_poll(
            chat_id=update.effective_chat.id,
            question=row['question'],
            options=options,
            type="quiz",
            correct_option_id=correct,
            is_anonymous=False
        )

        context.bot_data[msg.poll.id] = correct

    os.remove(filename)

async def poll_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    poll_id = update.poll_answer.poll_id
    user = update.poll_answer.user

    if poll_id in context.bot_data:
        if update.poll_answer.option_ids[0] == context.bot_data[poll_id]:
            scores[user.first_name] = scores.get(user.first_name, 0) + 1

async def score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not scores:
        await update.message.reply_text("No scores yet")
        return

    text = "🏆 Score Board\n\n"
    for k, v in scores.items():
        text += f"{k} : {v}\n"

    await update.message.reply_text(text)

async def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("score", score))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    app.add_handler(PollAnswerHandler(poll_answer))

    await app.run_polling()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
