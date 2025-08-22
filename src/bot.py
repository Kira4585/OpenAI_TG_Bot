from config import TG_BOT_API_KEY
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
    MessageHandler,
    filters
)
from utils import load_messages_for_bot
from openapi_client import OpenAiClient
import asyncio
import logging

logging.basicConfig(level=logging.INFO)

client = OpenAiClient()

PERSONAS = ["Ейнштейн", "Шевченко", "Кобейн"]
QUIZ_TOPICS = ["Історія", "Наука", "Мистецтво"]

# --- Безпечний виклик GPT ---
async def safe_ask(prompt: str, retries: int = 3, delay: int = 2) -> str:
    for attempt in range(retries):
        try:
            response = await client.ask(prompt)
            if response and response.strip():
                return response
        except Exception as e:
            logging.error(f"GPT error: {e}. Attempt {attempt + 1} of {retries}")
        await asyncio.sleep(delay)
    return "Вибач, зараз я не можу відповісти. Спробуй ще раз пізніше."


# --- Допоміжна функція для отримання чату ---
def get_chat_message(update: Update):
    return update.message if update.message else update.callback_query.message


# --- /start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    keyboard = [
        [InlineKeyboardButton("Говорити з відомою особистістю", callback_data="talk")],
        [InlineKeyboardButton("Пройти квіз", callback_data="quiz")],
        [InlineKeyboardButton("Випадковий факт", callback_data="random")],
        [InlineKeyboardButton("ChatGPT", callback_data="gpt")],
        [InlineKeyboardButton("Перекладач", callback_data="translate")],
        [InlineKeyboardButton("Рекомендації", callback_data="recommend")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    chat = get_chat_message(update)
    with open("resources/images/main.jpg", "rb") as photo:
        await chat.reply_photo(photo, caption=load_messages_for_bot("main"), reply_markup=reply_markup)


# --- /talk ---
async def talk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "talk"
    keyboard = [[InlineKeyboardButton(name, callback_data=f"persona_{name}")] for name in PERSONAS]
    keyboard.append([InlineKeyboardButton("Закінчити", callback_data="start")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    chat = get_chat_message(update)
    with open("resources/images/talk.jpg", "rb") as photo:
        await chat.reply_photo(photo, caption="Оберіть відому особистість для діалогу:", reply_markup=reply_markup)


# --- /quiz ---
async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "quiz"
    context.user_data["quiz_score"] = 0
    keyboard = [[InlineKeyboardButton(topic, callback_data=f"quiz_{topic}")] for topic in QUIZ_TOPICS]
    keyboard.append([InlineKeyboardButton("Закінчити", callback_data="start")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    chat = get_chat_message(update)
    with open("resources/images/quiz.jpg", "rb") as photo:
        await chat.reply_photo(photo, caption="Оберіть тему квізу:", reply_markup=reply_markup)


# --- /random ---
async def random_fact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = get_chat_message(update)
    fact = await safe_ask("Розкажи випадковий цікавий факт")
    keyboard = [
        [InlineKeyboardButton("Хочу ще факт", callback_data="random")],
        [InlineKeyboardButton("Закінчити", callback_data="start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await chat.reply_text(fact, reply_markup=reply_markup)


# --- /gpt ---
async def gpt_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "gpt"
    chat = get_chat_message(update)
    keyboard = [
        [InlineKeyboardButton("Хочу ще повідомлення", callback_data="gpt")],
        [InlineKeyboardButton("Закінчити", callback_data="start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    with open("resources/images/gpt.jpg", "rb") as photo:
        await chat.reply_photo(photo, caption="Напишіть повідомлення, щоб отримати відповідь від ChatGPT.", reply_markup=reply_markup)


# --- /translate ---
async def translate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "translate"
    chat = get_chat_message(update)
    keyboard = [
        [InlineKeyboardButton("Закінчити", callback_data="start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    with open("resources/images/translate.jpg", "rb") as photo:
        await chat.reply_photo(photo, caption="Напишіть текст, і я перекладу його англійською або українською.", reply_markup=reply_markup)


# --- /recommend ---
async def recommend_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "recommend"
    chat = get_chat_message(update)
    keyboard = [
        [InlineKeyboardButton("Закінчити", callback_data="start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    with open("resources/images/recommend.jpg", "rb") as photo:
        await chat.reply_photo(photo, caption="Напишіть: 'книга', 'фільм' або 'музика', щоб отримати рекомендацію.", reply_markup=reply_markup)


# --- callback ---
async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "talk":
        await talk(update, context)
    elif data == "quiz":
        await quiz(update, context)
    elif data == "random":
        await random_fact(update, context)
    elif data == "gpt":
        await gpt_command(update, context)
    elif data == "translate":
        await translate_command(update, context)
    elif data == "recommend":
        await recommend_command(update, context)
    elif data.startswith("persona_"):
        persona = data.split("_", 1)[1]
        context.user_data["persona"] = persona
        chat = get_chat_message(update)
        await chat.reply_text(f"Тепер ви говорите з {persona}. Напишіть повідомлення:")
    elif data.startswith("quiz_"):
        topic = data.split("_", 1)[1]
        context.user_data["quiz_topic"] = topic
        question = await safe_ask(f"Задай одне питання з теми {topic} з чотирма варіантами відповідей.")
        chat = get_chat_message(update)
        await chat.reply_text(question)
    elif data == "start":
        await start(update, context)


# --- message ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    mode = context.user_data.get("mode")

    if mode == "talk":
        persona = context.user_data.get("persona")
        if persona:
            response = await safe_ask(f"Відповідай як {persona}: {user_text}")
            await update.message.reply_text(response)
        else:
            await update.message.reply_text("Спочатку оберіть особистість!")

    elif mode == "quiz":
        topic = context.user_data.get("quiz_topic")
        if topic:
            result = await safe_ask(f"Користувач відповів '{user_text}'. Перевір правильність і поясни.")
            score = context.user_data.get("quiz_score", 0)
            if "правильна" in result.lower() or "correct" in result.lower():
                context.user_data["quiz_score"] = score + 1
                score += 1
            keyboard = [
                [InlineKeyboardButton("Ще питання", callback_data=f"quiz_{topic}")],
                [InlineKeyboardButton("Змінити тему", callback_data="quiz")],
                [InlineKeyboardButton("Закінчити", callback_data="start")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(f"{result}\nВаш рахунок: {score}", reply_markup=reply_markup)
        else:
            await update.message.reply_text("Спочатку оберіть тему квізу!")

    elif mode == "random":
        await random_fact(update, context)

    elif mode == "gpt":
        response = await safe_ask(user_text)
        keyboard = [
            [InlineKeyboardButton("Хочу ще повідомлення", callback_data="gpt")],
            [InlineKeyboardButton("Закінчити", callback_data="start")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(response, reply_markup=reply_markup)

    elif mode == "translate":
        response = await safe_ask(f"Переклади цей текст українською або англійською, залежно від мови: {user_text}")
        await update.message.reply_text(response)

    elif mode == "recommend":
        response = await safe_ask(f"Дай одну цікаву рекомендацію ({user_text}) з коротким описом.")
        await update.message.reply_text(response)

    else:
        await update.message.reply_text("Скористайтеся /start, щоб почати.")


# --- main ---
def main():
    app = ApplicationBuilder().token(TG_BOT_API_KEY).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("talk", talk))
    app.add_handler(CommandHandler("quiz", quiz))
    app.add_handler(CommandHandler("random", random_fact))
    app.add_handler(CommandHandler("gpt", gpt_command))
    app.add_handler(CommandHandler("translate", translate_command))
    app.add_handler(CommandHandler("recommend", recommend_command))

    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()


if __name__ == "__main__":
    main()
