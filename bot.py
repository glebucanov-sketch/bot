import logging
import random
from datetime import datetime, time
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = '8018869175:AAGfxxxiVilIWufJYTW0foA63pSUFkB0LLs'
CHAT_ID = 1003087531660

USERNAMES = [
    '@yujit4do_rii',
    '@tarbz2ThisBruhLoverGrass',
    '@krsenear',
    '@Bill_official',
    '@LICHENchikatilo',
    '@zigoslav0v',
    '@yudhrk27'
]

HAMSTER_STICKERPACK = "HWyifw_by_stickers_stealer_bot"

user_stats = {user: 0 for user in USERNAMES}
daily_gypsy_type = {}

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

def get_gypsy_type():
    types = [
        "весёлый цыганин 😜", "хитрый цыганин 🧐", "ленивый цыганин 😴",
        "энергичный цыганин ⚡", "загадочный цыганин 🃏", "главный цыганин 👑",
        "скромный цыганин 🙈", "громкий цыганин 📢"
    ]
    return random.choice(types)

def get_hamster_fact():
    facts = [
        "🐹 Хомяки могут запасать еду в защёчных мешках весом до 20% от массы тела!",
        "🐹 В дикой природе хомяки живут в норах глубиной до 1,5 метров.",
        "🐹 Хомяки видят мир чёрно-белым, но отлично чувствуют движение.",
        "🐹 В Китае хомяков держали как живую сигнализацию — они пищат при приближении змей.",
        "🐹 Хомяк может пробежать до 10 км за ночь в колесе.",
        "🐹 У хомяков 4 пальца на передних лапах и 5 на задних.",
        "🐹 Золотистый хомяк был открыт учёными только в 1930 году!",
        "🐹 Хомяки не умеют падать — могут получить травму даже с небольшой высоты.",
        "🐹 Самый маленький хомяк — карликовый (5-6 см), самый большой — обыкновенный (до 35 см).",
        "🐹 Хомяки обожают танцевать под музыку и запоминают ритм."
    ]
    return random.choice(facts)

STORIES = {
    "1": {"name": "🐹 Великое семечко", "start_text": "Ты, отважный хомяк-воин, нашёл легендарное семечко. Оно светится и манит тебя. Что будешь делать?",
          "options": [("Съесть его!", "story_1_eat"), ("Отнести вождю цыган", "story_1_give")]},
    "2": {"name": "⚔️ Нашествие диких котов", "start_text": "Табор атакуют дикие коты! Ты должен защитить своих. Твой план?",
          "options": [("Построить баррикады из колёс", "story_2_barricade"), ("Натравить на них стаю хомяков-камикадзе", "story_2_hamsters")]},
    "3": {"name": "💰 Проклятое золото", "start_text": "Ты нашёл мешочек с золотыми монетами. Но он проклят: каждый, кто возьмёт, становится хомяком. Твои действия?",
          "options": [("Взять золото себе", "story_3_take"), ("Отнести золото обратно в нору", "story_3_return")]},
    "4": {"name": "🎭 Цыганский балаган", "start_text": "Ты попал в цыганский балаган. Гадалка предлагает предсказать судьбу. Что выберешь?",
          "options": [("Погадать на семечках", "story_4_seeds"), ("Посмотреть представление с хомяками", "story_4_show")]},
    "5": {"name": "🚀 Полёт на хомячьей тяге", "start_text": "Ты построил ракету, работающую на хомячьей силе. Готов к старту?",
          "options": [("Поехали!", "story_5_go"), ("Проверить ещё раз двигатель", "story_5_check")]},
    "6": {"name": "🕵️ Шпионские страсти", "start_text": "Ты заподозрил, что в табор заслан шпион из конкурирующей стаи хомяков. Как его вычислить?",
          "options": [("Устроить соревнование по поеданию семечек", "story_6_contest"), ("Следить за ним ночью", "story_6_watch")]},
    "7": {"name": "🎲 Подпольный тотализатор", "start_text": "Хомяки организовали подпольные бега на колёсах. Ты хочешь принять участие, но цыгане предлагают пари. Что выберешь?",
          "options": [("Поставить на себя", "story_7_bet_self"), ("Поставить на хомяка-чемпиона", "story_7_bet_champ")]},
    "8": {"name": "🌋 Подземелье хомяка-мутанта", "start_text": "В подземной норе обнаружили гигантского хомяка-мутанта. Он охраняет сундук с сокровищами. Твой план?",
          "options": [("Красться мимо", "story_8_sneak"), ("Вступить в переговоры", "story_8_talk")]},
    "9": {"name": "⚡ Гонки на хомячьей упряжке", "start_text": "Стартуют ежегодные гонки на хомячьих упряжках! Ты участвуешь. Какую стратегию выберешь?",
          "options": [("Экономить силы в начале", "story_9_save"), ("Устроить спринт с самого старта", "story_9_sprint")]},
    "10": {"name": "🎁 День рождения цыганского барона", "start_text": "У цыганского барона день рождения. Что подаришь?",
          "options": [("Золотую клетку для хомяка", "story_10_cage"), ("Мешок отборных семечек", "story_10_seeds")]}
}

