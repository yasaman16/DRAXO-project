from django.db import migrations


def add_ak117_battle_royale(apps, schema_editor):
    builds = apps.get_model('Dpages', 'GameBuild').objects.using(schema_editor.connection.alias)
    pieces = apps.get_model('Dpages', 'BuildPiece').objects.using(schema_editor.connection.alias)
    build, created = builds.get_or_create(slug='ak117-br', defaults={
        'item': 'AK117', 'aliases': 'ای کی ۱۱۷، ای کی 117',
        'category': 'تفنگ تهاجمی', 'mode': 'br', 'published': True,
        'title': 'بتل رویال با خشاب ۴۰تایی',
        'summary': 'این ترکیب داخل بازی برای بازیکن‌هایی است که خشاب بزرگ‌تر می‌خواهند و بیشتر در فاصلهٔ متوسط درگیر می‌شوند.',
    })
    if created:
        for position, (slot, name) in enumerate((
            ('دهانه', 'OWC Light Compensator'),
            ('لوله', 'OWC Marksman'),
            ('قنداق', 'No Stock'),
            ('دستهٔ جلو', 'Strike Foregrip'),
            ('خشاب', '40 Round Extended Mag'),
        ), 1):
            pieces.create(build=build, position=position, slot=slot, name=name)


class Migration(migrations.Migration):
    dependencies = [('Dpages', '0003_starter_game_builds')]
    operations = [migrations.RunPython(add_ak117_battle_royale, migrations.RunPython.noop)]
