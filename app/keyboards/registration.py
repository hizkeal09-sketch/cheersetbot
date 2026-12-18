"""Registration keyboards."""

from __future__ import annotations

from aiogram.types import InlineKeyboardButton as Btn
from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup

from app.constants import (
    CITIES,
    GENDER_LABELS,
    INTENTION_LABELS,
    INTERESTS,
    PREFERENCE_LABELS,
    RELIGION_LABELS,
)


def _chunks(items: list[tuple[str, str]], per_row: int = 2) -> list[list[Btn]]:
    rows: list[list[Btn]] = []
    for index in range(0, len(items), per_row):
        rows.append([Btn(text=label, callback_data=cb) for label, cb in items[index : index + per_row]])
    return rows


def gender_keyboard() -> InlineKeyboardMarkup:
    rows = _chunks(
        [(label, f"reg:gender:{gender.value}") for gender, label in GENDER_LABELS.items()]
    )
    rows.append([Btn(text="⬅️ Back", callback_data="reg:back:dob")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def religion_keyboard() -> InlineKeyboardMarkup:
    rows = _chunks(
        [(label, f"reg:religion:{religion.value}") for religion, label in RELIGION_LABELS.items()]
    )
    rows.append([Btn(text="⬜ Prefer not to say", callback_data="reg:religion:skip")])
    rows.append([Btn(text="⬅️ Back", callback_data="reg:back:gender")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def preference_keyboard() -> InlineKeyboardMarkup:
    rows = _chunks(
        [(label, f"reg:pref:{pref.value}") for pref, label in PREFERENCE_LABELS.items()]
    )
    rows.append([Btn(text="⬅️ Back", callback_data="reg:back:gender")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def city_keyboard() -> InlineKeyboardMarkup:
    rows = _chunks(
        [(city, f"reg:city:{index}") for index, city in enumerate(CITIES)]
    )
    rows.append([Btn(text="🌍 Other city", callback_data="reg:city:other")])
    rows.append([Btn(text="⬅️ Back", callback_data="reg:back:preference")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def interests_keyboard(selected: list[str]) -> InlineKeyboardMarkup:
    items = []
    for key, label in INTERESTS.items():
        prefix = "✅ " if key in selected else ""
        items.append((prefix + label, f"reg:int:{key}"))
    rows = _chunks(items)
    rows.append([Btn(text="✅ Done", callback_data="reg:int_done")])
    rows.append([Btn(text="⬅️ Back", callback_data="reg:back:bio")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def intention_keyboard() -> InlineKeyboardMarkup:
    rows = _chunks(
        [(label, f"reg:goal:{intention.value}") for intention, label in INTENTION_LABELS.items()],
        per_row=1,
    )
    rows.append([Btn(text="⬅️ Back", callback_data="reg:back:interests")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def photos_keyboard(has_photo: bool) -> InlineKeyboardMarkup:
    rows: list[list[Btn]] = [
        [Btn(text="✅ Continue", callback_data="reg:photo_done")],
    ]
    if has_photo:
        rows.append([Btn(text="🗑 Remove last photo", callback_data="reg:photo_remove")])
    rows.append([Btn(text="⬅️ Back", callback_data="reg:back:intention")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [Btn(text="🎉 Create my profile", callback_data="reg:confirm")],
            [Btn(text="⬅️ Back", callback_data="reg:back:photos")],
            [Btn(text="🔄 Start over", callback_data="reg:restart")],
            [Btn(text="✖️ Cancel", callback_data="reg:cancel")],
        ]
    )


def phone_keyboard() -> ReplyKeyboardMarkup:
    """Share phone number via Telegram contact button (mandatory)."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Share My Phone Number", request_contact=True)],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Tap to share your phone number",
    )


def phone_back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [Btn(text="⬅️ Back", callback_data="reg:back:city")],
            [Btn(text="✖️ Cancel", callback_data="reg:cancel")],
        ]
    )


def terms_acceptance_keyboard(
    *,
    terms_accepted: bool,
    privacy_accepted: bool,
    sensitive_consent: bool,
    terms_version: str,
    privacy_version: str,
) -> InlineKeyboardMarkup:
    terms_mark = "✅" if terms_accepted else "☐"
    privacy_mark = "✅" if privacy_accepted else "☐"
    sensitive_mark = "✅" if sensitive_consent else "☐"
    all_accepted = terms_accepted and privacy_accepted and sensitive_consent
    rows: list[list[Btn]] = [
        [
            Btn(
                text=f"{terms_mark} I accept the Terms of Service (v{terms_version})",
                callback_data="reg:terms_accept",
            )
        ],
        [
            Btn(
                text=f"{privacy_mark} I accept the Privacy Policy (v{privacy_version})",
                callback_data="reg:privacy_accept",
            )
        ],
        [
            Btn(
                text=f"{sensitive_mark} I consent to sensitive data processing",
                callback_data="reg:sensitive_consent",
            )
        ],
    ]
    if all_accepted:
        rows.append([Btn(text="🚀 Continue to registration", callback_data="reg:terms_continue")])
    rows.append([Btn(text="⬅️ Back", callback_data="menu:home")])
    rows.append([Btn(text="✖️ Cancel", callback_data="reg:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
