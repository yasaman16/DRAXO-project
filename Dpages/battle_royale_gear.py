from django.shortcuts import render
from django.utils.text import slugify


PUBG_SLOTS = {
    'optic': 'دوربین',
    'muzzle': 'قطعهٔ دهانه',
    'grip': 'دستگیره',
    'mag': 'خشاب',
    'stock': 'قنداق و متعلقات',
}
PUBG_PARTS = {
    'holo': ('Holographic Sight', 'نشانهٔ جایگزین رد دات برای فاصلهٔ نزدیک در بازی.'),
    'two': ('2x Scope', 'بزرگ‌نمایی سبک برای فاصلهٔ نزدیک تا متوسط.'),
    'four': ('4x Scope', 'بزرگ‌نمایی مناسب برای تک‌تیر در فاصلهٔ متوسط در بازی.'),
    'flash-ar': ('Flash Hider (AR)', 'درخشش دهانه را در بازی کمتر می‌کند.'),
    'flash-smg': ('Flash Hider (SMG)', 'شعله‌پوش مخصوص مسلسل سبک در بازی.'),
    'supp-smg': ('Suppressor (SMG)', 'صدای شلیک مسلسل سبک را در بازی کم می‌کند.'),
    'comp-sr': ('Compensator (Sniper)', 'گزینهٔ کنترل لگد برای دستهٔ تک‌تیرانداز در بازی.'),
    'half': ('Half Grip', 'برای کاهش لگد در شلیک‌های پیوسته در بازی.'),
    'light': ('Light Grip', 'برای بازیابی سریع‌تر نشانه میان تک‌تیرها در بازی.'),
    'thumb': ('Thumb Grip', 'به باز شدن سریع‌تر دوربین در بازی کمک می‌کند.'),
    'laser': ('Laser Sight', 'برای بهبود دقت شلیک بدون باز کردن دوربین در بازی.'),
    'capacity': ('Extended Mag', 'خشاب هم‌ردهٔ سلاح با ظرفیت بیشتر.'),
    'quickdraw': ('QuickDraw Mag', 'خشاب هم‌ردهٔ سلاح برای تعویض سریع‌تر.'),
    'uzi-stock': ('Stock (Micro UZI)', 'قنداق اختصاصی میکرو یوزی در بازی.'),
    'duckbill': ('Duckbill', 'الگوی پراکندگی ساچمه را در بازی افقی‌تر می‌کند.'),
    'red': ('Red Dot Sight', 'دید باز برای درگیری نزدیک در بازی.'),
    'three': ('3x Scope', 'بزرگ‌نمایی سه‌برابر برای دید بهتر در فاصلهٔ متوسط در بازی.'),
    'six': ('6x Scope', 'بزرگ‌نمایی شش‌برابر برای دیدن هدف‌های دور در بازی.'),
    'eight': ('8x Scope', 'بزرگ‌نمایی هشت‌برابر برای سلاح‌های سازگار دوربرد.'),
    'comp-ar': ('Compensator (AR)', 'به کنترل لگد در بازی کمک می‌کند.'),
    'comp-smg': ('Compensator (SMG)', 'نسخهٔ مخصوص مسلسل‌های سبک برای کنترل لگد در بازی.'),
    'supp-ar': ('Suppressor (AR)', 'صدای شلیک در بازی را کم می‌کند.'),
    'supp-sr': ('Suppressor (Sniper)', 'گزینهٔ صداخفه‌کن برای سلاح‌های دوربرد سازگار.'),
    'vertical': ('Vertical Foregrip', 'برای کنترل لگد عمودی در بازی.'),
    'angled': ('Angled Foregrip', 'برای کنترل حرکت افقی نشانه در بازی.'),
    'extended': ('Extended QuickDraw Mag', 'نسخهٔ سازگار با کلاس سلاح ظرفیت خشاب را بیشتر و تعویض آن را سریع‌تر می‌کند.'),
    'tactical': ('Tactical Stock', 'قطعهٔ قنداق برای سلاح‌های سازگار.'),
    'cheek': ('Cheek Pad', 'قطعهٔ پایداری برای سلاح‌های دوربرد سازگار.'),
    'loops': ('Bullet Loops', 'به بارگذاری سریع‌تر در سلاح سازگار کمک می‌کند.'),
    'choke': ('Choke', 'پراکندگی ساچمه‌های شات‌گان را در بازی کمتر می‌کند.'),
}

