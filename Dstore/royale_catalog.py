ROYALE_SLUGS = ('clash-royale', 'clash-royale-mobile')
ROYALE_FILTERS = (('gems', 'بسته‌های جم'), ('passes', 'پس‌ها'), ('offers', 'آفرها و شکلک‌ها'))
ROYALE_GEMS = (80, 240, 500, 1200, 1700, 2500, 6500, 14000)
ROYALE_ART = 'Dstore/art/royale-gems-1.webp'

ROYALE_CATALOGUE = {
    f'royale-gems-{amount}': {
        'title': f'{amount:,} جم کلش رویال', 'filter': 'gems', 'units': str(amount),
        'art': f'Dstore/art/royale-gems-{index}.webp',
    }
    for index, amount in enumerate(ROYALE_GEMS, start=1)
}
ROYALE_CATALOGUE.update({
    'royale-mini-pass': {
        'title': 'مینی پس', 'filter': 'passes', 'art': 'Dpages/art/royale-cards/knight.png',
    },
    'royale-diamond-pass': {
        'title': 'رویال پس (دیاموند پس)', 'filter': 'passes', 'art': 'Dpages/art/royale-cards/monk.png',
    },
    'royale-special-offer': {
        'title': 'آفر کلش رویال', 'filter': 'offers', 'art': 'Dpages/art/royale-cards/royal-ghost.png',
        'choices': {str(value): f'آفر {value} دلاری' for value in (1, 2, 3, 4, 5, 7, 10, 12, 15, 20, 50)},
    },
    'royale-emotes': {
        'title': 'شکلک کلش رویال', 'filter': 'offers', 'art': 'Dpages/art/royale-cards/baby-dragon.png',
        'choices': {
            'baby-dragon': 'بچه اژدها', 'angry-musketeer': 'تفنگدار عصبانی', 'wizard': 'جادوگر',
            'pig': 'خوک', 'hog-rider': 'خوک‌سوار', 'dancing-goblin': 'رقص گابلین',
            'knight': 'شوالیه', 'golem-king': 'غول سنگی و پادشاه',
            'crying-musketeer': 'گریهٔ تفنگدار', 'crying-goblin': 'گریهٔ گابلین',
        },
    },
    'royale-hero-launch': {
        'title': 'آفر شروع قهرمان', 'filter': 'offers', 'art': 'Dpages/art/royale-cards/golden-knight.png',
        'choices': {'musketeer': 'آفر تفنگدار', 'knight': 'آفر شوالیه', 'giant': 'آفر جاینت'},
    },
})

ROYALE_OPTIONS = {
    f'{slug}-{option}': {'title': title, 'art': entry['art'], 'parent': slug}
    for slug, entry in ROYALE_CATALOGUE.items()
    for option, title in entry.get('choices', {}).items()
}
