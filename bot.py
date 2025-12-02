import os
import pandas as pd
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

# Get current directory of this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Construct path to CSV relative to script location
csv_path = os.path.join(BASE_DIR, "SMC Base File for chatbot.csv")

# Load CSV file
df = pd.read_csv(csv_path)

# Your bot token from environment variables
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Columns to search in
SEARCH_COLUMNS = [
   "cat_name_tam",
   "subcat_name_tam",
   "itemneed_name_tam",
   "reference_need_name",
   "Resolution need name",
   "needopt_name_tam",
   "subneed_name"
]

async def search_keyword(update: Update, context: ContextTypes.DEFAULT_TYPE):
   query = update.message.text.strip()

   # Split input on spaces (simple tokenizer)
   query_parts = query.split()

   # Build mask: True for rows where ALL query parts are found in ANY of the search columns
   mask = df[SEARCH_COLUMNS].apply(
       lambda row: all(
           any(query_part.lower() in str(cell).lower() for cell in row)
           for query_part in query_parts
       ),
       axis=1
   )

   results = df[mask].drop_duplicates(subset=SEARCH_COLUMNS)

   if results.empty:
       await update.message.reply_text("❌ No matching SMC data found.")
       return

   # Prepare message to send
   message_lines = []
   for idx, row in enumerate(results[SEARCH_COLUMNS].itertuples(index=False), 1):
       # Clean values, skip empty/nan
       clean_values = [str(val) for val in row if pd.notna(val) and str(val).strip() != ""]
       line = f"{idx}. " + " → ".join(clean_values)
       message_lines.append(line)

   # Telegram message limit ~4096 chars
   final_message = "\n\n".join(message_lines)
   await update.message.reply_text(final_message[:4000])

if __name__ == "__main__":
   app = ApplicationBuilder().token(BOT_TOKEN).build()
   app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_keyword))
   print("Bot running...")
   app.run_polling()
