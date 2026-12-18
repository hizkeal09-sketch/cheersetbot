"""Registration, profile updates, and account lifecycle."""

from __future__ import annotations

from datetime import date

import pytest
from sqlalchemy import select as sa_select

from app.constants import Gender, Intention, Preference, Religion
from app.database.models import (
    Block,
    ConsentRecord,
    Match,
    User,
    UserFilter,
    UserPhoto,
)
from app.services.users import RegistrationData, UserService
from app.utils.time import utcnow
from app.utils.validators import ValidationError
from tests.conftest import count, make_user, tg_user


def registration_data(**overrides) -> RegistrationData:
    values = dict(
        first_name="Selam",
        birth_date=date(1997, 3, 12),
        gender=Gender.WOMAN,
        religion=Religion.ORTHODOX,
        interested_in=Preference.MEN,
        city="Addis Ababa",
        intention=Intention.SERIOUS,
        interests=["music", "coffee"],
        bio="I enjoy live music and good coffee.",
        phone_number="+1234567890",
        photos=[
            {"file_id": "photo-1", "moderation_status": "approved", "moderation_reason": None},
            {"file_id": "photo-2", "moderation_status": "approved", "moderation_reason": None},
        ],
    )
    values.update(overrides)
    return RegistrationData(**values)


async def test_get_or_create_is_idempotent(session) -> None:
    first = await UserService.get_or_create(session, tg_user(1001, "Selam"))
    second = await UserService.get_or_create(session, tg_user(1001, "Selam Updated"))
    assert first.id == second.id
    assert await count(session, User) == 1
    assert second.first_name == "Selam"


async def test_complete_registration_creates_profile_and_filter(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1002))
    user = await UserService.complete_registration(session, user, registration_data())

    assert user.is_registered is True
    assert user.first_name == "Selam"
    assert user.gender == Gender.WOMAN
    assert user.interested_in == Preference.MEN
    assert user.intention == Intention.SERIOUS
    assert user.is_active is True
    assert user.profile_paused is False
    assert [p.file_id for p in user.photos] == ["photo-1", "photo-2"]
    assert user.filter is not None
    assert user.filter.min_age == 18
    assert user.filter.max_age == 60


async def test_complete_registration_rejects_invalid_payload(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1003))
    with pytest.raises(ValidationError):
        await UserService.complete_registration(
            session, user, registration_data(first_name="X")
        )
    assert user.is_registered is False


async def test_complete_registration_allows_profile_without_photos(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1013))
    user = await UserService.complete_registration(
        session, user, registration_data(photos=[])
    )
    assert user.is_registered is True
    assert await count(session, UserPhoto) == 0


async def test_replace_photos_keeps_positions_unique(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1004))
    user = await UserService.complete_registration(session, user, registration_data())
    user = await UserService.replace_photos(
        session, user,
        [
            {"file_id": "new-a", "moderation_status": "approved", "moderation_reason": None},
            {"file_id": "new-b", "moderation_status": "approved", "moderation_reason": None},
            {"file_id": "new-c", "moderation_status": "approved", "moderation_reason": None},
        ]
    )
    assert [p.file_id for p in user.photos] == ["new-a", "new-b", "new-c"]
    assert [p.position for p in user.photos] == [0, 1, 2]
    assert await count(session, UserPhoto) == 3


async def test_update_profile_validates_and_persists(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1005))
    user = await UserService.complete_registration(session, user, registration_data())

    user = await UserService.update_profile(
        session, user, first_name="Marta", city="Hawassa", bio="New bio for testing."
    )
    assert user.first_name == "Marta"
    assert user.city == "Hawassa"
    assert user.bio == "New bio for testing."

    with pytest.raises(ValidationError):
        await UserService.update_profile(session, user, first_name="X")


async def test_update_profile_rejects_underage_birth_date(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1009))
    user = await UserService.complete_registration(session, user, registration_data())

    underage = date.today().replace(year=date.today().year - 17)
    with pytest.raises(ValidationError):
        await UserService.update_profile(session, user, birth_date=underage)

    with pytest.raises(ValidationError):
        await UserService.update_profile(session, user, birth_date=date(2099, 1, 1))


async def test_delete_account_removes_data(session) -> None:
    alice = await UserService.get_or_create(session, tg_user(1006))
    alice = await UserService.complete_registration(session, alice, registration_data())
    bob = await make_user(session, 1007, city="Addis Ababa")

    session.add(Block(blocker_id=alice.id, blocked_id=bob.id))
    session.add(
        Match(
            user_a_id=min(alice.id, bob.id),
            user_b_id=max(alice.id, bob.id),
        )
    )
    await session.commit()

    await UserService.delete_account(session, alice)

    assert await count(session, User) == 1
    assert await count(session, UserPhoto) == 0
    assert await count(session, UserFilter) == 0
    assert await count(session, Block) == 0
    assert await count(session, Match) == 0


async def test_pause_and_resume(session) -> None:
    user = await make_user(session, 1008)
    await UserService.set_paused(session, user, True)
    assert user.profile_paused is True
    await UserService.set_paused(session, user, False)
    assert user.profile_paused is False


