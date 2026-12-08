import json
from pathlib import Path


CLANS_GEMS = (80, 240, 500, 1200, 1700, 2500, 6500, 14000)
CLANS_SLUGS = ('clash-of-clans', 'coc')
CLANS_PRODUCT_TYPES = ('currency', 'battle_pass', 'special_offer', 'skin')
CLANS_FILTERS = (
    ('gems', 'جم کلش'), ('passes', 'گلد پس و بلیت رویداد'),
    ('offers', 'آفرها'), ('scenery', 'منظره‌ها'), ('skins', 'پوسته‌ها'),
)
CLANS_FEATURED_SKINS = (
    'jingle-prince', 'wolf-king', 'titan-duke', 'titan-queen', 'titan-champion',
    'titan-prince', 'titan-king', 'nightmare-prince', 'cursed-champion',
)
CLANS_CHEST_ART = 'Dstore/art/clans-chest.webp'
CLANS_SCENERY = (
    'ریخته‌گری تایتان', 'وار تایتان', 'شکار زمستانی', 'سیزدهمین سالگرد کلش', 'ادیسه',
    'پادشاهی ویران‌شده', 'پول در بانک', 'درگاه‌های کیهانی', 'سایبری', 'سرزمین ویران‌شده',
    'شب‌های صحرا', 'عصر یخبندان', 'کاوش شگفت‌انگیز', 'کیهانی کلش', 'نظامی',
    'نمایش پرشور و درهم‌برهم', 'میدان نبرد افتخار', 'قهرمان', 'پیکسل', 'شبح', 'شطرنج',
    'آینده', 'غارهای گابلین', 'کتاب‌های کلش', 'دوران تاریک', 'نقاش', 'تئاتر جادویی',
    'خوش و خرم', 'شیرینی زنجبیلی', 'سایه', 'اسرارآمیز', 'روز برفی', 'قبرستان کدوتنبل',
    'کوهستان ببر', 'دهمین سالگرد کلش', 'اشکال کلشی', 'تابستان', 'جشنواره کلش',
    'جنگل حماسی', 'دزد دریایی', 'رویال', 'زمستان حماسی', 'کوهستان خوک', 'نخستین',
    'نهمین سالگرد کلش',
)
CLANS_OFFERS = {
    'clans-gold-pass': {
        'title': 'گلد پس (بلیت طلایی)', 'filter': 'passes',
        'art': 'Dstore/art/clans-guardian.webp',
        'choices': {
            '3-standard': 'گلد پس ۳ دلاری · ۶ تا ۱۲ ساعت · ویژهٔ اولین خرید',
            '3-fast': 'گلد پس ۳ دلاری · ۵ تا ۶۰ دقیقه · ویژهٔ اولین خرید',
            '7-standard': 'گلد پس ۷ دلاری · ۶ تا ۱۲ ساعت',
            '7-priority': 'گلد پس ۷ دلاری · ۱ تا ۶ ساعت',
            '7-fast': 'گلد پس ۷ دلاری · ۵ تا ۶۰ دقیقه',
        },
    },
    'clans-event-pass': {
        'title': 'بلیت رویداد', 'filter': 'passes',
        'art': 'Dstore/art/clans-explorer.webp',
        'choices': {'3': 'بلیت رویداد ۳ دلاری', '5': 'بلیت رویداد ۵ دلاری'},
    },
    'clans-scenery': {
        'title': 'منظرهٔ دهکده', 'filter': 'scenery', 'art': 'Dstore/art/clans-catalog-hero.webp',
        'choices': {str(index): f'منظرهٔ {name}' for index, name in enumerate(CLANS_SCENERY, start=1)},
    },
    'clans-feel-the-power': {
        'title': 'آفر همیشه کمه (لذت قدرت)', 'filter': 'offers', 'art': CLANS_CHEST_ART,
        'choices': {str(amount): f'لذت قدرت · {amount:,} جم · {dollars} دلاری'
                    for amount, dollars in ((750, 3), (2600, 10), (6000, 20))},
    },
    'clans-special-offer': {
        'title': 'بستهٔ پیشنهاد ویژه', 'filter': 'offers', 'art': CLANS_CHEST_ART,
        'choices': {str(dollars): f'آفر {dollars} دلاری'
                    for dollars in (1, 2, 3, 4, 5, 7, 8, 10, 12, 15, 20, 50)},
    },
    'clans-builder-pack': {
        'title': 'بستهٔ سازنده (بیلدر پک)', 'filter': 'offers', 'art': CLANS_CHEST_ART,
        'choices': {
            '500': 'بستهٔ سازنده · ۵۰۰ جم و کارگر',
            '1000': 'بستهٔ سازنده · ۱٬۰۰۰ جم و کارگر',
            '2000': 'بستهٔ سازنده · ۲٬۰۰۰ جم و کارگر',
            'builder-base': 'بستهٔ سازنده · ۱٬۲۰۰ جم و کارگر دهکدهٔ سازنده',
        },
    },
}
CLANS_OPTIONS = {
    f'{slug}-{option}': {'title': title, 'filter': offer['filter'], 'art': offer['art'], 'parent': slug}
    for slug, offer in CLANS_OFFERS.items()
    for option, title in offer['choices'].items()
}
CLANS_HEROES = {
    'king': 'پادشاه بربر',
    'queen': 'ملکه کماندار',
    'warden': 'نگهبان بزرگ',
    'champion': 'قهرمان سلطنتی',
    'prince': 'شاهزاده مینیون',
    'duke': 'دوک اژدها',
}

with Path(__file__).with_name('clans_skins.json').open(encoding='utf-8') as catalog:
    CLANS_SKINS = {
        skin['slug']: skin
        for skin in json.load(catalog)
    }


def clans_gem_preview(amount):
    return {
        'slug': f'clans-gems-{amount}',
        'amount': amount,
        'title': f'{amount:,} جم کلش آف کلنز',
        'label': 'جم کلش آف کلنز',
        'filter': 'gems',
        'units': str(amount),
        'art': f'Dstore/art/clans-gems-{CLANS_GEMS.index(amount) // 2 + 1}.webp',
    }
