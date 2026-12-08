from django.db import migrations


GEMS = (
    (80, 241900), (240, 726900), (500, 1211900), (1200, 2423900),
    (1700, 3635900), (2500, 4847900), (6500, 15028800), (14000, 30057900),
)


def seed_clash_royale_catalog(apps, schema_editor):
    database = schema_editor.connection.alias
    categories = apps.get_model('Dstore', 'Category').objects.using(database)
    products = apps.get_model('Dstore', 'Product').objects.using(database)
    category, _ = categories.get_or_create(slug='clash-royale', defaults={'name': 'کلش رویال'})
    # The category page publishes exact prices for these packages and passes.
    entries = [
        (f'royale-gems-{amount}', f'{amount:,} جم کلش رویال', 'currency', price)
        for amount, price in GEMS
    ]
    entries.extend((
        ('royale-mini-pass', 'مینی پس', 'battle_pass', 1212000),
        ('royale-diamond-pass', 'رویال پس (دیاموند پس)', 'battle_pass', 2908800),
    ))
    for slug, title, product_type, price in entries:
        products.get_or_create(slug=slug, defaults={
            'category': category, 'title': title, 'product_type': product_type, 'price': price,
        })


class Migration(migrations.Migration):
    dependencies = [('Dstore', '0004_seed_free_fire_catalog')]
    operations = [migrations.RunPython(seed_clash_royale_catalog, migrations.RunPython.noop)]