def get_ending(choice):
    endings = {
        "story_1_eat": "Ты съел семечко и... превратился в гигантского хомяка! Теперь ты король табора. Победа! 🏆",
        "story_1_give": "Вождь цыган взял семечко, но взамен дал тебе мешок золота. Ты купил колесо своей мечты! 💰",
        "story_2_barricade": "Коты разнесли баррикады, но ты успел спрятаться. Война проиграна, но ты жив. 💔",
        "story_2_hamsters": "Хомяки-камикадзе отвлекли котов, ты спас табор! Тебя наградили орденом Семечка. 🎖️",
        "story_3_take": "Ты взял золото и превратился в хомяка. Теперь ты богатый, но пушистый хомяк. Двойная удача? 🐹💸",
        "story_3_return": "Проклятие рассеялось. Цыгане сделали тебя почётным бароном за честность. 👑",
        "story_4_seeds": "Гадалка напророчила тебе путь, полный семечек и приключений. Сбывается! 🔮",
        "story_4_show": "Представление заворожило тебя. Ты забыл о времени и остался жить в балагане. 🎪",
        "story_5_go": "Ты улетел далеко-далеко и нашёл планету, где реки из семечек. Счастье! 🚀🌌",
        "story_5_check": "Ты обнаружил неисправность и починил ракету. Через год ты всё же полетел. Терпение вознаграждено! 🛠️",
        "story_6_contest": "Шпион обжёгся и выдал себя. Ты поймал его и получил награду. 🕵️‍♂️",
        "story_6_watch": "Шпион заметил слежку и сбежал. Ты остался ни с чем. 😔",
        "story_7_bet_self": "Ты проиграл гонку и остался без семечек. Но зато приобрёл опыт. 🤕",
        "story_7_bet_champ": "Чемпион победил, ты сорвал куш! Теперь ты богатый хомяк. 🥇",
        "story_8_sneak": "Ты утащил сундук, но мутант проснулся и погнался за тобой. Ты бежал трое суток... но сокровища твои! 💎",
        "story_8_talk": "Мутант оказался умным и добрым. Он отдал тебе сундук в обмен на твоё обещание навещать его. 🤝",
        "story_9_save": "Ты финишировал третьим. Достойный результат! 🥉",
        "story_9_sprint": "Ты выдохся на полпути и пришёл последним. В следующий раз не торопись. 😅",
        "story_10_cage": "Барону понравилась клетка. Он поселил в ней хомяка, а тебе дал титул Хранителя Золотых Ключей. 🔑",
        "story_10_seeds": "Барон рассыпал семечки и устроил пир. Ты наелся до отвала и стал пухлым хомяком. 🥜"
    }
    return endings.get(choice, "История закончилась неожиданно... Конец? 🤔")

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [KeyboardButton("/gypsy")],
        [KeyboardButton("/stats"), KeyboardButton("/today")],
        [KeyboardButton("/hamster"), KeyboardButton("/joke")],
        [KeyboardButton("/story")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    await update.message.reply_text("Выбери команду:", reply_markup=reply_markup)

async def daily_message(context: ContextTypes.DEFAULT_TYPE):
    target = random.choice(USERNAMES)
    user_stats[target] += 1
    phrases = [
        f"{target} ты цыганин огурец!",
        f"{target} сегодня ты главный цыган!",
        f"{target} ого, да это же цыганин дня!",
        f"{target} ты цыганин норка бе!",
        f"{target} ты цыганин ученый ты умный!",
        f"{target} тссс.. кажется ты шпион хомячек!",
        f"{target} ты состишь в команде цыганей наемников ты медик!",
        f"{target} ты состишь в команде цыганей наемников ты пироман!",
        f"{target} ты состишь в команде цыганей наемников ты подрывник!",
        f"{target} ты состишь в команде цыганей наемников ты пулеметчик!",
        f"{target} ты состишь в команде цыганей наемников ты снайпер!",
        f"{target} ты состишь в команде цыганей наемников ты инженер!",
        f"{target} ты состишь в команде цыганей наемников ты егор да просто егор!",
        f"{target} ты цыганин милионер!",
        f"{target} ты цыганин пвгуд!",
        f"{target} ты цыганин музыкант ПЯТЬ!",
        f"{target} ты цыганин поедатель бургеров!",
        f"{target} ты цыганин создатель всего срущего и арсений молодец!"
    ]
    message = random.choice(phrases)
    try:
        await context.bot.send_message(chat_id=CHAT_ID, text=message)
        logger.info(f"Sent: {message}")
    except Exception as e:
        logger.error(f"Failed to send: {e}")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я бот-цыган с хомяками 🤠🐹\nВот список команд:")
    await main_menu(update, context)

async def gypsy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    target = random.choice(USERNAMES)
    user_stats[target] += 1
    gypsy_phrases = [
        f"{target} ты цыганин огурец!",
        f"{target} сегодня ты главный цыган!",
        f"{target} ого, да это же цыганин дня!",
        f"{target} ты цыганин норка бе!",
        f"{target} ты цыганин ученый ты умный!",
        f"{target} тссс.. кажется ты шпион хомячек!",
        f"{target} ты состишь в команде цыганей наемников ты медик!",
        f"{target} ты состишь в команде цыганей наемников ты пироман!",
        f"{target} ты состишь в команде цыганей наемников ты подрывник!",
        f"{target} ты состишь в команде цыганей наемников ты пулеметчик!",
        f"{target} ты состишь в команде цыганей наемников ты снайпер!",
        f"{target} ты состишь в команде цыганей наемников ты инженер!",
        f"{target} ты состишь в команде цыганей наемников ты егор да просто егор!",
        f"{target} ты цыганин милионер!",
        f"{target} ты цыганин пвгуд!",
        f"{target} ты цыганин музыкант ПЯТЬ!",
        f"{target} ты цыганин поедатель бургеров!",
        f"{target} ты цыганин создатель всего срущего и арсений молодец!"
    ]
    message = random.choice(gypsy_phrases)
    await update.message.reply_text(message)
    await main_menu(update, context)

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    table = "📊 *Общая статистика цыган*\n\n"
    sorted_users = sorted(user_stats.items(), key=lambda x: x[1], reverse=True)
    for user, count in sorted_users:
        table += f"{user}: {count} раз(а)\n"
    await update.message.reply_text(table, parse_mode='Markdown')
    await main_menu(update, context)

async def today_gypsy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    username = f"@{user.username}" if user.username else user.first_name
    if username not in daily_gypsy_type:
        daily_gypsy_type[username] = get_gypsy_type()
    gypsy_type = daily_gypsy_type[username]
    await update.message.reply_text(f"{username}, сегодня ты — {gypsy_type}!")
    await main_menu(update, context)

async def hamster(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if random.random() < 0.1:
        try:
            sticker_set = await context.bot.get_sticker_set(HAMSTER_STICKERPACK)
            if sticker_set.stickers:
                random_sticker = random.choice(sticker_set.stickers)
                await update.message.reply_sticker(random_sticker.file_id)
                await update.message.reply_text("хомяка застрелили 💀🔫")
            else:
                raise ValueError("No stickers in set")
        except Exception as e:
            logger.error(f"Sticker error: {e}")
            await update.message.reply_text(get_hamster_fact())
    else:
        await update.message.reply_text(get_hamster_fact())
    await main_menu(update, context)

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    jokes_list = [
        "Встречаются два цыгана. Один: — Слышал, наш табор хомяка завёл? — И что он делает? — Колесо воровства крутит! 🤣",
        "Хомяк цыгану: — Погадай, сколько семечек я съем за зиму? Цыган: — Все твои!",
        "Цыган продаёт хомяка. Покупатель: — А что он умеет? — Время показывать! — Как? — Колесо крутит — пора есть, не крутит — спит.",
        "Почему хомяк не играет с цыганами в карты? — Потому что они прячут туза в рукаве, а у него только семечки за щекой!",
        "Хомяк — идеальный цыган: живёт в таборе (клетке), любит блестящее (колёса) и думает, как утащить побольше припасов."
    ]
    await update.message.reply_text(random.choice(jokes_list))
    await main_menu(update, context)

async def story_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for sid, data in STORIES.items():
        keyboard.append([InlineKeyboardButton(data["name"], callback_data=f"story_{sid}")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("📖 Выбери историю для Хомячьих войн:", reply_markup=reply_markup)
    await main_menu(update, context)

async def story_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data.startswith("story_"):
        parts = data.split("_")
        if len(parts) == 2 and parts[1].isdigit():
            story_id = parts[1]
            story = STORIES[story_id]
            keyboard = [[InlineKeyboardButton(opt[0], callback_data=opt[1]) for opt in story["options"]]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text=story["start_text"], reply_markup=reply_markup)
        else:
            ending = get_ending(data)
            await query.edit_message_text(text=ending)
            await main_menu(update, context)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "📖 *Команды бота:*\n\n"
        "/gypsy — назвать случайного цыгана\n"
        "/stats — общая статистика\n"
        "/today — какой ты сегодня цыганин\n"
        "/hamster — факт о хомяках (иногда стикер)\n"
        "/joke — случайная шутка про хомяков и цыган\n"
        "/story — Хомячьи войны (интерактивные истории)\n"
        "/help — это сообщение"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')
    await main_menu(update, context)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == "/start":
        await start(update, context)
    elif text == "/gypsy":
        await gypsy(update, context)
    elif text == "/stats":
        await show_stats(update, context)
    elif text == "/today":
        await today_gypsy(update, context)
    elif text == "/hamster":
        await hamster(update, context)
    elif text == "/joke":
        await joke(update, context)
    elif text == "/story":
        await story_menu(update, context)
    elif text == "/help":
        await help_command(update, context)
    else:
        await update.message.reply_text("Неизвестная команда. Используй /start для меню.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("gypsy", gypsy))
    app.add_handler(CommandHandler("stats", show_stats))
    app.add_handler(CommandHandler("today", today_gypsy))
    app.add_handler(CommandHandler("hamster", hamster))
    app.add_handler(CommandHandler("joke", joke))
    app.add_handler(CommandHandler("story", story_menu))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(story_callback))

    target_time = time(hour=10, minute=0)
    app.job_queue.run_daily(daily_message, target_time, days=tuple(range(7)))

    print("Bot started!")
    app.run_polling()

if __name__ == '__main__':
    main()