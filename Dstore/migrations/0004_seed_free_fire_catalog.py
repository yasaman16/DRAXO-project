from django.db import migrations


DIAMONDS = (
    (110, 312900), (231, 625900), (341, 938900), (462, 1251900),
    (583, 1565900), (693, 1878900), (814, 2504900), (1045, 2817900),
    (1188, 3131000), (1771, 5322900), (2420, 6261900),
    (3608, 9392900), (4840, 15654900),
)
GIFT_CODES = ((100, 314800), (210, 629600), (530, 1574000), (1080, 3148000), (2200, 6610800))
OFFERS = (
    ('fire-weekly', 'عضویت هفتگی', 'special_offer', 663000),
    ('fire-monthly', 'عضویت ماهانه', 'special_offer', 3313000),
    ('fire-level-up-4', 'لول آپ پس ۴ دلاری', 'battle_pass', 439900),
    ('fire-level-up-5', 'لول آپ پس ۵ دلاری', 'battle_pass', 549900),
)


def seed_free_fire_catalog(apps, schema_editor):
    categories = apps.get_model('Dstore', 'Category').objects.using(schema_editor.connection.alias)
    products = apps.get_model('Dstore', 'Product').objects.using(schema_editor.connection.alias)
    category, _ = categories.get_or_create(slug='free-fire', defaults={'name': 'فری فایر'})

    # Initial product prices in toman from https://gamogift.com/free-fire-gem/
    entries = [
        (f'fire-diamonds-{amount}', f'{amount:,} جم فری فایر', 'currency', price)
        for amount, price in DIAMONDS
    ]
    entries.extend(OFFERS)
    entries.extend(
        (f'fire-gift-{amount}', f'کد گیفت {amount:,} جم', 'gift_card', price)
        for amount, price in GIFT_CODES
    )
    for slug, title, product_type, price in entries:
        products.get_or_create(slug=slug, defaults={
            'category': category,
            'title': title,
            'product_type': product_type,
            'price': price,
        })


class Migration(migrations.Migration):
    dependencies = [('Dstore', '0003_alter_product_product_type')]
    operations = [
        migrations.RunPython(seed_free_fire_catalog, migrations.RunPython.noop),
    ]
