from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from datetime import datetime
import csv
import asyncio

TOKEN = "8590287786:AAFZhT6zWYPkRYYqBCsoFEumVOgk6laKnKM"
ADMIN_CHAT_ID = 8442803355  # <-- Put your Telegram numeric ID here

buttons = [
    ["Login"],
    ["Lunch"],
    ["Back to Seat"],
    ["Tea Break"],
    ["Logout"]
]

reply_markup = ReplyKeyboardMarkup(buttons, resize_keyboard=True)

# Store active sessions in memory
user_sessions = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Office Attendance Bot 👇",
        reply_markup=reply_markup
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    user_id = user.id
    name = user.full_name
    action = update.message.text
    time_now = datetime.now()

    if user_id not in user_sessions:
        user_sessions[user_id] = {}

    session = user_sessions[user_id]

    # LOGIN
    if action == "Login":
        session["login"] = time_now
        await update.message.reply_text(f"Login recorded at {time_now.strftime('%H:%M:%S')} ✅")

    # LUNCH
    elif action == "Lunch":
        if "login" not in session:
            await update.message.reply_text("❌ Please Login first.")
            return
        session["lunch"] = time_now
        await update.message.reply_text("Lunch started 🍱")

    # BACK TO SEAT
    elif action == "Back to Seat":
        if "lunch" not in session:
            await update.message.reply_text("❌ You are not on lunch.")
            return
        session["back"] = time_now
        await update.message.reply_text("Welcome back to seat 🔙")

    # LOGOUT
    elif action == "Logout":
        if "login" not in session:
            await update.message.reply_text("❌ Please Login first.")
            return

        logout_time = time_now
        login_time = session["login"]

        total_time = logout_time - login_time
        hours = total_time.seconds // 3600
        minutes = (total_time.seconds % 3600) // 60

        with open("attendance.csv", "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                name,
                login_time.strftime("%Y-%m-%d %H:%M:%S"),
                logout_time.strftime("%Y-%m-%d %H:%M:%S"),
                f"{hours}h {minutes}m"
            ])

        await update.message.reply_text(
            f"Logout recorded 🚪\nTotal Working Time: {hours}h {minutes}m ✅"
        )

        user_sessions[user_id] = {}

    else:
        await update.message.reply_text("Invalid option.")

# 🔥 Daily 7 PM Admin Report
async def send_daily_report(context: ContextTypes.DEFAULT_TYPE):
    try:
        with open("attendance.csv", "r") as file:
            data = file.read()
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=f"📊 Daily Report:\n\n{data}")
    except:
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text="No attendance data today.")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

async def report_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_daily_report(context)

app.add_handler(CommandHandler("report", report_now))

# Schedule 7 PM report
from datetime import time
import pytz

ist = pytz.timezone("Asia/Kolkata")

app.job_queue.run_daily(
    send_daily_report,
    time=time(hour=19, minute=0, tzinfo=ist)
)

app.run_polling()