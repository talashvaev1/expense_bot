import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup

BOT = '8518203744:AAGawgUMBx7xIJTQy1xepxOaPQNfpMTvVio'
bot = telebot.TeleBot(BOT)


@bot.message_handler(commands=['start'])
def start (message):
    user = message.from_user.first_name or message.from_user.username or " "
    bot.send_message(message.chat.id, f'Привет {user}\n'
                                      f'Это БОТ для создания ИИ!\n'
                                      f'И я хочу что бы мы смогли тебе помочь!')


@bot.message_handler(commands=['help'])
def help(message):
    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("ABOUT BOT:", callback_data='about'),
        InlineKeyboardButton("SET UP:", callback_data='setup'),
    )
    bot.send_message(message.chat.id, f"Мы будем вам помогать при любых ситуаций, как вам помочь?\n",
                     reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == 'about':
        bot.send_message(call.message.chat.id, "Это пробный юот для 15 человека\n"
                                               "И мы можем продать эту бот вам!")
    elif call.data == 'setup':
        keyboard = InlineKeyboardMarkup()
        keyboard.add(
            InlineKeyboardButton("Настроить", callback_data='start'),
        )
        bot.send_message(call.message.chat.id, f"Hello us setup \n",
                         reply_markup=keyboard)



if __name__ == '__main__':
    print("Success")
    bot.polling(none_stop=True)