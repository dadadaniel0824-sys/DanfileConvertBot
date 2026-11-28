from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def main_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("📄 Word to PDF", callback_data="word_to_pdf")],
        [InlineKeyboardButton("📝 PDF to Word", callback_data="pdf_to_word")],
        [InlineKeyboardButton("📑 PDF to TXT", callback_data="pdf_to_txt")],
        [InlineKeyboardButton("🖼 Images to PDF", callback_data="images_to_pdf")],
        [
            InlineKeyboardButton("❓ Help", callback_data="help"),
            InlineKeyboardButton("ℹ️ About", callback_data="about"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)

def back_home() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("🔙 Back", callback_data="back_home")],
        [InlineKeyboardButton("🏠 Home", callback_data="home")],
    ]
    return InlineKeyboardMarkup(keyboard)

def after_conversion() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("🏠 Home", callback_data="home")],
    ]
    return InlineKeyboardMarkup(keyboard)
