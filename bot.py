import os
import base64
import anthropic
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# Получаем токены из переменных окружения
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Инициализация клиента Anthropic
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик фотографий"""
    try:
        processing_msg = await update.message.reply_text("⏳ Обрабатываю документ...")
        
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        
        photo_path = f"temp_{photo.file_id}.jpg"
        await file.download_to_drive(photo_path)
        
        with open(photo_path, "rb") as image_file:
            image_data = base64.standard_b64encode(image_file.read()).decode("utf-8")
        
        os.remove(photo_path)
        
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": """Проанализируй этот документ и извлеки ВСЕ текстовые данные.

Если это паспорт, верни:
- Имя и Фамилия
- Серия и номер
- Дата выдачи
- Кем выдан
- Дата рождения
- Место рождения

Если это банковская карта, верни:
- Номер карты
- Имя держателя (если видно)
- Срок действия
- CVV код (если виден)

Если это другой документ, извлеки все видимые текстовые данные.

Форматируй ответ четко и структурированно. Если какие-то данные не видны, укажи это."""
                        }
                    ],
                }
            ],
        )
        
        extracted_text = message.content[0].text
        
        await processing_msg.delete()
        
        await update.message.reply_text(
            f"📄 *Извлеченные данные:*\n\n{extracted_text}",
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await update.message.reply_text(
            f"❌ Ошибка при обработке: {str(e)}\n\n"
            "Убедитесь, что фото четкое и документ хорошо виден."
        )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик документов (файлов изображений)"""
    try:
        document = update.message.document
        
        if not document.mime_type.startswith('image/'):
            await update.message.reply_text("⚠️ Пожалуйста, отправьте изображение.")
            return
        
        processing_msg = await update.message.reply_text("⏳ Обрабатываю документ...")
        
        file = await context.bot.get_file(document.file_id)
        file_path = f"temp_{document.file_id}.jpg"
        await file.download_to_drive(file_path)
        
        with open(file_path, "rb") as image_file:
            image_data = base64.standard_b64encode(image_file.read()).decode("utf-8")
        
        os.remove(file_path)
        
        media_type = document.mime_type
        
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": """Проанализируй этот документ и извлеки ВСЕ текстовые данные.

Если это паспорт, верни:
- Имя и Фамилия
- Серия и номер
- Дата выдачи
- Кем выдан
- Дата рождения
- Место рождения

Если это банковская карта, верни:
- Номер карты
- Имя держателя (если видно)
- Срок действия
- CVV код (если виден)

Если это другой документ, извлеки все видимые текстовые данные.

Форматируй ответ четко и структурированно. Если какие-то данные не видны, укажи это."""
                        }
                    ],
                }
            ],
        )
        
        extracted_text = message.content[0].text
        
        await processing_msg.delete()
        
        await update.message.reply_text(
            f"📄 *Извлеченные данные:*\n\n{extracted_text}",
            parse_mode="Markdown"
        )
        
    except Exception as e:
        await update.message.reply_text(
            f"❌ Ошибка при обработке: {str(e)}"
        )

def main():
    """Главная функция запуска бота"""
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.Document.IMAGE, handle_document))
    
    print("🤖 Бот запущен и готов к работе!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
```

---

## 📄 Файл 2: requirements.txt

**Скопируйте эти две строки:**
```
python-telegram-bot==21.0
anthropic==0.39.0