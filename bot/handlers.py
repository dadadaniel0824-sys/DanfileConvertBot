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
        # Try to edit; if it fails (e.g. message contains a document), send a new one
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
