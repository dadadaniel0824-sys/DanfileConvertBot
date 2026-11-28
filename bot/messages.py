WELCOME = (
    "👋 Welcome to DanFileConvertBot!\n\n"
    "Your simple document conversion assistant.\n\n"
    "Convert your documents quickly and easily without leaving Telegram.\n\n"
    "📄 Word to PDF\n"
    "📝 PDF to Word\n"
    "📑 PDF to TXT\n"
    "🖼 Images to PDF\n\n"
    "Select an option below to get started."
)

HELP = (
    "📖 **Help**\n\n"
    "1. Choose a conversion option from the menu.\n"
    "2. Upload the required file.\n"
    "3. Wait for the bot to convert and return it.\n\n"
    f"Maximum file size: 20 MB.\n"
    "Supported formats: .docx, .pdf, .txt, images.\n\n"
    "For PDF to Word: scanned/image-only PDFs require OCR and are not supported yet."
)

ABOUT = (
    "ℹ️ **About DanFileConvertBot**\n\n"
    "A lightweight document conversion bot built with Python and "
    "python-telegram-bot. Converts Word→PDF, PDF→Word, PDF→TXT.\n\n"
    "Files are processed temporarily and deleted immediately after conversion."
)

PROCESSING = "⏳ Your document is being converted. Please wait..."
SUCCESS = "✅ Conversion successful!"
ERROR_GENERIC = "❌ Something went wrong. Please try again."
ERROR_SIZE = f"❌ File is too large. Maximum size is 20 MB."
ERROR_EXT = "❌ Unsupported file type. Please upload the correct format."
ERROR_SCANNED_PDF = (
    "⚠️ This PDF appears to be scanned or image-only. "
    "OCR is required but not yet supported. Please upload a text-based PDF."
)
ERROR_PASSWORD_PDF = "🔒 This PDF is password-protected and cannot be converted."
ERROR_NO_FILE = "📎 Please upload a file after selecting a conversion option."
