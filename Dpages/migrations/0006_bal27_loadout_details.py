from django.db import migrations


def add_details(apps, schema_editor):
    database = schema_editor.connection.alias
    builds = apps.get_model('Dpages', 'GameBuild').objects.using(database)
    pieces = apps.get_model('Dpages', 'BuildPiece').objects.using(database)
    for mode, title, summary, notes in (
        ('mp', 'تهاجمی', 'برای جابه‌جایی سریع و درگیری‌های نزدیک تا متوسط در مولتی‌پلیر.', (
            'در بازی صدا را کم می‌کند و برد آسیب را افزایش می‌دهد.',
            'سرعت حرکت و ورود به حالت نشانه‌گیری را بالا می‌برد.',
            'به نشانه‌گیری سریع‌تر و پخش کمتر گلوله کمک می‌کند.',
            'پراکندگی شلیک هنگام نشانه‌گیری را کم می‌کند.',
            'کنترل لگد افقی و عمودی را بهتر می‌کند.',
        )),
        ('br', 'کنترل در برد بلند', 'برای درگیری در فاصله‌های بیشتر در نقشهٔ بتل رویال.', (
            'صدا و لگد افقی را کم می‌کند و برد را افزایش می‌دهد.',
            'پراکندگی و لگد را کمتر می‌کند.',
            'به نشانه‌گیری سریع‌تر و پخش کمتر گلوله کمک می‌کند.',
            'لگد افقی را کمتر می‌کند و شلیک بعد از دویدن را سریع‌تر می‌کند.',
            'کنترل لگد افقی و عمودی را بهتر می‌کند.',
        )),
    ):
        original_title = 'مولتی‌پلیر' if mode == 'mp' else 'بتل رویال'
        slug = f'bal-27-{mode}-ref-1'
        build = builds.filter(slug=slug).first()
        if build is None:
            continue
        builds.filter(pk=build.pk, title=f'{original_title} · ترکیب 1').update(title=title)
        builds.filter(pk=build.pk, summary='').update(summary=summary)
        if mode == 'mp':
            builds.filter(pk=build.pk, perks='').update(perks='Lightweight, Quick Fix, High Alert')
        for position, note in enumerate(notes, 1):
            pieces.filter(build_id=build.pk, position=position, note='').update(note=note)


class Migration(migrations.Migration):
    dependencies = [('Dpages', '0005_codm_reference_loadouts')]
    operations = [migrations.RunPython(add_details, migrations.RunPython.noop)]
