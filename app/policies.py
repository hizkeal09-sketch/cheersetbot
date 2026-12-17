"""Privacy Policy and Terms of Service text for Cheers Dating.

IMPORTANT (legal review required):
- These are draft documents. They do NOT constitute legal advice and have NOT
  been reviewed by a qualified attorney.
- No legal company name or registered address is used; the operator/contact is
  @Yenefekirbot (Telegram).
- No claim of legal compliance is made. Ethiopia's data localization and
  cross-border transfer requirements (Vercel / Neon hosting) must be reviewed
  by counsel before publication.
- Data retention periods and account deletion behavior below describe current
  implementation behavior and must be confirmed against legal requirements.
"""

from __future__ import annotations

from app.config import get_settings

# ---------------------------------------------------------------------------
# Policy versions (updateable via environment without code changes)
# ---------------------------------------------------------------------------


def privacy_policy_version() -> str:
    return get_settings().privacy_policy_version


def terms_of_service_version() -> str:
    return get_settings().terms_of_service_version


# ---------------------------------------------------------------------------
# Privacy Policy
# ---------------------------------------------------------------------------

PRIVACY_POLICY_TEXT = (
    "🔒 <b>Cheers Dating — Privacy Policy</b>\n"
    f"Version {privacy_policy_version()}\n\n"
    "<b>Operator / contact</b>\n"
    "Cheers Dating is operated by @Yenefekirbot on Telegram.\n"
    "Questions or requests: contact @Yenefekirbot.\n\n"
    "<b>1. What we collect</b>\n"
    "• Telegram user ID and username (provided by Telegram when you start the bot).\n"
    "• First name, date of birth, gender, religion, city, bio, interests, "
    "relationship intention, and up to 3 profile photos (you provide these during registration).\n"
    "• Phone number (shared by you via the Telegram contact button; never shown to other members).\n"
    "• Messages exchanged between matched members (stored so reports can be investigated).\n"
    "• Your activity within the bot (likes, matches, blocks, reports, pauses).\n\n"
    "<b>2. How we use your data</b>\n"
    "• To verify you are 18 or older and power age-based matching.\n"
    "• To show your profile to other members and recommend potential matches.\n"
    "• To deliver messages only between mutually matched members.\n"
    "• To investigate reports, enforce safety rules, and ban abusive accounts.\n"
    "• To operate and improve the service.\n\n"
    "<b>3. What others see</b>\n"
    "• Your Telegram username and numeric ID are NEVER shown to other members.\n"
    "• Your phone number is NEVER shown to other members.\n"
    "• Other members see only the profile you choose to create: first name, age, "
    "city, bio, interests, intention, and photos.\n\n"
    "<b>4. Data storage</b>\n"
    "• Data is stored in a database hosted by Neon (PostgreSQL) and served through Vercel.\n"
    "• This means your data may be processed outside Ethiopia. Cross-border transfer "
    "and Ethiopian data localization requirements require legal review before publication.\n\n"
    "<b>5. Your rights</b>\n"
    "• You can edit your profile, pause discovery, or delete your account at any time.\n"
    "• Use /deleteaccount to permanently erase your profile and associated data.\n"
    "• You can withdraw consent for sensitive data processing (see below); withdrawing "
    "consent may prevent you from using the service.\n\n"
    "<b>6. Sensitive personal data</b>\n"
    "• Religion and other profile details you provide may be considered sensitive "
    "personal data under applicable law.\n"
    "• We require separate, explicit consent to process this data before registration.\n"
    "• You can withdraw this consent at any time.\n\n"
    "<b>7. Data retention</b>\n"
    "• Account deletion removes your profile, photos, likes, matches, messages, "
    "blocks, and reports.\n"
    "• Admin audit entries are retained with the target user reference cleared, so "
    "moderation decisions remain accountable.\n"
    "• Exact retention periods for backups and logs must be confirmed with legal counsel.\n\n"
    "<b>8. No sale of personal data</b>\n"
    "• We do not sell your personal data to third parties.\n\n"
    "This document is a draft and has not been reviewed by legal counsel. "
    "Do not rely on it as a statement of legal compliance."
)


# ---------------------------------------------------------------------------
# Terms of Service
# ---------------------------------------------------------------------------

TERMS_OF_SERVICE_TEXT = (
    "📋 <b>Cheers Dating — Terms of Service</b>\n"
    f"Version {terms_of_service_version()}\n\n"
    "<b>Operator / contact</b>\n"
    "Cheers Dating is operated by @Yenefekirbot on Telegram.\n"
    "Questions: contact @Yenefekirbot.\n\n"
    "<b>1. Acceptance</b>\n"
    "By using Cheers Dating you agree to these Terms and to our Privacy Policy. "
    "If you do not agree, do not use the bot.\n\n"
    "<b>2. Age requirement</b>\n"
    "You must be 18 years or older to use Cheers Dating. We verify age through "
    "self-attested date of birth during registration.\n\n"
    "<b>3. Account registration</b>\n"
    "• You must accept the Terms of Service before registering.\n"
    "• You must give separate consent to processing of sensitive personal data.\n"
    "• You must provide a valid phone number via the Telegram contact button.\n"
    "• One account per person; duplicate accounts may be removed.\n\n"
    "<b>4. Your conduct</b>\n"
    "• Do not send money to anyone you meet on Cheers.\n"
    "• Do not share phone numbers, usernames, emails, or links in chat.\n"
    "• Do not harass, scam, or impersonate others.\n"
    "• Do not post nudity or illegal content.\n"
    "• Violations may result in warnings, suspension, or permanent bans.\n\n"
    "<b>5. Matching and messaging</b>\n"
    "• You only see and message members who have mutually liked you.\n"
    "• You can unmatch, block, or report anyone at any time.\n"
    "• Messages are stored so reports can be investigated.\n\n"
    "<b>6. Account deletion</b>\n"
    "• You can delete your account at any time using /deleteaccount.\n"
    "• Deletion permanently removes your profile, photos, likes, matches, messages, "
    "blocks, and reports.\n"
    "• Admin audit entries are retained with the target user reference cleared.\n\n"
    "<b>7. Changes to these Terms</b>\n"
    "• We may update these Terms. The version number is shown at the top.\n"
    "• If we make material changes, you will be asked to accept the new version "
    "before continuing to use the bot.\n\n"
    "<b>8. No warranty</b>\n"
    "• The service is provided as-is. We do not guarantee matches, safety, or "
    "the identity of other members.\n"
    "• Meet in public places and tell a friend where you are going.\n\n"
    "This document is a draft and has not been reviewed by legal counsel. "
    "Do not rely on it as a statement of legal compliance."
)


# ---------------------------------------------------------------------------
# Sensitive data consent notice
# ---------------------------------------------------------------------------

SENSITIVE_DATA_CONSENT_TEXT = (
    "🛡 <b>Consent for sensitive personal data</b>\n\n"
    "Your religion and other profile details may be considered sensitive personal "
    "data under applicable data protection law.\n\n"
    "By consenting, you agree that Cheers Dating may:\n"
    "• Store and display your religion on your profile.\n"
    "• Use your religion for matching and filtering.\n"
    "• Process this data to operate the dating service.\n\n"
    "You can withdraw this consent at any time. Withdrawing consent may prevent "
    "you from using the service, since this data is part of your profile.\n\n"
    "Contact @Yenefekirbot with questions or to withdraw consent."
)
