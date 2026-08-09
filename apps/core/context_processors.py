from django.conf import settings as django_settings

from .models import SectionToggle, SiteSettings


def site_settings(request):
    """
    Makes site-wide settings available in every template as `site`, so
    templates never hard-code company name/phone/social links (see spec §3).
    Falls back to .env-driven defaults if the DB row hasn't been created yet
    (e.g. before the first migration/fixture load).
    """
    try:
        settings_obj = SiteSettings.objects.current()
    except Exception:
        settings_obj = None

    if settings_obj is None:
        class _Fallback:
            company_name = django_settings.COMPANY_NAME_DEFAULT
            tagline = django_settings.COMPANY_TAGLINE_DEFAULT
            phone_number = django_settings.PHONE_NUMBER_DEFAULT
            whatsapp_number = django_settings.WHATSAPP_NUMBER_DEFAULT
            email_address = django_settings.EMAIL_ADDRESS_DEFAULT
            company_address = django_settings.COMPANY_ADDRESS_DEFAULT
            google_maps_url = django_settings.GOOGLE_MAPS_URL_DEFAULT
            instagram_url = django_settings.INSTAGRAM_URL_DEFAULT
            linkedin_url = django_settings.LINKEDIN_URL_DEFAULT
            facebook_url = django_settings.FACEBOOK_URL_DEFAULT
            youtube_url = django_settings.YOUTUBE_URL_DEFAULT
            primary_color = django_settings.PRIMARY_COLOR_DEFAULT
            secondary_color = django_settings.SECONDARY_COLOR_DEFAULT
            accent_color = django_settings.ACCENT_COLOR_DEFAULT
            logo = None
            favicon = None
            footer_text = ""
        settings_obj = _Fallback()

    try:
        toggles = {t.section_key: t for t in SectionToggle.objects.all()}
    except Exception:
        toggles = {}

    return {"site": settings_obj, "section_toggles": toggles}
