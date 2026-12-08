from django.db import migrations


GEM_PRICES = {
    80: 241900, 240: 726900, 500: 1211900, 1200: 2423900,
    1700: 3636900, 2500: 4847900, 6500: 15028900, 14000: 30057900,
}
FEATURED_SKINS = {
    'wolf-king': 'شاه گرگ',
    'titan-duke': 'دوک تایتان',
    'titan-queen': 'ملکه تایتان',
    'titan-champion': 'قهرمان تایتان',
    'titan-prince': 'شاهزاده تایتان',
    'titan-king': 'شاه تایتان',
    'nightmare-prince': 'شاهزاده کابوس',
    'cursed-champion': 'قهرمان نفرین‌شده',
}
PRICED_OPTIONS = (
    ('clans-gold-pass-3-standard', 'گلد پس ۳ دلاری · ۶ تا ۱۲ ساعت · ویژهٔ اولین خرید', 'battle_pass', 738900),
    ('clans-gold-pass-3-fast', 'گلد پس ۳ دلاری · ۵ تا ۶۰ دقیقه · ویژهٔ اولین خرید', 'battle_pass', 958900),
    ('clans-gold-pass-7-standard', 'گلد پس ۷ دلاری · ۶ تا ۱۲ ساعت', 'battle_pass', 1655900),
    ('clans-gold-pass-7-priority', 'گلد پس ۷ دلاری · ۱ تا ۶ ساعت', 'battle_pass', 1808900),
    ('clans-gold-pass-7-fast', 'گلد پس ۷ دلاری · ۵ تا ۶۰ دقیقه', 'battle_pass', 1919900),
    ('clans-event-pass-3', 'بلیت رویداد ۳ دلاری', 'battle_pass', 651900),
    ('clans-event-pass-5', 'بلیت رویداد ۵ دلاری', 'battle_pass', 1086900),
    ('clans-scenery-15', 'منظرهٔ نظامی', 'special_offer', 1692900),
)


def seed_clans_catalog(apps, schema_editor):
    database = schema_editor.connection.alias
    categories = apps.get_model('Dstore', 'Category').objects.using(database)
    products = apps.get_model('Dstore', 'Product').objects.using(database)
    category, _ = categories.get_or_create(slug='clash-of-clans', defaults={'name': 'کلش آف کلنز'})
    entries = [
        (f'clans-gems-{amount}', f'{amount:,} جم کلش آف کلنز', 'currency', price)
        for amount, price in GEM_PRICES.items()
    ]
    entries.extend((f'clans-skin-{slug}', title, 'skin', 2424000) for slug, title in FEATURED_SKINS.items())
    entries.extend(PRICED_OPTIONS)
    for slug, title, product_type, price in entries:
        products.get_or_create(slug=slug, defaults={
            'category': category, 'title': title, 'product_type': product_type, 'price': price,
        })


class Migration(migrations.Migration):
    dependencies = [('Dstore', '0005_seed_clash_royale_catalog')]
    operations = [migrations.RunPython(seed_clans_catalog, migrations.RunPython.noop)]
