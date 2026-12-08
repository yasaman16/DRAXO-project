from django.db import migrations


# Initial prices in toman from the individual listings and variants in the
# Gamogift catalog. Existing DRAXO products retain their local prices.
SKINS = (
    ('amber-half-time-champion', 'قهرمان کهربایی بین دو نیمه', 2410000),
    ('awakened-king', 'پادشاه هوشیار', 2410000),
    ('behemoth-duke', 'دوک بهیموث', 2410000),
    ('berserker-king', 'شاه برزرکر', 2410000),
    ('blizzard-queen', 'ملکه کولاک', 2410000),
    ('champion-146557', 'قهرمان افسانه ای', 2410000),
    ('champion-148170', 'fury queen', 2410000),
    ('champion-148171', 'armored prince', 2410000),
    ('champion-queen', 'ملکه قهرمان', 2409900),
    ('champion-warden', 'نگهبان قهرمان', 2409900),
    ('clash-a-rama-queen', 'Clash-A-Rama ملکه', 2409900),
    ('cody-rhodes', 'کودی رودز', 2410000),
    ('dark-ages-champion', 'قهرمان دوران تاریک', 2410000),
    ('dark-ages-queen', 'ملکه دوران تاریک', 2409900),
    ('duke-kane', 'دوک کین', 2410000),
    ('elven-archer', 'کماندار الفی', 2410000),
    ('eternal-warden', 'نگهبان ابدی', 2410000),
    ('fire-queen', 'ملکه آتش', 2409900),
    ('future-champion', 'قهرمان آینده', 2410000),
    ('future-queen', 'ملکه آینده', 2409900),
    ('ghost-warden', 'نگهبان شبح', 2409900),
    ('goblin-champion', 'قهرمان گابلین', 2410000),
    ('goblin-warden', 'نگهبان گابلین', 2409900),
    ('grand-mage', 'ساحر بزرگ', 2410000),
    ('hades-champion', 'قهرمان هاداس', 2410000),
    ('heart-hunter-queen', 'ملکه شکارچی قلب', 2409900),
    ('hydra-duke', 'دوک هایدرا', 2410000),
    ('iyo-sky-champion', 'قهرمان اسکای', 2410000),
    ('jetpack-warden', 'نگهبان جت پک', 2409900),
    ('jingle-prince', 'شاهزاده جینگل', 2410000),
    ('jolly-champion', 'قهرمان شاد', 2409900),
    ('justice-queen', 'ملکه عدالت', 2409900),
    ('king-111228', 'شاه شطرنج', 2409900),
    ('king-111229', 'شاه شبح', 2409900),
    ('king-113988', 'پادشاه ربات', 2410000),
    ('king-119078', 'کینگ آتش', 2409900),
    ('king-127167', 'ژنرال مینیون', 2409900),
    ('king-137256', 'پلیس مینیون', 2409900),
    ('king-137257', 'قصاب بربر', 2409900),
    ('king-141596', 'Clash-A-Rama King', 2409900),
    ('king-146553', 'پادشاه افسانه ای', 2410000),
    ('king-19688', 'پادشاه تابستان', 2409900),
    ('king-19689', 'پادشاه جادویی', 2409900),
    ('king-19690', 'پادشاه جنگجو', 2409900),
    ('king-19691', 'پادشاه ضرب آهنگ', 2409900),
    ('king-19692', 'پادشاه قهرمان', 2409900),
    ('king-19693', 'پادشاه یخی', 2409900),
    ('king-19694', 'شاه قمری', 2409900),
    ('king-90148', 'پادشاه نقاش', 2409900),
    ('king-90149', 'پادشاه آینده', 2409900),
    ('magic-champion', 'قهرمان جادویی', 2409900),
    ('magic-queen', 'ملکه جادویی', 2409900),
    ('magic-warden', 'نگهبان جادویی', 2409900),
    ('medusa-queen', 'ملکه مدوسا', 2410000),
    ('midas-prince', 'شاهزاده میداس', 2410000),
    ('nasty-prince', 'شاهزاده بدجنس', 2410000),
    ('nightmare-prince', 'شاهزاده کابوس', 2410000),
    ('p-e-q-q-a-queen', 'ملکه P.E.Q.Q.A', 2409900),
    ('painter-champion', 'قهرمان نقاش', 2410000),
    ('painter-queen', 'ملکه نقاش', 2409900),
    ('painter-warden', 'نگهبان نقاش', 2409900),
    ('pixel-champion', 'قهرمان پیکسلی', 2409900),
    ('pixel-queen', 'ملکه پیکسلی', 2409900),
    ('pixel-warden', 'نگهبان پیکسلی', 2410000),
    ('poseidon-warden', 'نگهبان پوسایدن', 2410000),
    ('primal-champion', 'قهرمان نخستین', 2409900),
    ('prince-of-nightmares', 'شاهزاده کابوس ها', 2505900),
    ('queen-fatale', 'ملکه مرگبار', 2409900),
    ('savage-king', 'شاه وحشی', 2410000),
    ('shadow-warden', 'نگهبان سایه', 2409900),
    ('snake-champion', 'قهرمان مار', 2409900),
    ('snake-prince', 'شاهزاده مار', 2409900),
    ('sniper-champion', 'قهرمان تک تیرانداز', 2409900),
    ('spider-warden', 'نگهبان عنکبوتی', 2410000),
    ('terror-champion', 'قهرمان وحشت', 2410000),
    ('titan-champion', 'قهرمان تایتان', 2410000),
    ('titan-duke', 'دوک تایتان', 2410000),
    ('titan-king', 'شاه تایتان', 2410000),
    ('titan-prince', 'شاهزاده تایتان', 2410000),
    ('titan-queen', 'ملکه تایتان', 2410000),
    ('undertaker-warden', 'نگهبان آندرتیکر', 2410000),
    ('warden-146555', 'نگهبان افسانه ای', 2410000),
    ('warrior-queen', 'ملکه مبارز', 2409900),
    ('wolf-king', 'شاه گرگ', 2410000),
)


def seed_clans_skins(apps, schema_editor):
    database = schema_editor.connection.alias
    categories = apps.get_model('Dstore', 'Category').objects.using(database)
    products = apps.get_model('Dstore', 'Product').objects.using(database)
    category = categories.get(slug='clash-of-clans')
    for slug, title, price in SKINS:
        products.get_or_create(slug=f'clans-skin-{slug}', defaults={
            'category': category, 'title': title, 'product_type': 'skin', 'price': price,
        })


class Migration(migrations.Migration):
    dependencies = [('Dstore', '0006_seed_clash_of_clans_catalog')]
    operations = [migrations.RunPython(seed_clans_skins, migrations.RunPython.noop)]
