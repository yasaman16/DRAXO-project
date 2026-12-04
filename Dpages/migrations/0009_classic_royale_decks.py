from django.db import migrations


DECKS = (
    (
        'lava-balloon', 'Lava Hound', 'لاوا بالن، لاوا بالون', 'بیت‌داون',
        'لاوا هاند و بالن',
        'لاوا هاند را برای جذب ضربه جلو بفرست و بالن را برای ضربه به برج پشت آن قرار بده. سنگ قبر و مگا مینیون را برای دفاع نگه دار.',
        ('Lava Hound', 'Balloon', 'Baby Dragon', 'Mega Minion', 'Tombstone', 'Barbarians', 'Fireball', 'Arrows'),
    ),
    (
        'graveyard-control', 'Graveyard', 'گریویارد، قبرستان', 'کنترل',
        'کنترل گریویارد',
        'اول با ساختمان و نیروهای پخشی دفاع کن. در ضدحمله، نایت را جلو بفرست و وقتی برج روی او متمرکز شد، گریویارد را بازی کن.',
        ('Graveyard', 'Knight', 'Baby Dragon', 'Ice Wizard', 'Tombstone', 'Tornado', 'Poison', 'Barbarian Barrel'),
    ),
    (
        'classic-log-bait', 'Goblin Barrel', 'بشکه گابلین، لاگ بیت', 'بیت',
        'لاگ بیت کلاسیک',
        'پرنسس و گابلین گنگ حریف را به خرج کردن طلسم کوچک وادار می‌کنند. بعد از مصرف آن طلسم، بشکه را روی برج بفرست.',
        ('Goblin Barrel', 'Princess', 'Goblin Gang', 'Knight', 'Inferno Tower', 'Rocket', 'Ice Spirit', 'The Log'),
    ),
    (
        'pekka-bridge', 'P.E.K.K.A', 'پکا، اسپم پل', 'اسپم پل',
        'پکا و بتل رم',
        'پکا برای دفاع در برابر نیروهای سنگین است. بعد از دفاع، با بتل رم یا بندیت از پل فشار بیاور و برای دفاع هوایی الکترو ویزارد را نگه دار.',
        ('P.E.K.K.A', 'Battle Ram', 'Bandit', 'Royal Ghost', 'Electro Wizard', 'Magic Archer', 'Poison', 'Zap'),
    ),
    (
        'xbow-cycle', 'X-Bow', 'ایکس بو، ایکس‌بو', 'سیج',
        'ایکس‌بو و تسلا',
        'تسلا را برای دفاع آماده نگه دار و وقتی حریف کارت سنگینش را از چرخه خارج کرد، با ایکس‌بو نزدیک پل برج را هدف بگیر.',
        ('X-Bow', 'Tesla', 'Knight', 'Archers', 'Skeletons', 'Ice Spirit', 'Fireball', 'The Log'),
    ),
)


def seed_decks(apps, schema_editor):
    alias = schema_editor.connection.alias
    builds = apps.get_model('Dpages', 'GameBuild').objects.using(alias)
    pieces = apps.get_model('Dpages', 'BuildPiece').objects.using(alias)
    builds.filter(slug='hog-cycle', summary='').update(
        summary='با کارت‌های ارزان دفاع کن و سریع به هوگ رایدر برگرد. کنون برای کشاندن نیروها به وسط و ماسکتیر برای دفاع هوایی است.',
    )
    for slug, item, aliases, category, title, summary, names in DECKS:
        deck, created = builds.get_or_create(slug=slug, defaults={
            'item': item, 'aliases': aliases, 'category': category,
            'title': title, 'summary': summary, 'mode': 'deck', 'published': True,
        })
        if created:
            pieces.bulk_create([
                pieces.model(build=deck, position=position, name=name)
                for position, name in enumerate(names, 1)
            ])


class Migration(migrations.Migration):
    dependencies = [('Dpages', '0008_complete_codm_reference')]
    operations = [migrations.RunPython(seed_decks, migrations.RunPython.noop)]
