import telebot
import random

import os

TOKEN = os.environ.get('BOT_TOKEN')
if not TOKEN:
    raise RuntimeError('Не задан BOT_TOKEN в переменных окружения')
bot = telebot.TeleBot(TOKEN)

# 2. ВСТАВЬ СВОЙ TELEGRAM ID (узнаешь, написав боту /myid)
ADMIN_ID = 6746697824

users_db = {}

hobbies_list = {
    "1": "Настольные игры 🎲", "2": "Музыка 🎸", "3": "Киберспорт 🎮",
    "4": "Спорт ⚽", "5": "IT / Программирование 💻", "6": "Кино / Сериалы 🎬",
    "7": "Книги / Аниме 📚", "8": "Творчество 🎨"
}

@bot.message_handler(commands=['myid'])
def get_my_id(message):
    bot.send_message(message.chat.id, f"Твой ID: {message.chat.id}")

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.chat.id != ADMIN_ID:
        bot.send_message(message.chat.id, "У вас нет прав администратора.")
        return
    if not users_db:
        bot.send_message(message.chat.id, "База пуста.")
        return
    stats = f"📊 Всего участников: {len(users_db)}\n\n"
    for uid, data in users_db.items():
        stats += f"👤 {data['name']}\nИнтересы: {', '.join(data['hobbies'])}\n\n"
    bot.send_message(message.chat.id, stats)

# --- ОБНОВЛЕННЫЙ СТАРТ ---
@bot.message_handler(commands=['start'])
def start_message(message):
    user_id = message.chat.id
    if user_id in users_db:
        del users_db[user_id]
    
    bot.send_message(user_id, "Привет! 👋 Меня зовут **Sweet Candies** (Сладкие конфетки) 🍬.\nЯ бот проекта «Своя среда».\nДавай найдем тебе напарника! Как тебя зовут?", parse_mode='Markdown')

@bot.message_handler(content_types=['text'])
def handle_text(message):
    user_id = message.chat.id
    text = message.text.strip()

    if text.startswith('/'):
        return

    if user_id not in users_db:
        users_db[user_id] = {"name": text, "hobbies": []}
        hobbies_text = "\n".join([f"{k}. {v}" for k, v in hobbies_list.items()])
        bot.send_message(user_id, f"Приятно познакомиться, {text}! 😎\nВыбери увлечения (напиши цифры через запятую):\n\n{hobbies_text}")

    elif len(users_db[user_id]["hobbies"]) == 0:
        chosen_nums = [n.strip() for n in text.replace(',', ' ').split()]
        chosen_hobbies = [hobbies_list[n] for n in chosen_nums if n in hobbies_list]
        
        if chosen_hobbies:
            users_db[user_id]["hobbies"] = chosen_hobbies
            bot.send_message(user_id, f"Отлично! Твои интересы: {', '.join(chosen_hobbies)}.")
            bot.send_message(user_id, "Сейчас я ищу тебе напарника с такими же интересами... 🔄")
            
            partner_info = find_partner(user_id)
            bot.send_message(user_id, partner_info)
            bot.send_message(user_id, "🗓 Наши главные встречи проходят по СРЕДАМ! Приходи!")
        else:
            bot.send_message(user_id, "Ошибка. Введи цифры из списка (например: 1, 3, 5).")

def find_partner(current_user_id):
    current_hobbies = users_db[current_user_id]["hobbies"]
    best_matches = []
    max_matches = 0

    for other_id, other_data in users_db.items():
        if other_id == current_user_id:
            continue
        
        matches = sum(1 for h in current_hobbies if h in other_data["hobbies"])
                
        if matches > max_matches:
            max_matches = matches
            best_matches = [other_data["name"]]
        elif matches == max_matches and matches > 0:
            best_matches.append(other_data["name"])

    if best_matches:
        chosen_partner = random.choice(best_matches) 
        return f"🎯 Нашел! Твой напарник — {chosen_partner}. Вы совпали по {max_matches} интересам!"
    else:
        return "Пока никого с такими же интересами нет, но я тебя запомнил!"

print("Бот Sweet Candies запущен...")
bot.infinity_polling()
