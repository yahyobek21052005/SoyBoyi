import os 
from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler,ConversationHandler,ContextTypes,filters
from app.call_service import request_call

from app.chat_service import chat
from app.phone import normalize_number
load_dotenv()

telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
waiting_phone = 1

main_keyboard = ReplyKeyboardMarkup([
    ["Telefon qilish"]
],resize_keyboard=True)

phone_keyboard = ReplyKeyboardMarkup([
    ["Bekor qilish"]
], resize_keyboard=True)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello. I am Murad Buildings Assistant. Send me your question or choose topic",
        reply_markup=main_keyboard
    )

async def start_phone_collection(update:Update, context:ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Telefon raqamingizni yuboring. Masalan +998917660627",
        reply_markup=phone_keyboard,
    )
    return waiting_phone

async def receive_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text or ""

    if user_message == "Bekor qilish":
        await update.message.reply_text("Bekor qilindi", reply_markup=main_keyboard)
        return ConversationHandler.END

    if user_message == "Telefon qilish":
        await update.message.reply_text(
            "Telefon raqamingizni yuboring. Masalan +998917660627",
            reply_markup=phone_keyboard,
        )
        return waiting_phone

    normalized_number = normalize_number(user_message)

    if not normalized_number:
        await update.message.reply_text(
            "Telefon raqamingiz notog'ri formatda. Masalan: +998917660627.",
            reply_markup=phone_keyboard,
        )
        return waiting_phone

    context.user_data["phone_number"] = normalized_number

    result = request_call(
        normalized_number,
        source="telegram",
    )

    if not result["ok"]:
       error_message = result["message"]
       if "486" in error_message or "Busy Here" in error_message:
        user_friendly_message = ("Hozir barcha operatorlar band. Iltimos, birozdan keyin yana urinib ko‘ring.")
       else:
        user_friendly_message = "Qo'ng'iroqni boshlashda xatolik."

       await update.message.reply_text(
          user_friendly_message,
          reply_markup=main_keyboard,
       )
       return ConversationHandler.END

    await update.message.reply_text(
        f"Telefon raqamingiz qabul qilindi: {normalized_number}\nAgent sizga hozir qo'ng'iroq qiladi.",
        reply_markup=main_keyboard,
    )

    return ConversationHandler.END

async def cancel_phone_collection(update: Update, context:ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bekor qilindi",reply_markup=main_keyboard)
    return ConversationHandler.END


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text

    if not user_message:
        await update.message.reply_text("Please send me a text message")
        return
    response = chat(user_message)
    await update.message.reply_text(response, reply_markup=main_keyboard)

def main():
    if not telegram_token:
        raise ValueError("Telegram bot token is missing in env")
    app = ApplicationBuilder().token(telegram_token).build()

    phone_conversation = ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^Telefon qilish"),start_phone_collection)
        ],
        states = {
            waiting_phone:[
                MessageHandler(filters.TEXT & ~filters.COMMAND,receive_number)
            ]
        },
        fallbacks=[
            CommandHandler("cancel",cancel_phone_collection),
            MessageHandler(filters.Regex("^Bekor qilish$"), cancel_phone_collection),
        ]
    )

    app.add_handler(CommandHandler("start",start_command))
    app.add_handler(phone_conversation)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,handle_message))

    print("Telegram bot is running")
    app.run_polling()

if __name__ == "__main__":
    main()






















