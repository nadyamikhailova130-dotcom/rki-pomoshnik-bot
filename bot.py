import asyncio
import os
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

BOT_TOKEN = os.getenv("BOT_TOKEN", "ВАШ_ТОКЕН_ОТ_BOTFATHER")

router = Router()


class ScenarioStates(StatesGroup):
    etiquette_reply = State()
    kotoryi_hypothesis = State()
    kotoryi_check = State()
    prepositional_q1 = State()
    kolobok_analogy = State()
    reflection_note = State()


BLOCKS = {
    "1": {
        "title": "1. Лексика",
        "desc": "Мультимодальная семантизация, визуальные опоры и CLIL с учётом визуального когнитивного стиля китайских студентов.",
        "buttons": [
            ("1.1", "1.1. Транспорт (A1)"),
            ("1.2", "1.2. Дом (A1)"),
            ("1.3", "1.3. Город — CLIL (A1–A2)"),
            ("1.4", "1.4. Семья и друзья (A1)"),
        ],
    },
    "2": {
        "title": "2. Грамматика",
        "desc": "Индуктивные тренажёры, Information Gap, фонетика и некарательная обратная связь для защиты mianzi.",
        "buttons": [
            ("2.1", "2.1. Слово «КОТОРЫЙ» (A2–B1)"),
            ("2.2", "2.2. Предложный падеж №6 (A2)"),
            ("2.3", "2.3. Винительный падеж одуш. (A1)"),
            ("2.4", "2.4. Фонетика: буква Е, звук [э] (A1)"),
        ],
    },
    "3": {
        "title": "3. Квесты и сказки",
        "desc": "Лингвострановедение, диалогическое сопоставление культур и ролевые сценарии.",
        "buttons": [
            ("3.1", "3.1. Квест «Колобок» Ч. 1–3 (A1–A2)"),
            ("3.2", "3.2. Академический этикет (A2–B1)"),
            ("3.3", "3.3. Межкультурная коммуникация (A2–B1)"),
            ("3.4", "3.4. Культурный гид по Беларуси (A1–B1)"),
        ],
    },
    "4": {
        "title": "4. Самопроверка и связь",
        "desc": "Безоценочный мониторинг, шпаргалки, рефлексивный дневник и связь с преподавателем.",
        "buttons": [
            ("4.1", "4.1. Тесты без стресса (A1–B1)"),
            ("4.2", "4.2. Справочник / шпаргалки (A1–B1)"),
            ("4.3", "4.3. Рефлексивный дневник (A1–B1)"),
            ("4.4", "4.4. Чат с тьютором (A1–B1)"),
        ],
    },
}

