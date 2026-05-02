import sqlite3
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

OWNER_ID = 8689136998
TOKEN = "8731701136:AAEk2HyiQpEOJjswBz9HgwYXkHILotmDikA"

def init_db():
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        file_id TEXT,
        file_type TEXT,
        caption TEXT,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    conn.commit()
    conn.close()

def is_owner(update):
    return update.effective_user.id == OWNER_ID

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    photo = update.message.photo[-1]
    file_id = photo.file_id
    caption = update.message.caption or ""
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("INSERT INTO files (user_id, file_id, file_type, caption) VALUES (?,?,?,?)",
              (update.effective_user.id, file_id, "photo", caption))
    conn.commit()
    conn.close()
    await update.message.reply_text("✅ تم حفظ الصورة!")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    video = update.message.video
    file_id = video.file_id
    caption = update.message.caption or ""
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("INSERT INTO files (user_id, file_id, file_type, caption) VALUES (?,?,?,?)",
              (update.effective_user.id, file_id, "video", caption))
    conn.commit()
    conn.close()
    await update.message.reply_text("✅ تم حفظ الفيديو!")

async def list_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("SELECT id, file_type, caption, date FROM files WHERE user_id=?",
              (update.effective_user.id,))
    rows = c.fetchall()
    conn.close()
    if not rows:
        await update.message.reply_text("📭 لا توجد ملفات.")
        return
    text = "📁 ملفاتك:\n\n"
    for row in rows:
        text += f"🔹 رقم [{row[0]}] نوع: {row[1]} - {row[2] or 'بدون وصف'}\n"
    await update.message.reply_text(text)

async def get_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    if not context.args:
        await update.message.reply_text("مثال: /get 3")
        return
    file_id_num = int(context.args[0])
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("SELECT file_id, file_type FROM files WHERE id=? AND user_id=?",
              (file_id_num, update.effective_user.id))
    row = c.fetchone()
    conn.close()
    if not row:
        await update.message.reply_text("❌ لا يوجد ملف بهذا الرقم.")
        return
    file_id, file_type = row
    if file_type == "photo":
        await update.message.reply_photo(file_id)
    elif file_type == "video":
        await update.message.reply_video(file_id)

async def delete_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    if not context.args:
        await update.message.reply_text("مثال: /delete 3")
        return
    file_id_num = int(context.args[0])
    conn = sqlite3.connect("vault.db")
    c = conn.cursor()
    c.execute("DELETE FROM files WHERE id=? AND user_id=?",
              (file_id_num, update.effective_user.id))
    conn.commit()
    conn.close()
    await update.message.reply_text("🗑️ تم حذف الملف.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    await update.message.reply_text(
        "مرحباً! 👋\n\n"
        "📤 أرسل صورة أو فيديو لحفظه\n\n"
        "/list - عرض كل الملفات\n"
        "/get 3 - استرجاع الملف رقم 3\n"
        "/delete 3 - حذف الملف رقم 3"
    )

def main():
    init_db()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", list_files))
    app.add_handler(CommandHandler("get", get_file))
    app.add_handler(CommandHandler("delete", delete_file))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.VIDEO, handle_video))
    print("✅ البوت يعمل الآن...")
    app.run_polling()

if __name__ == "__main__":
    main()