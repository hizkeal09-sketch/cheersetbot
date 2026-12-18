"""Keep unregistered users inside the onboarding flow."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Message, TelegramObject

from app.config import Settings
from app.database.models import User

logger = logging.getLogger(__name__)

ALLOWED_COMMANDS = {"/start", "/help", "/cancel", "/privacy", "/terms"}
ALLOWED_CALLBACK_PREFIXES = ("reg:", "menu:help", "menu:home")


class RegistrationGateMiddleware(BaseMiddleware):
    """Prevent half-registered accounts from using dating features."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _consent_required(self, user: User) -> bool:
        """Return True if a registered user needs to (re)accept policies."""
        if user.consent_withdrawn_at is not None:
            return True
        if not user.terms_version or not user.terms_accepted_at:
            return True
        if user.terms_version != self.settings.terms_of_service_version:
            return True
        if not user.privacy_version or not user.privacy_acknowledged_at:
            return True
        if user.privacy_version != self.settings.privacy_policy_version:
            return True
        return not user.sensitive_data_consent

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = data.get("user")
        tg_user = data.get("event_from_user")
        if user is None or tg_user is None:
            return await handler(event, data)

        # If consent is missing, withdrawn, or outdated, restrict to policy
        # re-acceptance and account deletion only.
        if user.is_registered and self._consent_required(user):
            allowed_commands = {"/start", "/help", "/cancel", "/privacy", "/terms", "/deleteaccount"}
            allowed_callbacks = {
                "reg:age_ok",
                "reg:terms_accept",
                "reg:sensitive_consent",
                "reg:terms_continue",
                "reg:privacy",
                "reg:terms",
                "menu:home",
                "menu:settings",
            }
            if isinstance(event, Message):
                text = (event.text or "").strip()
                if text.startswith("/"):
                    command = text.split(maxsplit=1)[0].split("@")[0].lower()
                    if command in allowed_commands:
                        return await handler(event, data)
            if isinstance(event, CallbackQuery):
                cb_data = event.data or ""
                if cb_data.startswith(("reg:", "menu:")) and cb_data in allowed_callbacks:
                    return await handler(event, data)
            text = (
                "🔄 You need to accept our policies before continuing. "
                "Please review and accept the Terms of Service and Privacy Policy.\n\n"
                "Tap /start to restart."
            )
            try:
                if isinstance(event, CallbackQuery):
                    await event.answer("Please accept the policies to continue.", show_alert=True)
                elif isinstance(event, Message):
                    await event.answer(text)
            except TelegramBadRequest:
                pass
            return None

        if user.is_registered or tg_user.id in self.settings.admin_id_list:
            return await handler(event, data)

        state = data.get("state")
        state_active = state is not None and await state.get_state() is not None

        if isinstance(event, Message):
            text = (event.text or "").strip()
            if text.startswith("/"):
                command = text.split(maxsplit=1)[0].split("@")[0].lower()
                if command in ALLOWED_COMMANDS:
                    return await handler(event, data)
            elif state_active:
                # Multi-step registration input (name, bio, photos, location).
                return await handler(event, data)
        if isinstance(event, CallbackQuery) and (event.data or "").startswith(
            ALLOWED_CALLBACK_PREFIXES
        ):
            return await handler(event, data)

        text = (
            "👋 <b>Welcome to Cheers Dating!</b>\n\n"
            "Let's finish setting up your profile first, then you can start meeting people.\n\n"
            "Tap /start to continue."
        )
        try:
            if isinstance(event, CallbackQuery):
                await event.answer("Please finish your profile first. Tap /start.", show_alert=True)
            elif isinstance(event, Message):
                await event.answer(text)
        except TelegramBadRequest:
            pass
        return None