# Each entry lists selected examples, grouped by the slots they occupy in the game.
PUBG_WEAPONS = (
    ('M416', 'ام چهارده شانزده ام فور شانزده', 'ar', 'optic:red,holo,two,three,four,six muzzle:comp-ar,flash-ar,supp-ar grip:vertical,angled,half,light,thumb,laser mag:extended,capacity,quickdraw stock:tactical'),
    ('AKM', 'ای کی ام کلاش', 'ar', 'optic:red,holo,two,three,four,six muzzle:comp-ar,flash-ar,supp-ar mag:extended,capacity,quickdraw'),
    ('SCAR-L', 'اسکار اسکار ال', 'ar', 'optic:red,holo,two,three,four,six muzzle:comp-ar,flash-ar,supp-ar grip:vertical,angled,half,thumb,laser mag:extended,capacity,quickdraw'),
    ('Beryl M762', 'بریل ام هفت شصت و دو', 'ar', 'optic:red,holo,three,four,six muzzle:comp-ar,flash-ar,supp-ar grip:vertical,angled,half,thumb mag:extended,capacity,quickdraw'),
    ('M16A4', 'ام شانزده', 'ar', 'optic:red,holo,three,four,six muzzle:comp-ar,flash-ar,supp-ar mag:extended,capacity,quickdraw stock:tactical'),
    ('UMP45', 'یو ام پی', 'smg', 'optic:red,holo,two,three muzzle:comp-smg,flash-smg,supp-smg grip:vertical,half,thumb,laser mag:extended,capacity,quickdraw'),
    ('Vector', 'وکتور', 'smg', 'optic:red,holo,two muzzle:comp-smg,flash-smg,supp-smg grip:vertical,half,laser mag:extended,capacity,quickdraw stock:tactical'),
    ('Micro UZI', 'یوزی میکرو اوزی', 'smg', 'optic:red,holo muzzle:comp-smg,flash-smg,supp-smg mag:extended,capacity,quickdraw stock:uzi-stock'),
    ('Mini14', 'مینی چهارده مینی ۱۴', 'dmr', 'optic:three,six,eight muzzle:supp-sr mag:extended'),
    ('SKS', 'اس کی اس', 'dmr', 'optic:three,six,eight muzzle:supp-sr grip:vertical mag:extended stock:cheek'),
    ('Kar98k', 'کار نود و هشت', 'sr', 'optic:six,eight muzzle:supp-sr stock:loops,cheek'),
    ('M24', 'ام بیست و چهار', 'sr', 'optic:six,eight muzzle:supp-sr mag:extended stock:cheek'),
    ('S686', 'دولول اس ۶۸۶', 'sg', 'muzzle:choke stock:loops'),
    ('AUG', 'آگ ای یو جی', 'ar', 'optic:red,holo,three,four,six muzzle:comp-ar,flash-ar,supp-ar grip:vertical,angled,half,thumb mag:extended,capacity,quickdraw'),
    ('QBZ', 'کیو بی زد', 'ar', 'optic:red,holo,three,four,six muzzle:comp-ar,flash-ar,supp-ar grip:vertical,angled,half mag:extended,capacity,quickdraw'),
    ('G36C', 'جی سی و شش', 'ar', 'optic:red,holo,three,four,six muzzle:comp-ar,flash-ar,supp-ar grip:vertical,angled,half mag:extended,capacity,quickdraw'),
    ('Groza', 'گروزا', 'ar', 'optic:red,holo,three,four,six muzzle:supp-ar mag:extended,capacity,quickdraw'),
    ('Mk47 Mutant', 'میوتانت موتانت', 'ar', 'optic:red,three,four,six muzzle:comp-ar,flash-ar,supp-ar grip:vertical,angled,light mag:extended,capacity,quickdraw stock:tactical'),
    ('PP-19 Bizon', 'بیزون بیسون', 'smg', 'optic:red,holo,two,three muzzle:comp-smg,flash-smg,supp-smg'),
    ('Thompson', 'تامپسون تامی گان', 'smg', 'optic:red,holo muzzle:supp-smg grip:vertical mag:extended,capacity,quickdraw'),
    ('SLR', 'اس ال آر', 'dmr', 'optic:three,four,six,eight muzzle:comp-sr,supp-sr mag:extended,capacity,quickdraw stock:cheek'),
    ('Mk14', 'ام کی چهارده', 'dmr', 'optic:red,three,four,six,eight muzzle:comp-sr,supp-sr mag:extended,capacity,quickdraw stock:cheek'),
    ('VSS', 'وی اس اس', 'dmr', 'mag:extended,capacity,quickdraw stock:cheek'),
    ('AWM', 'آوام ای دبلیو ام', 'sr', 'optic:four,six,eight muzzle:comp-sr,supp-sr mag:extended,capacity,quickdraw stock:cheek'),
    ('Win94', 'وین نود و چهار', 'sr', 'stock:loops'),
    ('S1897', 'اس ۱۸۹۷', 'sg', 'muzzle:choke,duckbill stock:loops'),
    ('S12K', 'اس دوازده کی', 'sg', 'optic:red,holo mag:extended,capacity,quickdraw'),
)

