from django.conf import settings


def site_footer(request):
    return {
        'site_footer_badges': [
            badge for badge in settings.SITE_FOOTER_BADGES
            if badge['url'] and badge['image']
        ],
    }
