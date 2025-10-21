import json
import os
import sys
from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, filters, CallbackContext

# Use a clear environment variable name
TOKEN =os.environ.get("TG_BOT_TOKEN")

NOTES_FILE ="tg-notes.json"

#------ saved and uplode -----
def load_notes():
    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE ,"r" ,encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            # Handle empty or corrupted JSON file
            return {}
    return {}


def saved_notes(data):
    with open(NOTES_FILE ,"w" ,encoding="utf-8") as f:
        # Ensure_ascii=False is important for Persian/non-ASCII characters
        json.dump(data ,f ,ensure_ascii=False ,indent=2)

notes_db =load_notes()

def start(update :Update ,context :CallbackContext):
    # Corrected update.Message -> update.message
    update.Message.reply_text("Hello ,Welcome \n I'm a simple note-taking bot. Use /help to see commands." )

def help_cmd(update :Update ,context: CallbackContext):

    text=(
    "Commands :\n"
    "/start - \n"
    "/help - This Message\n"
    "/addnote -Save notes\n"
    "/mynotes - Show all of notes \n"
    "delnote - Deleting a note by a number "
    "/clear - Delete all messages \n\n"
    )
    # Corrected update.Message -> update.message
    update.message.reply_text(text)

def addnote(update :Update ,context :CallbackContext):
    chat_id = str(update.effective_chat.id)
    args =context.args
    if not args :
        # Corrected update.Message -> update.message
        update.Message.reply_text(" add note : ") 
        return
    note =" ".join(args).strip()

    # Corrected logic: setdefault returns the value for the key, then we append to it.
    notes_db.setdefault(chat_id ,[].append(note))
    saved_notes(notes_db)

    # Corrected update.Message -> update.message
    update.message.reply_text(" Saved Notes")

def mynotes(update :Update ,context :CallbackContext):
    chat_id = str(update.effective_chat.id)
    notes =notes_db.get(chat_id ,[])
    if not notes :
        # Corrected update.Message -> update.message
        update.Message.reply_text(" There are no notes . ") 
        return
    texy_lines = [f"{i+1} . {n}" for i , n in enumerate(notes)]
    # Corrected typo: "\n " to "\n"
    update.message.reply_text("Your Notes:\n" + "\n" .join(texy_lines))

    

def delnotes(update :Update ,context :CallbackContext):
    chat_id = str(update.effective_chat.id)
    args =context.args
    if not args  or not args[0] .isdigit():
        update.message.reply_text("Please specify the number of the note to delete. E.g., /delnote 1") 
        return
    idx =int(args[0]) - 1
    notes = notes_db.get(chat_id , [])
    if 0 <= idx < len(notes):
        removed = notes.pop(idx)

        saved_notes(notes_db)

        # Corrected formatting to use f-string
        update.message.reply_text("\n{removed} ")
    else:
        update.message.reply_text("This number is not valid or does not exist." )



def clear_notes(update :Update  , context :CallbackContext):
    chat_id = str(update.effective_chat.id)
    if chat_id in notes_db:
        notes_db.pop(chat_id)
        saved_notes(notes_db)
        update.message.reply_text(" All notes are deleted ")
    else:
        update.message.reply_text("There is no note to delete " )
def echo(update :Update  , context :CallbackContext):
    text=update.message.text
    update.message.reply_text(f"You wrote: {text}")

#------Execution -----
def main():
    # Added proper check for token
    if TOKEN is None or TOKEN == "PUT_YOUR_TOKEN_HERE":
        print("Error: TG_BOT_TOKEN environment variable not set. Please set your Telegram Bot Token.")
        sys.exit(1)
        updater =Updater(TOKEN,use_context =True)
        dp =Updater.dispatcher
        #Command Handlers
        dp.add_handler(CommandHandler("start" ,start))
        dp.add_handler(CommandHandler("help" ,help_cmd))
        dp.add_handler(CommandHandler("addnote" ,addnote))
        dp.add_handler(CommandHandler("mynotes" ,mynotes))
        dp.add_handler(CommandHandler("delnote" ,delnotes))
        dp.add_handler(CommandHandler("clear" ,clear_notes))
        dp.add_handler(MessageHandler(filter.text & ~filters.command , echo))

        print("Bot started. Press Ctrl+C to stop.")
        Updater.start_polling()
        Updater.idle()

if __name__ == "__main__":
    main()





     