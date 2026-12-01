from django.db import migrations


STARTER_BUILDS = (
    ('m4-mp', 'M4', 'ام فور، ام ۴', 'تفنگ تهاجمی', 'mp', 'مولتی متعادل',
     (('لوله', 'MIP Light'), ('قنداق', 'No Stock'), ('دستهٔ جلو', 'Merc Foregrip'),
      ('خشاب', '40 Round Extended Mag'), ('دستهٔ عقب', 'Rubberized Grip Tape'))),
    ('m4-br', 'M4', 'ام فور، ام ۴', 'تفنگ تهاجمی', 'br', 'بتل رویال با خشاب بزرگ',
     (('لوله', 'OWC Marksman'), ('قنداق', 'YKM Combat Stock'), ('دستهٔ جلو', 'Ranger Foregrip'),
      ('خشاب', '50 Round Extended Mag'), ('دستهٔ عقب', 'Rubberized Grip Tape'))),
    ('ak117-mp', 'AK117', 'ای کی ۱۱۷، ای کی 117', 'تفنگ تهاجمی', 'mp', 'مولتی سریع',
     (('دهانه', 'RTC Light Muzzle Brake'), ('قنداق', 'OWC Skeleton Stock'),
      ('لیزر', 'OWC Laser - Tactical'), ('خشاب', '40 Round Extended Mag'),
      ('دستهٔ عقب', 'Stippled Grip Tape'))),
    ('hog-cycle', 'Hog Rider', 'هوگ رایدر، هاگ رایدر', 'چرخه‌ای', 'deck', 'چرخهٔ هوگ ۲٫۶',
     (('حمله', 'Hog Rider'), ('دفاع هوایی', 'Musketeer'), ('ساختمان', 'Cannon'),
      ('پشتیبانی', 'Ice Golem'), ('چرخه', 'Skeletons'), ('چرخه', 'Ice Spirit'),
      ('طلسم', 'Fireball'), ('طلسم', 'The Log'))),
)


def add_starter_builds(apps, schema_editor):
    build_model = apps.get_model('Dpages', 'GameBuild')
    piece_model = apps.get_model('Dpages', 'BuildPiece')
    alias = schema_editor.connection.alias
    for slug, item, aliases, category, mode, title, pieces in STARTER_BUILDS:
        build, created = build_model.objects.using(alias).get_or_create(
            slug=slug, defaults={
                'item': item, 'aliases': aliases, 'category': category,
                'mode': mode, 'title': title, 'published': True,
            },
        )
        if created:
            piece_model.objects.using(alias).bulk_create([
                piece_model(build=build, position=position, slot=slot, name=name)
                for position, (slot, name) in enumerate(pieces, 1)
            ])


class Migration(migrations.Migration):
    dependencies = [('Dpages', '0002_gamebuild_buildpiece')]
    operations = [migrations.RunPython(add_starter_builds, migrations.RunPython.noop)]
