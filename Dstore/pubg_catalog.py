PUBG_SLUGS = ('pubg-mobile', 'pubg')
PUBG_PACKS = (60, 325, 660, 1800, 120, 180, 3850, 8100)
PUBG_UNAVAILABLE_PACKS = (30, 40, 10800, 10920)
PUBG_COIN_ART = 'Dstore/art/pubg-ice-uc-1.webp'
PUBG_LABEL = 'یوسی با آیدی · پابجی موبایل · UC'


def pubg_preview(amount):
    art_index = 1 + sum(amount >= threshold for threshold in (325, 660, 1800))
    return {
        'slug': f'pubg-uc-{amount}',
        'amount': amount,
        'title': f'{amount:,} یوسی پابجی',
        'units': str(amount),
        'label': PUBG_LABEL,
        'filter': 'uc',
        'art': f'Dstore/art/pubg-ice-uc-{art_index}.webp',
        'unavailable': amount in PUBG_UNAVAILABLE_PACKS,
    }
