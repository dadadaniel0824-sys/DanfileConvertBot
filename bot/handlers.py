import logging
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes

from config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB
from bot import messages, keyboards
from bot.converter import (
    docx_to_pdf, pdf_to_docx, pdf_to_txt,
    ConversionError, ScannedPDFError, PasswordProtectedPDFError,
)
from utils.file_utils import (
    validate_extension, check_file_size, create_user_temp_dir,
    safe_cleanup, original_stem,
)

logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.clear()
    await update.message.reply_text(
        messages.WELCOME, reply_markup=keyboards.main_menu(),
    )


async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "help":
        await query.edit_message_text(messages.HELP, reply_markup=keyboards.back_home())
        return
    if data == "about":
        await query.edit_message_text(messages.ABOUT, reply_markup=keyboards.back_home())
        return
    if data in ("home", "back_home"):
        context.user_data.pop("mode", None)
        try:
            await query.edit_message_text(
                messages.WELCOME, reply_markup=keyboards.main_menu()
            )
        except Exception:
            await context.bot.send_message(
                chat_id=query.message.chat_id,
                text=messages.WELCOME,
                reply_markup=keyboards.main_menu(),
            )
        return

    mode_map = {
        "word_to_pdf": ("word_to_pdf", "📄 Please upload a .docx file."),
        "pdf_to_word": ("pdf_to_word", "📝 Please upload a .pdf file."),
        "pdf_to_txt": ("pdf_to_txt", "📑 Please upload a .pdf file."),
        "images_to_pdf": (None, "🖼 Images to PDF is coming soon."),
    }
    if data in mode_map:
        mode, prompt = mode_map[data]
        if mode is None:
            await query.edit_message_text(prompt, reply_markup=keyboards.back_home())
            return
        context.user_data["mode"] = mode
        await query.edit_message_text(prompt, reply_markup=keyboards.back_home())


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    mode = context.user_data.get("mode")
    if not mode:
        await update.message.reply_text(
            messages.ERROR_NO_FILE, reply_markup=keyboards.main_menu(),
        )
        return

    doc = update.message.document
    if doc is None:
        await update.message.reply_text(messages.ERROR_NO_FILE)
        return

    if not validate_extension(doc.file_name, ALLOWED_EXTENSIONS):
        await update.message.reply_text(messages.ERROR_EXT)
        return

    if not check_file_size(doc.file_size):
        await update.message.reply_text(messages.ERROR_SIZE)
        return

    status_msg = await update.message.reply_text(messages.PROCESSING)

    session_dir = create_user_temp_dir(update.effective_user.id)
    try:
        tg_file = await doc.get_file()
        input_name = doc.file_name or f"file{Path(doc.file_name or '').suffix}"
        input_path = session_dir / input_name
        await tg_file.download_to_drive(custom_path=input_path)

        if mode == "word_to_pdf":
            if not input_name.lower().endswith(".docx"):
                raise ConversionError("Please upload a .docx file.")
            output_path = await docx_to_pdf(input_path, session_dir)
        elif mode == "pdf_to_word":
            output_path = await pdf_to_docx(input_path, session_dir)
        elif mode == "pdf_to_txt":
            output_path = await pdf_to_txt(input_path, session_dir)
        else:
            raise ConversionError("Unknown conversion mode.")

        await status_msg.edit_text(messages.SUCCESS)
        with open(output_path, "rb") as f:
            await update.message.reply_document(
                document=f,
                filename=output_path.name,
                reply_markup=keyboards.after_conversion(),
            )

    except ScannedPDFError:
        await status_msg.edit_text(messages.ERROR_SCANNED_PDF)
    except PasswordProtectedPDFError:
        await status_msg.edit_text(messages.ERROR_PASSWORD_PDF)
    except ConversionError as exc:
        logger.error("Conversion error: %s", exc)
        await status_msg.edit_text(f"❌ {exc}")
    except Exception:
        logger.exception("Unexpected error")
        await status_msg.edit_text(messages.ERROR_GENERIC)
    finally:
        safe_cleanup(session_dir)
        context.user_data.pop("mode", None)
