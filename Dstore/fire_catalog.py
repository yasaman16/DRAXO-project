FIRE_SLUGS = ('free-fire', 'free-fire-mobile')

FIRE_SECTIONS = (
    ('diamonds', 'بسته‌های جم فری فایر', tuple(
        (f'fire-diamonds-{amount}', f'{amount:,} جم فری فایر')
        for amount in (110, 231, 341, 462, 583, 693, 814, 1045, 1188, 1771, 2420, 3608, 4840)
    )),
    ('memberships', 'عضویت فری فایر', (
        ('fire-weekly', 'عضویت هفتگی'),
        ('fire-monthly', 'عضویت ماهانه'),
    )),
    ('level-up', 'لول آپ پس', (
        ('fire-level-up-4', 'لول آپ پس ۴ دلاری'),
        ('fire-level-up-5', 'لول آپ پس ۵ دلاری'),
    )),
    ('gift-codes', 'کدهای گیفت جم', tuple(
        (f'fire-gift-{amount}', f'کد گیفت {amount:,} جم')
        for amount in (100, 210, 530, 1080, 2200)
    )),
)


def diamond_art(tile):
    return f'Dstore/art/fire-diamonds-{tile + 1}.webp'


FIRE_PREVIEWS = {
    slug: {
        'slug': slug, 'title': title, 'label': label,
        'art': diamond_art(min(index // 4, 3) if group == 'diamonds' else offset),
        'filter': group,
        'units': slug.rsplit('-', 1)[-1] if group in ('diamonds', 'gift-codes') else '',
        'gift_code': group == 'gift-codes',
    }
    for offset, (group, label, entries) in enumerate(FIRE_SECTIONS)
    for index, (slug, title) in enumerate(entries)
}