FIRE_SLOTS = {key: PUBG_SLOTS[key] for key in ('optic', 'muzzle', 'grip', 'mag', 'stock')}
FIRE_PARTS = {
    'scope': ('2x Scope', 'بزرگ‌نمایی سبک برای نبرد نزدیک تا متوسط در بازی.'),
    'scope-four': ('4x Scope', 'بزرگ‌نمایی بیشتر در سلاح‌هایی که دوربین قابل تعویض دارند.'),
    'muzzle': ('Muzzle', 'در نسخهٔ سازگار، برد مؤثر سلاح را در بازی بیشتر می‌کند.'),
    'silencer': ('Silencer', 'صدای شلیک در بازی را کم می‌کند.'),
    'grip': ('Foregrip', 'برای کنترل بهتر سلاح در بازی.'),
    'mag': ('Magazine', 'ظرفیت خشاب را در بازی بیشتر می‌کند.'),
    'stock': ('Stock', 'برای پایداری بهتر سلاح در بازی.'),
}
FIRE_WEAPONS = (
    ('SCAR', 'اسکار', 'ar', 'optic:scope,scope-four muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('M4A1', 'ام فور ام چهار', 'ar', 'optic:scope,scope-four muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('AK', 'ای کی کلاش', 'ar', 'optic:scope,scope-four muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('FAMAS', 'فاماس', 'ar', 'optic:scope,scope-four muzzle:muzzle,silencer grip:grip mag:mag'),
    ('MP40', 'ام پی چهل', 'smg', 'mag:mag'),
    ('UMP', 'یو ام پی', 'smg', 'optic:scope muzzle:muzzle,silencer grip:grip mag:mag'),
    ('MP5', 'ام پی پنج', 'smg', 'optic:scope muzzle:muzzle,silencer grip:grip mag:mag'),
    ('AWM', 'ای دبلیو ام آوام', 'sr', 'muzzle:silencer mag:mag'),
    ('M1014', 'ام ده چهارده', 'sg', ''),
    ('AN94', 'ای ان نود و چهار', 'ar', 'optic:scope,scope-four muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('XM8', 'ایکس ام هشت', 'ar', 'muzzle:muzzle,silencer mag:mag stock:stock'),
    ('AUG', 'آگ ای یو جی', 'ar', 'muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('Groza', 'گروزا', 'ar', 'optic:scope,scope-four muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('PARAFAL', 'پارافال', 'ar', 'optic:scope,scope-four muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('P90', 'پی نود', 'smg', 'optic:scope,scope-four mag:mag stock:stock'),
    ('Thompson', 'تامپسون', 'smg', 'mag:mag'),
    ('VSS', 'وی اس اس', 'smg', 'mag:mag'),
    ('SKS', 'اس کی اس', 'dmr', 'muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('SVD', 'اس وی دی دراگانوف', 'dmr', 'muzzle:muzzle,silencer grip:grip mag:mag stock:stock'),
    ('Kar98k', 'کار نود و هشت', 'sr', 'muzzle:muzzle,silencer'),
    ('M1887', 'ام ۱۸۸۷', 'sg', ''),
)

CATEGORIES = {
    'ar': 'تفنگ تهاجمی', 'smg': 'مسلسل سبک', 'dmr': 'تفنگ نیمه‌خودکار دوربرد',
    'sr': 'تک‌تیرانداز', 'sg': 'شات‌گان',
}
GUIDES = {
    'pubg-attachments': {
        'weapons': PUBG_WEAPONS, 'slots': PUBG_SLOTS, 'parts': PUBG_PARTS,
        'equipment': (
            ('Helmet / Vest', 'سطح و دوام باقی‌ماندهٔ کلاه و جلیقه را در کوله مقایسه کن.'),
            ('Backpack', 'با ارتقای کوله برای مهمات، آیتم درمانی و نارنجک جا باز کن.'),
            ('First Aid Kit / Boost', 'برای بازیابی در پناه از بستهٔ کمک‌های اولیه و آیتم‌های بوست استفاده کن.'),
            ('Smoke Grenade', 'برای پوشاندن دید حریف هنگام جابه‌جایی یا احیای هم‌تیمی در بازی.'),
        ),
        'source': 'https://www.pubgmobile.com/en-US/', 'source_label': 'وب‌سایت رسمی PUBG MOBILE',
        'check': 'سازگاری این نمونه‌ها را در Training Grounds پابجی موبایل و برای حالت بازی انتخابی‌ات بررسی کن.',
    },
    'free-fire-attachments': {
        'weapons': FIRE_WEAPONS, 'slots': FIRE_SLOTS, 'parts': FIRE_PARTS,
        'equipment': (
            ('Gloo Wall', 'پوشش فوری برای قطع دید حریف و خریدن زمان برای جابه‌جایی در بازی.'),
            ('Helmet / Vest', 'سطح زره و مقدار دوام باقی‌مانده را پیش از درگیری بررسی کن.'),
            ('Repair Kit', 'برای ترمیم زره آسیب‌دیده در حالت‌هایی که این آیتم در دسترس است.'),
            ('Med Kit / Inhaler', 'مدکیت برای بازیابی در پناه؛ اینهیلر برای بازیابی سلامت و انرژی هنگام حرکت.'),
        ),
        'slot_hint': 'برای دهانه، دستگیره، خشاب و قنداق، سطح قطعه را در کوله بررسی کن. دوربین‌ها با بزرگ‌نمایی مشخص می‌شوند.',
        'source': 'https://ff.garena.com/en/weapons/', 'source_label': 'فهرست رسمی سلاح‌های Garena',
        'check': 'سطح قطعه و جایگاه‌های نصب را برای مدل سلاح و حالت انتخابی در تمرین فری فایر بررسی کن.',
    },
}


def gear_directory(request, tool, config):
    guide = GUIDES[tool]
    query = request.GET.get('q', '').strip()[:100]
    category = request.GET.get('category', '')
    weapons = [
        {
            'name': name, 'aliases': aliases, 'slug': slugify(name), 'category': kind,
            'category_label': CATEGORIES[kind], 'gear': gear,
        }
        for name, aliases, kind, gear in guide['weapons']
    ]
    categories = {
        kind: label for kind, label in CATEGORIES.items() if any(item['category'] == kind for item in weapons)
    }
    groups = {
        label: [item for item in weapons if item['category'] == kind]
        for kind, label in categories.items()
    }
    if category not in categories:
        category = ''
    matches = [
        item for item in weapons if (not category or item['category'] == category)
        and query.casefold() in f"{item['name']} {item['aliases']}".casefold()
    ]
    selected = next(
        (item for item in matches if item['slug'] == request.GET.get('weapon')), next(iter(matches), None)
    )
    slots = []
    if selected:
        for token in selected['gear'].split():
            slot, keys = token.split(':')
            slots.append((guide['slots'][slot], [guide['parts'][key] for key in keys.split(',')]))
    return render(request, 'Dpages/gear_directory.html', {
        'tool': tool, 'config': config, 'guide': guide, 'categories': categories,
        'category': category, 'query': query, 'matches': matches, 'selected': selected, 'slots': slots,
        'groups': groups, 'weapon_count': len(weapons),
        'selected_category': categories[selected['category']] if selected else '',
        'part_count': sum(len(parts) for _, parts in slots),
    })