MODULE_DETAILS = {
    "1.1": (
        "<b>1.1. Транспорт (Уровень А1)</b>\n"
        "• <i>Дидактическая задача:</i> семантизация лексики («автобус», «метро», «поезд», «такси», «вокзал», «аэропорт») и конструкция <i>ехать/ездить на + П.п.</i> (<i>на автобусе, на метро</i>).\n"
        "• <i>Этнометодика и триада:</i> карточки с озвучкой и визуальными ориентирами, сортировка транспорта по группам, подстановка в связный текст.\n"
        "• <i>Шпаргалка:</i> на чём? → на автобус<b>е</b>, на поезд<b>е</b>, на метро (нескл.), на такс<b>и</b> (нескл.)."
    ),
    "1.2": (
        "<b>1.2. Дом (Уровень А1)</b>\n"
        "• <i>Дидактическая задача:</i> освоение бытовой лексики и пространственных ориентиров.\n"
        "• <i>Этнометодика и триада:</i> опора на зрительную память и пиктограммы перед выходом в устную речь."
    ),
    "1.3": (
        "<b>1.3. Город — CLIL (Уровни А1–А2)</b>\n"
        "• <i>Дидактическая задача:</i> функции городского пространства (учёба, работа, покупки, отдых, медицина) + предложный падеж места (<i>где? в/на + П.п.</i>).\n"
        "• <i>Этнометодика и триада:</i> модель «4К», сравнительная карта и диаграмма Венна «Беларусь — Китай», мини-проект «Наш идеальный город».\n"
        "• <i>Опоры:</i> «В Беларуси обычно..., а у нас в Китае...», «Это похоже / Это не похоже»."
    ),
    "1.4": (
        "<b>1.4. Семья и друзья (Уровень А1)</b>\n"
        "• <i>Дидактическая задача:</i> лексика родственных связей и социальных ролей.\n"
        "• <i>Этнометодика и триада:</i> безопасная речевая тренировка, языковые мосты («Правильно ли я понял(а)...?»)."
    ),
    "2.3": (
        "<b>2.3. Винительный падеж одушевлённых существительных (Уровень А1)</b>\n"
        "• <i>Дидактическая задача:</i> формы В.п. (<i>кого?</i>) с глаголами <i>любить, знать, видеть, встречать, ждать, понимать</i>.\n"
        "• <i>Этнометодика и триада:</i> парные игры с информационными лакунами («Угадай про партнёра», «Кто кого ждёт в воскресенье?»).\n"
        "• <i>Шпаргалка:</i> м.р. (согл./-й) → <b>-а/-я</b> (брат → брат<b>а</b>, преподаватель → преподавател<b>я</b>); ж.р. (-а/-я) → <b>-у/-ю</b> (мама → мам<b>у</b>, сестра → сестр<b>у</b>); ж.р. на -ь → без изм. (мать, дочь)."
    ),
    "2.4": (
        "<b>2.4. Фонетика: буква Е, звук [э] (Уровень А1)</b>\n"
        "• <i>Дидактическая задача:</i> постановка звука [э], различение твёрдых/мягких согласных и редукции.\n"
        "• <i>Этнометодика и триада:</i> контраст артикуляционных баз русского и китайского языков (тональность, отсутствие редукции в путунхуа, слоговая структура).\n"
        "• <i>Примеры контрастных пар:</i> мать — мять, лес — лис, день — динь."
    ),
    "3.3": (
        "<b>3.3. Межкультурная коммуникация (Уровни А2–В1)</b>\n"
        "• <i>Дидактическая задача:</i> разрешение культурных парадоксов в бытовой и учебной среде вуза.\n"
        "• <i>Этнометодика и триада:</i> диалог культур, ценностная аргументация и защита <i>mianzi</i> через некарательную обратную связь."
    ),
    "3.4": (
        "<b>3.4. Культурный гид по Беларуси (Уровни А1–В1)</b>\n"
        "• <i>Дидактическая задача:</i> знакомство с социокультурными реалиями Беларуси.\n"
        "• <i>Этнометодика и триада:</i> снижение культурного шока через сопоставление культурных кодов."
    ),
    "4.1": (
        "<b>4.1. Тесты без стресса (Уровни А1–В1)</b>\n"
        "• <i>Дидактическая задача:</i> диагностика усвоения грамматики и лексики без штрафных баллов.\n"
        "• <i>Этнометодика и триада:</i> при ошибке выдаётся пошаговая подсказка, а не оценка «Неверно!»."
    ),
    "4.2": (
        "<b>4.2. Справочник / шпаргалки (Уровни А1–В1)</b>\n"
        "• <i>Дидактическая задача:</i> быстрый доступ к схемам окончаний и речевым клише.\n"
        "• <i>Речевые опоры:</i> «Извините, пожалуйста, я не смогу..., потому что...»; «В Беларуси..., а у нас в Китае...»."
    ),
    "4.4": (
        "<b>4.4. Чат с тьютором (Уровни А1–В1)</b>\n"
        "• <i>Дидактическая задача:</i> индивидуальная консультация с преподавателем РКИ.\n"
        "• <i>Этнометодика и триада:</i> приватный канал связи без риска публичной потери «лица» (<i>mianzi</i>) в группе."
    ),
}


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="1. Лексика", callback_data="block:1")],
            [InlineKeyboardButton(text="2. Грамматика", callback_data="block:2")],
            [InlineKeyboardButton(text="3. Квесты и сказки", callback_data="block:3")],
            [InlineKeyboardButton(text="4. Самопроверка и связь", callback_data="block:4")],
            [InlineKeyboardButton(text="🎓 Справка для комиссии / защиты", callback_data="expert_info")],
        ]
    )


