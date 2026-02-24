from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from db.models import async_session
from db import crud
from bot.keyboards.menus import main_menu, back_button, skip_button
from services.tarot import calculate_life_path, get_zodiac

router = Router()


class ProfileSetup(StatesGroup):
    waiting_for_name = State()
    waiting_for_birth_date = State()


# ─── /start ──────────────────────────────────────────────────────────────────

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    async with async_session() as session:
        user = await crud.get_user(session, message.from_user.id)

    if user and user.name:
        await message.answer(
            f"🌙 *С возвращением, {user.name}!*\n\n"
            "Звёзды ждали тебя. Чем могу помочь сегодня?",
            parse_mode="Markdown",
            reply_markup=main_menu()
        )
    else:
        await message.answer(
            "🔮 *Приветствую тебя, странник...*\n\n"
            "Меня зовут *Луна* — твой проводник в мире Таро, астрологии и нумерологии.\n\n"
            "Прежде чем мы начнём, позволь узнать тебя поближе.\n\n"
            "✨ *Как тебя зовут?*",
            parse_mode="Markdown"
        )
        await state.set_state(ProfileSetup.waiting_for_name)


@router.message(ProfileSetup.waiting_for_name)
async def process_name(message: Message, state: FSMContext):
    name = message.text.strip()
    await state.update_data(name=name)

    await message.answer(
        f"Прекрасное имя, *{name}* 🌙\n\n"
        "Теперь скажи мне: *какова дата твоего рождения?*\n"
        "Введи в формате ДД.ММ.ГГГГ (например: 15.03.1990)",
        parse_mode="Markdown",
        reply_markup=skip_button()
    )
    await state.set_state(ProfileSetup.waiting_for_birth_date)


@router.message(ProfileSetup.waiting_for_birth_date)
async def process_birth_date(message: Message, state: FSMContext):
    data = await state.get_data()
    name = data.get("name", message.from_user.first_name)
    birth_date = message.text.strip()
    
    # Validate date format
    import re
    if not re.match(r'\d{1,2}\.\d{1,2}\.\d{4}', birth_date):
        await message.answer(
            "📅 Пожалуйста, введи дату в формате ДД.ММ.ГГГГ\n"
            "Например: 15.03.1990",
            parse_mode="Markdown"
        )
        return

    zodiac = get_zodiac(birth_date)
    life_path = calculate_life_path(birth_date)

    async with async_session() as session:
        await crud.get_or_create_user(session, message.from_user.id, name)
        await crud.update_user_profile(
            session, message.from_user.id,
            name=name,
            birth_date=birth_date,
            zodiac_sign=zodiac,
            life_path_number=life_path
        )

    await state.clear()
    await message.answer(
        f"✨ *Твой профиль создан, {name}!*\n\n"
        f"♈ Знак зодиака: *{zodiac}*\n"
        f"🌟 Число жизненного пути: *{life_path}*\n\n"
        "Карты готовы открыть тебе свои тайны. Что тебя интересует?",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# ─── CALLBACK: skip birth date ────────────────────────────────────────────────

@router.callback_query(F.data == "skip")
async def skip_birth_date(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    name = data.get("name", callback.from_user.first_name)

    async with async_session() as session:
        await crud.get_or_create_user(session, callback.from_user.id, name)
        await crud.update_user_profile(session, callback.from_user.id, name=name)

    await state.clear()
    await callback.message.edit_text(
        f"Хорошо, *{name}* 🌙 Мы можем добавить дату позже командой /profile\n\n"
        "Добро пожаловать в мир Луны. Чем могу помочь?",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# ─── MAIN MENU NAVIGATION ────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_back")
async def menu_back(callback: CallbackQuery):
    await callback.message.edit_text(
        "🌙 *Главное меню*\n\nЧем могу помочь?",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# ─── PROFILE ──────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu_profile")
async def show_profile(callback: CallbackQuery):
    async with async_session() as session:
        user = await crud.get_user(session, callback.from_user.id)

    if not user:
        await callback.answer("Профиль не найден. Введи /start", show_alert=True)
        return

    text = (
        f"👤 *Твой профиль*\n\n"
        f"🌸 Имя: *{user.name or 'не указано'}*\n"
        f"🎂 Дата рождения: *{user.birth_date or 'не указана'}*\n"
        f"♈ Знак зодиака: *{user.zodiac_sign or 'не определён'}*\n"
        f"🌟 Число жизненного пути: *{user.life_path_number or 'не вычислено'}*\n"
        f"🃏 Всего раскладов: *{user.readings_count}*\n"
    )
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=back_button())


# ─── /menu command ────────────────────────────────────────────────────────────

@router.message(Command("menu"))
async def cmd_menu(message: Message):
    await message.answer("🌙 *Главное меню*", parse_mode="Markdown", reply_markup=main_menu())