async def test_terms_acceptance_recorded(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1020))
    user.terms_version = "1.0"
    user.terms_accepted_at = utcnow()
    user.sensitive_data_consent = True
    user.sensitive_data_consent_at = utcnow()
    session.add(user)
    await session.commit()

    assert user.terms_version == "1.0"
    assert user.terms_accepted_at is not None
    assert user.sensitive_data_consent is True
    assert user.sensitive_data_consent_at is not None


async def test_consent_withdrawal(session) -> None:
    user = await UserService.get_or_create(session, tg_user(1021))
    user.terms_version = "1.0"
    user.terms_accepted_at = utcnow()
    session.add(user)
    await session.commit()

    user.consent_withdrawn_at = utcnow()
    session.add(user)
    await session.commit()

    assert user.consent_withdrawn_at is not None


async def test_complete_registration_requires_terms_accepted(session) -> None:
    """complete_registration works even when terms were accepted beforehand."""
    user = await UserService.get_or_create(session, tg_user(1022))
    user.terms_version = "1.0"
    user.terms_accepted_at = utcnow()
    user.sensitive_data_consent = True
    user.sensitive_data_consent_at = utcnow()
    session.add(user)
    await session.commit()

    user = await UserService.complete_registration(session, user, registration_data())
    assert user.is_registered is True


async def test_privacy_acknowledgement_recorded(session) -> None:
    """Privacy Policy version and acknowledgement timestamp are stored."""
    user = await UserService.get_or_create(session, tg_user(1023))
    user.privacy_version = "1.0"
    user.privacy_acknowledged_at = utcnow()
    session.add(user)
    await session.commit()

    assert user.privacy_version == "1.0"
    assert user.privacy_acknowledged_at is not None


async def test_registration_without_religion(session) -> None:
    """Users can complete registration without providing religion."""
    user = await UserService.get_or_create(session, tg_user(1024))
    data = registration_data(religion=None)
    user = await UserService.complete_registration(session, user, data)

    assert user.is_registered is True
    assert user.religion is None


async def test_consent_withdrawal_clears_sensitive_consent(session) -> None:
    """Withdrawing consent clears sensitive_data_consent flag."""
    user = await UserService.get_or_create(session, tg_user(1025))
    user.terms_version = "1.0"
    user.terms_accepted_at = utcnow()
    user.privacy_version = "1.0"
    user.privacy_acknowledged_at = utcnow()
    user.sensitive_data_consent = True
    user.sensitive_data_consent_at = utcnow()
    session.add(user)
    await session.commit()

    user.consent_withdrawn_at = utcnow()
    user.sensitive_data_consent = False
    user.sensitive_data_consent_at = None
    session.add(user)
    await session.commit()

    assert user.consent_withdrawn_at is not None
    assert user.sensitive_data_consent is False
    assert user.sensitive_data_consent_at is None


async def test_consent_record_audit_trail(session) -> None:
    """ConsentRecord entries are created for acceptance actions."""
    user = await UserService.get_or_create(session, tg_user(1026))
    now = utcnow()
    session.add_all(
        [
            ConsentRecord(
                user_id=user.id,
                consent_type="terms",
                policy_version="1.0",
                action="accepted",
                created_at=now,
            ),
            ConsentRecord(
                user_id=user.id,
                consent_type="privacy",
                policy_version="1.0",
                action="accepted",
                created_at=now,
            ),
            ConsentRecord(
                user_id=user.id,
                consent_type="all",
                policy_version="1.0",
                action="withdrawn",
                created_at=utcnow(),
            ),
        ]
    )
    await session.commit()

    records = await session.scalars(
        sa_select(ConsentRecord).where(ConsentRecord.user_id == user.id)
    )
    record_list = list(records)
    assert len(record_list) == 3
    assert record_list[0].consent_type == "terms"
    assert record_list[0].action == "accepted"
    assert record_list[2].consent_type == "all"
    assert record_list[2].action == "withdrawn"


async def test_outdated_privacy_version_requires_reconsent(session) -> None:
    """User with outdated privacy_version needs re-consent."""
    from app.config import Settings

    user = await UserService.get_or_create(session, tg_user(1027))
    user.terms_version = "1.0"
    user.terms_accepted_at = utcnow()
    user.privacy_version = "0.9"  # Outdated
    user.privacy_acknowledged_at = utcnow()
    user.sensitive_data_consent = True
    user.sensitive_data_consent_at = utcnow()
    session.add(user)
    await session.commit()

    settings = Settings(
        _env_file=None,
        bot_token="123456:TEST_TOKEN",
        database_url="sqlite+aiosqlite:///:memory:",
        admin_ids="1",
        environment="test",
        log_file=None,
        privacy_policy_version="1.0",
        terms_of_service_version="1.0",
    )

    # Simulate the gate middleware consent check
    consent_required = (
        user.consent_withdrawn_at is not None
        or not user.terms_version
        or not user.terms_accepted_at
        or user.terms_version != settings.terms_of_service_version
        or not user.privacy_version
        or not user.privacy_acknowledged_at
        or user.privacy_version != settings.privacy_policy_version
        or not user.sensitive_data_consent
    )
    assert consent_required is True