def block_kb(block_id: str) -> InlineKeyboardMarkup:
    rows = []
    for code, label in BLOCKS[block_id]["buttons"]:
        rows.append([InlineKeyboardButton(text=label, callback_data=f"mod:{code}")])
    rows.append([InlineKeyboardButton(text="⬅️ В главное меню", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_to_block_kb(block_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ К кнопкам блока", callback_data=f"block:{block_id}")],
            [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")],
        ]
    )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    text = (
        "Здравствуйте! Это прототип интеллектуальной диалоговой системы "
        "<b>«РКИ-Помощник»</b> (уровни А1–В1) для обучения русскому языку "
        "китайских студентов.\n\n"
        "Сценарии построены по триаде <i>«проблемная ситуация → рефлексивное действие → "
        "языковой инструментарий»</i> с учётом этнометодики (защита <i>mianzi</i>, визуальные опоры, "
        "диалогическое сопоставление культур).\n\n"
        "Выберите тематический блок или нажмите <b>«Справка для комиссии / защиты»</b>:"
    )
    await message.answer(text, reply_markup=main_menu_kb(), parse_mode="HTML")


@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "<b>Главное меню «РКИ-Помощник»</b>\nВыберите один из 4 тематических блоков:",
        reply_markup=main_menu_kb(),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data == "expert_info")
async def cb_expert_info(callback: CallbackQuery):
    text = (
        "<b>Справка для членов комиссии и гостей защиты</b>\n\n"
        "• <b>Цель комплекса:</b> учебно-методический комплекс на базе ИДС для обучения РКИ китайских студентов (А1–В1).\n"
        "• <b>Методологическая триада:</b> <i>проблемная ситуация → рефлексивное действие → языковой инструментарий</i>.\n"
        "• <b>Ключевые интерактивные сценарии для проверки прямо сейчас:</b>\n"
        "  1) <i>Блок 3 → 3.2. Академический этикет</i> (6-этапный диалог с мягкой подсказкой и защитой <i>mianzi</i>);\n"
        "  2) <i>Блок 2 → 2.1. Слово «КОТОРЫЙ»</i> (индуктивный вывод правила И.п. / В.п.);\n"
        "  3) <i>Блок 2 → 2.2. Предложный падеж №6</i> (тренажёр с подсказкой при ошибке);\n"
        "  4) <i>Блок 3 → 3.1. Квест «Колобок»</i> (аналогия с китайским <i>таньюань 汤圆</i> и маршрут);\n"
        "  5) <i>Блок 4 → 4.3. Рефлексивный дневник</i>."
    )
    await callback.message.edit_text(text, reply_markup=main_menu_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("block:"))
async def cb_block(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    block_id = callback.data.split(":")[1]
    blk = BLOCKS[block_id]
    text = f"<b>{blk['title']}</b>\n{blk['desc']}\n\nВыберите сценарий:"
    await callback.message.edit_text(text, reply_markup=block_kb(block_id), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "mod:3.2")
async def start_etiquette(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScenarioStates.etiquette_reply)
    text = (
        "<b>3.2. Академический этикет (Уровни А2–В1)</b>\n"
        "<i>Этап 1. Проблемная ситуация:</i> Преподаватель пригласил вас на консультацию, "
        "но вы заболели и не можете прийти. Как вежливо отказаться и предложить перенос?\n\n"
        "<i>Этап 2. Ваш ответ:</i> Напишите в чат, что вы ответите преподавателю "
        "(или нажмите кнопку ниже, чтобы посмотреть подсказку)."
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💡 Нужна мягкая подсказка", callback_data="etiquette_hint")],
            [InlineKeyboardButton(text="⬅️ К блоку «Квесты и сказки»", callback_data="block:3")],
        ]
    )
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "etiquette_hint")
async def etiquette_hint(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScenarioStates.etiquette_reply)
    text = (
        "<b>Этап 4. Некарательная подсказка (защита mianzi)</b>\n"
        "Ошибки в черновике — это нормальный шаг обучения! В русской академической культуре "
        "важно вежливо извиниться, назвать причину и предложить другое время.\n\n"
        "Попробуйте начать так:\n"
        "<i>«Извините, пожалуйста, я не смогу прийти на консультацию, потому что...»</i>\n\n"
        "Напишите ваш вариант фразы в ответном сообщении:"
    )
    await callback.message.edit_text(text, reply_markup=back_to_block_kb("3"), parse_mode="HTML")
    await callback.answer()


@router.message(ScenarioStates.etiquette_reply)
async def handle_etiquette_reply(message: Message, state: FSMContext):
    await state.clear()
    user_text = (message.text or "").strip()
    text = (
        f"Вы написали:\n<i>«{user_text}»</i>\n\n"
        "<b>Этап 4–5. Развивающая обратная связь и рефлексия:</b>\n"
        "Отличная попытка выстроить коммуникацию! Обратите внимание на два элемента:\n"
        "1) вежливое обращение и объяснение причины (союз <i>потому что</i> / предлог <i>из-за</i>);\n"
        "2) предложение нового времени для встречи.\n\n"
        "<b>Этап 6. Языковой инструментарий (клише):</b>\n"
        "• <i>«Здравствуйте, [Имя Отчество]! Извините, пожалуйста, я заболел(а) и не смогу прийти сегодня.»</i>\n"
        "• <i>«Подскажите, пожалуйста, можно перенести консультацию на [день/время]?»</i>"
    )
    await message.answer(text, reply_markup=back_to_block_kb("3"), parse_mode="HTML")


@router.callback_query(F.data == "mod:2.1")
async def start_kotoryi(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScenarioStates.kotoryi_hypothesis)
    text = (
        "<b>2.1. Как работает слово «КОТОРЫЙ»? (Уровни А2–В1)</b>\n"
        "<i>Этап 1. Наблюдаем:</i> Сравните два предложения:\n"
        "А) «Кандинский — художник, <b>который</b> жил в России». <i>(Кто жил? → И.п.)</i>\n"
        "Б) «Кандинский — художник, <b>которого</b> не все понимают». <i>(Кого понимают? → В.п.)</i>\n\n"
        "<i>Этап 2. Гипотеза:</i> От чего зависит <b>род и число</b> слова «который», "
        "а от чего — его <b>падеж</b>? Напишите вашу гипотезу в чат (или выберите вариант ниже)."
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Показать правило и перейти к проверке", callback_data="kotoryi_rule")],
            [InlineKeyboardButton(text="⬅️ К блоку «Грамматика»", callback_data="block:2")],
        ]
    )
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@router.message(ScenarioStates.kotoryi_hypothesis)
async def handle_kotoryi_hypothesis(message: Message, state: FSMContext):
    await show_kotoryi_rule(message, state, user_hyp=(message.text or "").strip())


