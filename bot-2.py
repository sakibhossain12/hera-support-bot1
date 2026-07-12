import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ==== CONFIG ====
BOT_TOKEN = "8910944962:AAG4QizWnv4YQ4Ir2QnfAiqwynGohcdvF6o"
ADMIN_ID = 8048232161  # তোমার Telegram numeric user ID

logging.basicConfig(level=logging.INFO)

# user_id -> last message_id মনে রাখার জন্য (reply mapping)
user_map = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "স্বাগতম! আপনার সমস্যা বা প্রশ্ন লিখে পাঠান, আমরা দ্রুত রিপ্লাই দিব।"
    )


async def forward_to_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    # অ্যাডমিন নিজে মেসেজ পাঠালে এবং সেটা কারো মেসেজের reply হলে -> ইউজারকে ফরওয়ার্ড
    if user.id == ADMIN_ID and update.message.reply_to_message:
        replied_msg_id = update.message.reply_to_message.message_id
        # কোন ইউজারের মেসেজে reply করা হয়েছে খুঁজে বের করা
        target_user_id = None
        for uid, mid in user_map.items():
            if mid == replied_msg_id:
                target_user_id = uid
                break
        if target_user_id:
            await context.bot.send_message(
                chat_id=target_user_id,
                text=update.message.text,
            )
            await update.message.reply_text("✅ ইউজারকে রিপ্লাই পাঠানো হয়েছে।")
        else:
            await update.message.reply_text("⚠️ কোন ইউজারকে রিপ্লাই দিবেন তা খুঁজে পাওয়া যায়নি।")
        return

    # সাধারণ ইউজার মেসেজ পাঠালে -> অ্যাডমিনের কাছে ফরওয়ার্ড
    if user.id != ADMIN_ID:
        text = f"📩 From {user.first_name} (ID: {user.id}, @{user.username}):\n\n{update.message.text}"
        sent = await context.bot.send_message(chat_id=ADMIN_ID, text=text)
        # অ্যাডমিনের কাছে যে মেসেজ পাঠানো হলো তার message_id ইউজারের সাথে ম্যাপ করে রাখা
        user_map[user.id] = sent.message_id
        await update.message.reply_text("আপনার মেসেজ পাঠানো হয়েছে, শীঘ্রই রিপ্লাই পাবেন।")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_to_admin))
    print("Bot চালু হয়েছে...")
    app.run_polling()


if __name__ == "__main__":
    main()
