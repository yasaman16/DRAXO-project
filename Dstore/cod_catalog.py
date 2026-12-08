COD_SLUGS = ('call-of-duty-mobile', 'codm', 'call-of-duty')

CP_VARIANTS = {
    'standard': ('سی‌پی معمولی', (80, 420, 880, 2400, 5000, 10800, 160, 240, 320, 400, 480, 500,
                                560, 580, 660, 720, 740, 960, 1040, 1120, 1300, 1760)),
    'economy': ('سی‌پی اقتصادی', (420, 880, 1760, 2400, 4800, 7200, 12000)),
    'double': ('سی‌پی دوبل', (80, 400, 800, 2000, 4000, 8000)),
    'double-slow': ('سی‌پی دوبل زمان‌بر', (800, 2000, 4000, 8000)),
    'slow': ('سی‌پی زمان‌بر', (420, 880, 1760, 2400, 5000, 10800)),
    'limited': ('سی‌پی محدود', (3200,)),
    'promo': ('آفر سی‌پی', (80,)),
}

CP_ART = 'Dstore/art/cod-reference-cp.webp'
OFFER_ART = 'Dstore/art/limited-time-offer.webp'
INSTANT_PACKS = (2400, 5000, 10800)

# Products with separate artwork in the reference catalogue.
OFFER_VARIANTS = {
    'cod-gold-card-100': ('آفر ۱۰۰ سی‌پی + کارت طلایی', 'cod-product-ticket.webp', 100),
    'cod-vargos-100': ('آفر ۱۰۰ سی‌پی + آیتم لجند Vargos', 'starter-pack.webp', 100),
    'cod-gold-card-limited-100': ('آفر محدود ۱۰۰ سی‌پی + کارت طلایی', 'limited-time-offer.webp', 100),
    'cod-street-fighter': ('آفر محدود Street Fighter سه دلاری', 'chain-offer.webp', None),
    'cod-ghost-ir-in': ('آفر گوست ریجن ایران و هند', 'operator-3.webp', None),
    'cod-supply-monthly': ('ساپلای پس ماهانه چهار دلاری', 'rebate-upgrade-card.webp', None),
    'cod-zane': ('آفر محدود اسکین زین', 'operator-4.webp', None),
    'cod-series-armory': ('آفر سه دلاری سریز آرموری', 'vault.webp', None),
    'cod-supply-weekly': ('ساپلای پس هفتگی دو دلاری', 'supply-pass.webp', None),
    'cod-ground-forces-ir': ('آفر گرند فورس ریجن ایران', 'ground-forces.webp', None),
    'cod-ground-forces-in': ('آفر گرند فورس ریجن هند', 'ground-forces.webp', None),
    'cod-limited-one-dollar': ('آفر محدود یک دلاری', 'limited-time-premium.webp', None),
    'cod-price-ir-in': ('آفر پرایس ریجن ایران و هند', 'operator-2.webp', None),
}


def cp_entry(group, amount):
    label = CP_VARIANTS[group][0]
    units = f'{amount:,}'
    variant = {
        'standard': 'فوری' if amount in INSTANT_PACKS else '',
        'economy': 'فوری اقتصادی' if amount >= 2400 else 'اقتصادی',
        'double': 'فوری دوبل' if amount >= 2000 else 'دوبل',
        'double-slow': 'دوبل زمان‌بر',
        'slow': 'زمان‌بر',
        'limited': 'فوری محدود',
        'promo': 'هدیه',
    }[group]
    if group in ('double', 'double-slow'):
        units = f'{units} + {units}'
    title = f'{units} سی‌پی'
    if variant:
        title = f'{title} {variant}'
    art = CP_ART
    scale = amount * 2 if group in ('double', 'double-slow') else amount
    if group == 'promo':
        art = 'Dstore/art/cod-product-gold-coin.webp'
    elif scale == 80:
        art = 'Dstore/art/cod-product-silver-coin.webp'
    elif scale >= 10000:
        art = 'Dstore/art/cod-product-vault.webp'
    elif scale >= 800:
        art = 'Dstore/art/cod-product-silver-stack.webp'
    return {
        'slug': f'cp-{group}-{amount}', 'group': group, 'filter': 'cp', 'amount': amount,
        'units': units, 'variant': variant, 'title': title, 'label': label, 'art': art,
        'unavailable': group == 'slow' and amount in (420, 1760),
    }


def cod_reference_catalog():
    entries = [
        cp_entry(group, amount)
        for group, (_, amounts) in CP_VARIANTS.items()
        for amount in amounts
    ]
    entries.extend({
        'slug': slug, 'group': 'offers', 'filter': 'offers',
        'title': title, 'units': str(amount) if amount else '', 'label': 'آفر کالاف',
        'art': f'Dstore/art/{art}',
    } for slug, (title, art, amount) in OFFER_VARIANTS.items())
    return {entry['slug']: entry for entry in entries}