@router.callback_query(F.data == "kotoryi_rule")
async def cb_kotoryi_rule(callback: CallbackQuery, state: FSMContext):
    await show_kotoryi_rule(callback.message, state, user_hyp=None, edit=True)
    await callback.answer()


async def show_kotoryi_rule(target, state: FSMContext, user_hyp: str | None, edit: bool = False):
    await state.set_state(ScenarioStates.kotoryi_check)
    prefix = f"Ваша гипотеза: <i>«{user_hyp}»</i>\n\n" if user_hyp else ""
    text = (
        f"{prefix}<b>Этап 2–3. Правило и проверка гипотезы:</b>\n"
        "• <b>Род и число</b> зависят от существительного в главной части (<i>художник → который</i>).\n"
        "• <b>Падеж</b> зависит от глагола в придаточной части (вопрос <i>кто?/что?</i> — И.п., вопрос <i>кого?/что?</i> — В.п.).\n"
        "⚠️ <i>Ловушка (интерференция):</i> не путайте субъект и объект действия!\n\n"
        "<b>Мини-проверка:</b> «Это книга, _______ я люблю читать».\n"
        "Выберите форму слова «который»:"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="которая", callback_data="k_ans:wrong"),
                InlineKeyboardButton(text="которую", callback_data="k_ans:right"),
            ],
            [InlineKeyboardButton(text="⬅️ К блоку «Грамматика»", callback_data="block:2")],
        ]
    )
    if edit:
        await target.edit_text(text, reply_markup=kb, parse_mode="HTML")
    else:
        await target.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data.startswith("k_ans:"))
