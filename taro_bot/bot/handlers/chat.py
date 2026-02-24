from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
import logging

from db.models import async_session
from db import crud
from bot.keyboards.menus import back_button, main_menu
from services.tarot import calculate_life_path, get_zodiac
from agent.luna import ask_luna

router = Router()


# ─── FREE CHAT WITH LUNA ──────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_ask")
async def menu_ask(callback: CallbackQuery):
    await callback.message.edit_text(
        "🔮 *Задай вопрос Луне*\n\n"
        "Напиши любой вопрос о своей жизни, отношениях, будущем — "
        "или просто поговори со мной. Я слушаю...",
        parse_mode="Markdown",
        reply_markup=back_button()
    )


@router.message(F.text & ~F.text.startswith("/"))
async def free_chat(message: Message, state: FSMContext):
    # Check if we're in a specific FSM state — if so, skip
    current_state = await state.get_state()
    if current_state is not None:
        return

    async with async_session() as session:
        user = await crud.get_or_create_user(
            session, message.from_user.id, message.from_user.first_name
        )
        history = await crud.get_history(session, message.from_user.id)

        user_profile = {
            "name": user.name,
            "birth_date": user.birth_date,
            "zodiac_sign": user.zodiac_sign,
            "life_path_number": user.life_path_number,
            "readings_count": user.readings_count
        }

    # Show typing
    await message.bot.send_chat_action(message.chat.id, "typing")

    try:
        response = await ask_luna(
            user_message=message.text,
            user_profile=user_profile,
            history=history
        )
    except Exception as e:
        logging.error(f"Error calling ask_luna: {e}")
        response = (
            "🔮 *Извини, произошла ошибка.*\n\n"
            "Попробуй ещё раз немного позже."
        )

    # Save to history
    async with async_session() as session:
        await crud.add_message(session, message.from_user.id, "user", message.text)
        await crud.add_message(session, message.from_user.id, "assistant", response)

    if len(response) > 4000:
        chunks = [response[i:i+4000] for i in range(0, len(response), 4000)]
        for chunk in chunks:
            await message.answer(chunk, parse_mode="Markdown")
    else:
        await message.answer(response, parse_mode="Markdown", reply_markup=back_button())


# ─── CLEAR HISTORY ────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_clear")
async def clear_history(callback: CallbackQuery):
    async with async_session() as session:
        await crud.clear_history(session, callback.from_user.id)
    await callback.message.edit_text(
        "🧹 *Диалог очищен*\n\nНовая страница. Новые возможности. 🌙",
        parse_mode="Markdown",
        reply_markup=back_button()
    )


# ─── NUMEROLOGY ───────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_numerology")
async def show_numerology(callback: CallbackQuery):
    async with async_session() as session:
        user = await crud.get_user(session, callback.from_user.id)

    if not user or not user.birth_date:
        await callback.message.edit_text(
            "🌟 *Нумерология*\n\n"
            "Чтобы вычислить твоё число жизненного пути, "
            "мне нужна твоя дата рождения.\n\n"
            "Введи /start и заполни профиль.",
            parse_mode="Markdown",
            reply_markup=back_button()
        )
        return

    async with async_session() as session:
        history = await crud.get_history(session, callback.from_user.id)

    user_profile = {
        "name": user.name,
        "birth_date": user.birth_date,
        "zodiac_sign": user.zodiac_sign,
        "life_path_number": user.life_path_number,
        "readings_count": user.readings_count
    }

    await callback.message.edit_text("🌟 *Луна считает числа судьбы...*", parse_mode="Markdown")

    response = await ask_luna(
        user_message=f"Сделай мне полный нумерологический анализ. Моя дата рождения: {user.birth_date}, имя: {user.name}. Вычисли число жизненного пути, число души, число судьбы. Объясни значение каждого числа и свяжи с архетипами Таро.",
        user_profile=user_profile,
        history=history
    )

    if len(response) > 4000:
        chunks = [response[i:i+4000] for i in range(0, len(response), 4000)]
        for i, chunk in enumerate(chunks):
            kb = back_button() if i == len(chunks) - 1 else None
            await callback.message.answer(chunk, parse_mode="Markdown", reply_markup=kb)
    else:
        await callback.message.answer(response, parse_mode="Markdown", reply_markup=back_button())


# ─── ASTROLOGY ────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_astro")
async def show_astro(callback: CallbackQuery):
    async with async_session() as session:
        user = await crud.get_user(session, callback.from_user.id)

    if not user or not user.zodiac_sign:
        await callback.message.edit_text(
            "♈ *Астрология*\n\nМне нужна твоя дата рождения. Введи /start.",
            parse_mode="Markdown",
            reply_markup=back_button()
        )
        return

    async with async_session() as session:
        history = await crud.get_history(session, callback.from_user.id)

    user_profile = {
        "name": user.name,
        "birth_date": user.birth_date,
        "zodiac_sign": user.zodiac_sign,
        "life_path_number": user.life_path_number,
        "readings_count": user.readings_count
    }

    await callback.message.edit_text("♈ *Луна читает звёзды...*", parse_mode="Markdown")

    response = await ask_luna(
        user_message=f"Расскажи мне про мой знак зодиака {user.zodiac_sign}. Какова его энергия сейчас? Какие планетарные транзиты влияют на этот знак в феврале 2026? Дай практические советы для этого периода. Свяжи с картами Таро.",
        user_profile=user_profile,
        history=history
    )

    if len(response) > 4000:
        chunks = [response[i:i+4000] for i in range(0, len(response), 4000)]
        for i, chunk in enumerate(chunks):
            kb = back_button() if i == len(chunks) - 1 else None
            await callback.message.answer(chunk, parse_mode="Markdown", reply_markup=kb)
    else:
        await callback.message.answer(response, parse_mode="Markdown", reply_markup=back_button())
