from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import logging

from db.models import async_session
from db import crud
from bot.keyboards.menus import spread_menu, back_button
from services.tarot import draw_spread, SPREADS
from agent.luna import ask_luna

router = Router()


class SpreadStates(StatesGroup):
    waiting_for_question = State()


# ─── SPREAD MENU ──────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_spread")
async def show_spread_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "🃏 *Выбери тип расклада*\n\n"
        "Каждый расклад — это уникальный разговор с картами.\n"
        "Выбери тот, что резонирует с твоим вопросом:",
        parse_mode="Markdown",
        reply_markup=spread_menu()
    )


# ─── SPREAD SELECTED ──────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("spread_"))
async def spread_selected(callback: CallbackQuery, state: FSMContext):
    spread_type = callback.data.replace("spread_", "")
    spread_info = SPREADS.get(spread_type, SPREADS["one_card"])

    await state.update_data(spread_type=spread_type)
    await state.set_state(SpreadStates.waiting_for_question)

    await callback.message.edit_text(
        f"{spread_info['emoji']} *{spread_info['name']}*\n\n"
        f"_{spread_info['description']}_\n\n"
        "🌙 *Сформулируй свой вопрос* или напиши 'нет вопроса' для общего расклада:",
        parse_mode="Markdown"
    )


# ─── QUESTION RECEIVED → DRAW CARDS ──────────────────────────────────────────

@router.message(SpreadStates.waiting_for_question)
async def process_question(message: Message, state: FSMContext):
    data = await state.get_data()
    spread_type = data.get("spread_type", "one_card")
    question = message.text.strip()

    await state.clear()

    # Typing indicator
    await message.answer("🔮 *Луна тасует карты...*", parse_mode="Markdown")

    # Draw cards
    spread_data = draw_spread(spread_type)

    # Get user profile and history
    async with async_session() as session:
        user = await crud.get_user(session, message.from_user.id)
        history = await crud.get_history(session, message.from_user.id)

    user_profile = {}
    if user:
        user_profile = {
            "name": user.name,
            "birth_date": user.birth_date,
            "zodiac_sign": user.zodiac_sign,
            "life_path_number": user.life_path_number,
            "readings_count": user.readings_count
        }

    user_msg = f"Пожалуйста, сделай мне расклад '{spread_data['spread_name']}'."
    if question.lower() not in ("нет вопроса", "нет", "-", ""):
        user_msg += f" Мой вопрос: {question}"

    # Ask Luna
    try:
        interpretation = await ask_luna(
            user_message=user_msg,
            user_profile=user_profile,
            history=history,
            spread_data=spread_data
        )
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Error calling ask_luna: {e}")
        interpretation = (
            "🔮 *Извини, произошла ошибка при чтении карт.*\n\n"
            "Попробуй ещё раз или задай другой вопрос."
        )

    # Save to DB
    async with async_session() as session:
        await crud.save_reading(
            session,
            user_telegram_id=message.from_user.id,
            spread_type=spread_type,
            question=question,
            cards_drawn={"cards": spread_data["cards"]},
            interpretation=interpretation
        )
        await crud.add_message(session, message.from_user.id, "user", user_msg)
        await crud.add_message(session, message.from_user.id, "assistant", interpretation)

    # Send interpretation (split if too long)
    if len(interpretation) > 4000:
        chunks = [interpretation[i:i+4000] for i in range(0, len(interpretation), 4000)]
        for i, chunk in enumerate(chunks):
            kb = back_button() if i == len(chunks) - 1 else None
            await message.answer(chunk, parse_mode="Markdown", reply_markup=kb)
    else:
        await message.answer(interpretation, parse_mode="Markdown", reply_markup=back_button())


# ─── HISTORY ──────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_history")
async def show_history(callback: CallbackQuery):
    async with async_session() as session:
        readings = await crud.get_user_readings(session, callback.from_user.id, limit=5)

    if not readings:
        await callback.message.edit_text(
            "📖 *История раскладов пуста*\n\nСделай свой первый расклад!",
            parse_mode="Markdown",
            reply_markup=back_button()
        )
        return

    text = "📖 *Последние расклады:*\n\n"
    for i, reading in enumerate(readings, 1):
        date = reading.created_at.strftime("%d.%m.%Y")
        spread_name = SPREADS.get(reading.spread_type, {}).get("name", reading.spread_type)
        q = f"_{reading.question[:50]}..._" if reading.question and len(reading.question) > 50 else f"_{reading.question}_"
        text += f"*{i}. {spread_name}* — {date}\n{q}\n\n"

    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=back_button())