async def cb_kotoryi_answer(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    ans = callback.data.split(":")[1]
    if ans == "right":
        text = (
            "Верно! Глагол <i>люблю</i> требует вопроса <i>кого? что?</i> (винительный падеж), "
            "а существительное <i>книга</i> — женского рода, единственного числа → <b>которую</b>.\n\n"
            "<i>Этап 5. Рефлексия:</i> Попробуйте придумать свою загадку: <i>«Это человек, которого...»</i>."
        )
    else:
        text = (
            "Почти! Давайте посмотрим на вопрос от глагола <i>люблю</i>: «Люблю (кого? что?)» — "
            "это винительный падеж (для женского рода ед.ч. в В.п. форма <b>которую</b>, а <i>которая</i> — именительный).\n\n"
            "<i>Этап 5. Рефлексия:</i> Задайте вопрос от глагола в придаточной части — он всегда подскажет падеж."
        )
    await callback.message.edit_text(text, reply_markup=back_to_block_kb("2"), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "mod:2.2")
async def start_prepositional(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScenarioStates.prepositional_q1)
    text = (
        "<b>2.2. Предложный падеж №6 — Information Gap (Уровень А2)</b>\n"
        "Представьте, что вы уточняете информацию в диалоге:\n"
        "<i>«Вчера мы говорили о новом фильм___»</i>.\n\n"
        "Выберите окончание (или напишите слово целиком):"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="-е (о новом фильме)", callback_data="prep:ok"),
                InlineKeyboardButton(text="-а (о нового фильма)", callback_data="prep:no"),
            ],
            [InlineKeyboardButton(text="⬅️ К блоку «Грамматика»", callback_data="block:2")],
        ]
    )
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("prep:"))
async def cb_prep(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    res = callback.data.split(":")[1]
    if res == "ok":
        text = (
            "Точно! После предлога <b>о</b> в значении речи/мысли (<i>о ком? о чём?</i>) "
            "используется предложный падеж: <i>о новом фильм<b>е</b></i>."
        )
    else:
        text = (
            "Мягкая подсказка (защита <i>mianzi</i>): проверьте окончание после предлога <b>«о»</b> "
            "в значении «о чём?» — это предложный падеж, для мужского рода здесь окончание <b>-е</b>: "
            "<i>о новом фильм<b>е</b></i>."
        )
    await callback.message.edit_text(text, reply_markup=back_to_block_kb("2"), parse_mode="HTML")
    await callback.answer()


@router.message(ScenarioStates.prepositional_q1)
async def msg_prep(message: Message, state: FSMContext):
    await state.clear()
    txt = (message.text or "").strip().lower()
    if "фильме" in txt:
        ans = "Отлично! Форма <b>о новом фильме</b> образована верно."
    else:
        ans = (
            "Подсказка: после предлога <b>о</b> (<i>о чём?</i>) в предложном падеже у существительного "
            "<i>фильм</i> появляется окончание <b>-е</b>: <i>о новом фильм<b>е</b></i>."
        )
    await message.answer(ans, reply_markup=back_to_block_kb("2"), parse_mode="HTML")


@router.callback_query(F.data == "mod:3.1")
async def start_kolobok(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScenarioStates.kolobok_analogy)
    text = (
        "<b>3.1. Лингвострановедческий модуль «Колобок» (Уровни А1–А2)</b>\n"
        "<i>Предтекстовый этап — диалогическое сопоставление культур:</i>\n"
        "Русский <b>Колобок</b> по форме и образу домашнего тепла перекликается "
        "с традиционным китайским рисовым шариком <b>таньюань (汤圆)</b>.\n\n"
        "<i>Маршрут и предлоги движения:</i> <i>с окна → на лавку → на пол → на порог → за дверь → на крыльцо → на двор → за ворота</i>.\n\n"
        "Как вы думаете, что общего и чем отличается восприятие такого образа в русской и китайской культуре? "
        "Напишите короткий комментарий (или нажмите кнопку ниже):"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Показать методический комментарий", callback_data="kolobok_note")],
            [InlineKeyboardButton(text="⬅️ К блоку «Квесты и сказки»", callback_data="block:3")],
        ]
    )
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "kolobok_note")
async def cb_kolobok_note(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    text = (
        "<b>Методический комментарий к модулю «Колобок»</b>\n"
        "• Опора на знакомый образ <b>таньюань (汤圆)</b> снижает культурный барьер и повышает вовлечённость.\n"
        "• Архаизмы (<i>короб, сусек, крылышко, горсть</i>) разбираются через визуал и языковую догадку "
        "(например, <i>по сусеку</i> в сказке vs <i>наскрести по сусекам</i> в современном языке).\n"
        "• Итоговый проект занятия 3 — «Колобок в Китае» (адаптация сюжета и персонажей)."
    )
    await callback.message.edit_text(text, reply_markup=back_to_block_kb("3"), parse_mode="HTML")
    await callback.answer()


@router.message(ScenarioStates.kolobok_analogy)
async def msg_kolobok(message: Message, state: FSMContext):
    await state.clear()
    txt = (message.text or "").strip()
    text = (
        f"Спасибо за ваш комментарий: <i>«{txt}»</i>.\n\n"
        "В модуле «Колобок» сопоставление образов (<i>Колобок / таньюань 汤圆</i>) помогает китайским студентам "
        "войти в русский фольклорный текст без культурного шока и отработать предлоги движения и виды глаголов."
    )
    await message.answer(text, reply_markup=back_to_block_kb("3"), parse_mode="HTML")


@router.callback_query(F.data == "mod:4.3")
async def start_reflection(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ScenarioStates.reflection_note)
    text = (
        "<b>4.3. Рефлексивный дневник (Уровни А1–В1)</b>\n"
        "Отметьте для себя шаги после занятия:\n"
        "☐ Я понял(а), как выбрать падеж / форму слова.\n"
        "☐ Мне было комфортно пробовать без страха ошибки.\n\n"
        "Сформулируйте правило или главный вывод своими словами (1–2 фразы) в сообщении:"
    )
    await callback.message.edit_text(text, reply_markup=back_to_block_kb("4"), parse_mode="HTML")
    await callback.answer()


@router.message(ScenarioStates.reflection_note)
async def handle_reflection(message: Message, state: FSMContext):
    await state.clear()
    txt = (message.text or "").strip()
    await message.answer(
        f"✅ Запись сохранена в рефлексивном дневнике:\n<i>«{txt}»</i>\n\n"
        "Формулировка правила своими словами развивает рефлексивную саморегуляцию и закрепляет материал.",
        reply_markup=back_to_block_kb("4"),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("mod:"))
async def cb_generic_module(callback: CallbackQuery):
    code = callback.data.split(":")[1]
    block_id = code.split(".")[0]
    text = MODULE_DETAILS.get(code, "Раздел находится в разработке.")
    await callback.message.edit_text(text, reply_markup=back_to_block_kb(block_id), parse_mode="HTML")
    await callback.answer()


async def main():
    if BOT_TOKEN == "ВАШ_ТОКЕН_ОТ_BOTFATHER":
        raise ValueError("Укажите токен бота в BOT_TOKEN или в переменной окружения BOT_TOKEN!")
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
