from calendar import Calendar
from datetime import datetime
from zoneinfo import ZoneInfo

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.views.decorators.http import require_POST

from Dblog.categories import COD_CATEGORY_SLUG
from Dblog.models import Post
from Dstore.models import Category, Product
from Dstore.views import product_art

from .models import EventRegistration, GameEvent
from .season_data import SEASONS

GAMES = {
    'pubg-mobile': ('PUBG Mobile', 'یوسی، اسکین و پاس', 'pubg', ('pubg',)),
    'call-of-duty-mobile': ('Call of Duty: Mobile', 'سی‌پی، اسکین و پاس', 'cod', ('codm', 'call-of-duty')),
    'free-fire': ('Free Fire', 'دایموند، اسکین و پاس', 'fire', ('free-fire-mobile',)),
    'clash-royale': ('Clash Royale', 'جم، پاس رویال و آیتم‌های ویژه', 'clash', ('clash-royale-mobile',)),
}


CURRENCY_LABELS = ('یوسی پابجی · UC', 'سی\u200cپی کالاف دیوتی · CP', 'الماس فری فایر · Diamond', 'جم کلش رویال · Gems')


GAME_FAQS = {'pubg': [['یوسی (UC) چیست؟', 'ارز درون بازی پابجی موبایل است. جزئیات هر بسته و شرایط تحویل در صفحه محصول نوشته می\u200cشود.'], ['شناسه بازیکن پابجی را از کجا پیدا کنم؟', 'در صفحه پروفایل بازی، شناسه عددی بازیکن را پیدا و پیش از ثبت سفارش دوباره بررسی کن.'], ['نسخه و منطقه بازی مهم است؟', 'بله، شرایط شارژ می\u200cتواند به نسخه و منطقه حساب وابسته باشد. پیش از پرداخت توضیحات همان بسته را بررسی کن.']], 'cod': [['سی\u200cپی (CP) چیست؟', 'ارز پولی کالاف دیوتی موبایل است. مقدار بسته و شرایط تحویل در صفحه محصول مشخص می\u200cشود.'], ['برای شارژ سی\u200cپی کدام شناسه لازم است؟', 'شناسه\u200cای را وارد کن که روش تحویل همان بسته مشخص کرده است. رمز یا کد ورود لازم نیست.'], ['بتل\u200cپس و سی\u200cپی چه فرقی دارند؟', 'سی\u200cپی ارز بازی است و بتل\u200cپس مسیر پاداش\u200cهای یک فصل است. توضیحات محصول مشخص می\u200cکند دقیقاً چه چیزی تحویل می\u200cگیری.']], 'fire': [['دایموند چیست؟', 'دایموند ارز فری فایر است و در بازی برای آیتم\u200cها و برخی پیشنهادها استفاده می\u200cشود.'], ['برای شارژ فری فایر چه شناسه\u200cای لازم است؟', 'شناسه بازیکن را از پروفایل بازی پیدا کن. روش تحویل و منطقه سازگار را در توضیح بسته بررسی کن.'], ['پاداش رویداد همراه همه بسته\u200cهاست؟', 'پاداش به شرایط رویداد و بسته بستگی دارد. تنها محتوایی که در توضیح بسته تأیید شده جزو سفارش است.']], 'clash': [['جم و پاس رویال چه فرقی دارند؟', 'جم ارز بازی است و پاس رویال به مسیر پاداش\u200cهای فصل مربوط می\u200cشود.'], ['Player Tag را کجا ببینم؟', 'برچسب بازیکن در پروفایل داخل بازی نمایش داده می\u200cشود و معمولاً با # شروع می\u200cشود.'], ['آیا هر پاس قابل هدیه است؟', 'شرایط هدیه و فعال\u200cسازی به محصول و حساب مقصد بستگی دارد. فقط روش تأییدشده در توضیحات محصول را دنبال کن.']]}

GAME_FAQS['cod'] = [['فصل ۱۰ چه زمانی شروع شد؟', 'فصل دهم در ۱۱ نوامبر ۲۰۲۶ ساعت ۴ عصر به وقت اقیانوس آرام آغاز شد. این زمان برابر با ۳:۳۰ بامداد پنجشنبه ۲۱ آبان ۱۴۰۵ در تهران است.'], ['نام فصل ۱۰ چیست؟', 'نام رسمی آن 7th Anniversary است. اضافه\u200cشدن وردانسک به بتل رویال و DMZ: Recon از تغییرات اصلی آن است.'], ['فصل بعد چه زمانی شروع می\u200cشود؟', 'تاریخ دقیق را در اطلاعیه رسمی فصل بعد یا شمارش معکوس داخل بازی بررسی کن. زمان شروع فصل ۱۰ به\u200cتنهایی تاریخ فصل بعد را تعیین نمی\u200cکند.'], ['هر فصل چند روز طول می\u200cکشد؟', 'مدت فصل\u200cها ثابت نیست. برای برنامه\u200cریزی، زمان باقی\u200cمانده همان فصل را در صفحه بتل\u200cپس بازی بررسی کن.'], ['ریست روزانه و کلن وارز را از کجا ببینم؟', 'زمان باقی\u200cمانده هر کدام را در صفحه مأموریت\u200cهای روزانه یا Clan Wars داخل بازی بررسی کن. زمان شروع فصل با ریست این بخش\u200cها یکی نیست.'], ['با پایان فصل چه اتفاقی برای بتل\u200cپس می\u200cافتد؟', 'برای پاداش\u200cهایی که باز کرده\u200cای، قبل از پایان مهلت وضعیت دریافت را در صفحه بتل\u200cپس بررسی کن. فصل بعد مسیر پیشرفت خودش را دارد.'], ['وردانسک در کدام حالت\u200cها در دسترس است؟', 'اکتیویژن ورود وردانسک را هم برای Battle Royale و هم برای DMZ: Recon اعلام کرد. فهرست حالت\u200cهای قابل انتخاب را در منوی بازی ببین.']] + GAME_FAQS['cod']

GAME_FAQS['pubg'] += [
    (
        'بستهٔ یوسی با رویال پس چه فرقی دارد؟',
        'یوسی ارز بازی است. رویال پس مسیر مأموریت‌ها و پاداش‌هاست. توضیح بسته را بخوان تا ببینی سفارش شامل یوسی، فعال‌سازی پاس یا آیتم مشخصی است.',
    ),
    (
        'مهلت ایونت‌های پابجی را از کجا ببینم؟',
        'در تقویم این صفحه می‌توانی تاریخ اطلاعیه‌ها را ببینی. برای مهلت شرکت یا دریافت جایزه، زمان درج‌شده در صفحهٔ همان ایونت داخل بازی را بررسی کن.',
    ),
    (
        'قبل از پایان رویال پس چه چیزی را بررسی کنم؟',
        'صفحهٔ رویال پس را باز کن و وضعیت مأموریت‌ها و جایزه‌های بازشده را بررسی کن. مهلت دریافت پاداش در همان صفحه نمایش داده می‌شود.',
    ),
    (
        'برای خرید یوسی باید رمز حساب پابجی را وارد کنم؟',
        'برای بسته‌ای که با شناسهٔ بازیکن تحویل می‌شود، همان شناسهٔ عددی کافی است. رمز حساب یا کد تأیید را در اختیار کسی قرار نده.',
    ),
]

GAME_FAQS['fire'] += [
    ['رویدادهای فعال فری فایر را کجا ببینم؟', 'بخش رویدادها در لابی بازی، مأموریت‌ها و زمان باقی‌ماندهٔ هر رویداد را نشان می‌دهد. شرایط دریافت جایزه را در همان صفحه بررسی کن.'],
    ['بویا پس چه فرقی با بستهٔ دایموند دارد؟', 'بویا پس مسیر پاداش‌های فصل است. بستهٔ دایموند به موجودی ارز داخل بازی اضافه می‌کند. محتوای هر محصول را پیش از سفارش بررسی کن.'],
    ['قبل از ثبت سفارش چه اطلاعاتی را بررسی کنم؟', 'شناسهٔ بازیکن و منطقهٔ حساب مقصد را با شرایط بسته تطبیق بده. رمز حساب یا کد ورودت را به کسی نده.'],
]

GAME_HEADLINES = {'clash': ['نبرد استراتژیک', 'در میدان کلش رویال']}


def game_entries():
    return [
        {'slug': slug, 'name': name, 'services': services, 'style': style}
        for slug, (name, services, style, aliases) in GAMES.items()
    ]


def current_month_context():
    today = timezone.localdate()
    month_weeks = [
        [day or '' for day in week]
        for week in Calendar(firstweekday=5).monthdayscalendar(today.year, today.month)
    ]
    return {
        'current_month': date_format(today, 'F Y'),
        'month_weeks': month_weeks,
        'today_number': today.day,
    }


def home_view(request):
    games = game_entries()
    currency_labels = CURRENCY_LABELS
    games_by_category = {
        category_slug: slug
        for slug, (_, _, _, aliases) in GAMES.items()
        for category_slug in (slug, *aliases)
    }
    products = Product.objects.filter(
        is_active=True, product_type='currency', category__slug__in=games_by_category,
    ).select_related('category')
    featured = {}
    for product in products:
        featured.setdefault(games_by_category[product.category.slug], product)
        if len(featured) == len(games):
            break

    query = request.GET.get('q', '').strip()[:100]
    currencies = []
    for game, label in zip(games, currency_labels, strict=True):
        product = featured.get(game['slug'])
        search_text = f"{label} {game['name']} {game['services']} {product.title if product else ''}"
        if query.casefold() not in search_text.casefold():
            continue
        url = reverse('Dstore:category_detail', args=[product.category.slug]) if product else reverse(
            'Dpages:game_detail', args=[game['slug']],
        )
        currencies.append({'label': label, 'style': game['style'], 'product': product, 'url': url})

    shop_names = ('پابجی موبایل', 'کالاف دیوتی', 'فری فایر', 'کلش رویال')
    catalog = {
        game['slug']: {**game, 'shop_name': name, 'label': label, 'season': SEASONS[game['style']], 'packs': []}
        for game, name, label in zip(games, shop_names, currency_labels, strict=True)
    }
    catalog['clash-of-clans'] = {
        'slug': 'clash-of-clans', 'shop_name': 'کلش آف کلنز', 'label': 'جم کلش آف کلنز',
        'services': 'جم، گلد پس و پوستهٔ قهرمان‌ها', 'style': 'clans', 'packs': [],
    }
    games_by_category.update({'clash-of-clans': 'clash-of-clans', 'coc': 'clash-of-clans'})
    categories = Category.objects.filter(slug__in=games_by_category).annotate(
        active_count=Count('products', filter=Q(products__is_active=True)),
    ).order_by('slug')
    for category in categories:
        entry = catalog[games_by_category[category.slug]]
        entry['count'] = entry.get('count', 0) + category.active_count
    for product in Product.objects.filter(
        is_active=True, product_type__in=('currency', 'battle_pass'),
        category__slug__in=games_by_category,
    ).select_related('category').order_by('price', 'pk'):
        catalog[games_by_category[product.category.slug]]['packs'].append(product)

    selected_game = catalog.get(request.GET.get('game'))
    if selected_game is None:
        selected_game = next((entry for entry in catalog.values() if entry['packs']), catalog['pubg-mobile'])
    packs = selected_game['packs']
    selected_pack = next(
        (pack for pack in packs if str(pack.pk) == request.GET.get('pack')),
        packs[0] if packs else None,
    )

    for pack in packs:
        fallback_art = 'Dpages/art/market-pass.webp' if pack.product_type == 'battle_pass' else (
            'Dstore/art/clans-gems-1.webp' if selected_game['style'] == 'clans' else
            f"Dpages/art/currency-{selected_game['style']}.webp"
        )
        pack.home_art = (product_art(pack) or fallback_art) if not pack.image else None

    pass_entry, featured_pass = next(
        ((entry, pack) for entry in reversed(tuple(catalog.values())) for pack in entry['packs']
         if pack.product_type == 'battle_pass'),
        (None, None),
    )
    return render(request, 'Dpages/home.html', {
        'games': games,
        'currencies': currencies,
        'currency_query': query,
        'posts': Post.objects.filter(is_published=True)[:5],
        'home_catalog': catalog.values(),
        'season_catalog': [catalog[game['slug']] for game in games],
        'pass_entry': pass_entry,
        'featured_pass': featured_pass,
        'selected_game': selected_game,
        'selected_pack': selected_pack,
        'gift_cards': Product.objects.filter(is_active=True, product_type='gift_card').select_related('category')[:6],
    })


def game_calendar_view(request):
    return render(request, 'Dpages/game_calendar.html', {'games': game_entries()})


def game_events_view(request, game_slug=None):
    games = game_entries()
    game = next((entry for entry in games if entry['slug'] == game_slug), None)
    if game_slug and game is None:
        raise Http404

    events = GameEvent.objects.filter(published=True, game_slug__in=GAMES)
    if game:
        events = events.filter(game_slug=game_slug)
    events = list(events.annotate(participants=Count('registrations')))
    joined = set()
    if request.user.is_authenticated:
        joined = set(EventRegistration.objects.filter(
            user=request.user, event__in=events,
        ).values_list('event_id', flat=True))
    now = timezone.now()
    for event in events:
        event.remaining_seats = max(0, event.capacity - event.participants)
        event.game_name = GAMES[event.game_slug][0]
        event.joined = event.pk in joined
        event.can_join = (
            event.registration_opens <= now < event.registration_closes
            and event.remaining_seats > 0
        )
        if event.ends_at <= now:
            event.status = 'پایان‌یافته'
        elif event.starts_at <= now:
            event.status = 'در حال برگزاری'
        elif event.can_join:
            event.status = 'ثبت‌نام باز'
        elif event.participants >= event.capacity:
            event.status = 'ظرفیت تکمیل'
        elif event.registration_closes <= now:
            event.status = 'ثبت‌نام بسته'
        else:
            event.status = 'به‌زودی'
    featured = next((event for event in events if event.can_join), None)
    if featured is None:
        featured = next((event for event in events if event.ends_at > now), None)
    with timezone.override(ZoneInfo('Asia/Tehran')):
        return render(request, 'Dpages/game_events.html', {
            'game': game, 'games': games, 'events': events, 'featured': featured,
            'next_event': next((event for event in events if event.starts_at > now), None),
            'hero_slug': featured.game_slug if featured else game_slug or 'pubg-mobile',
        })


@require_POST
@login_required
@transaction.atomic
def join_event(request, game_slug, event_id):
    events = GameEvent.objects.filter(pk=event_id, game_slug=game_slug, published=True)
    # Acquire the database write lock before counting registrations, including on SQLite.
    if not events.update(capacity=F('capacity')):
        raise Http404
    event = get_object_or_404(events)
    registrations = event.registrations
    now = timezone.now()
    if registrations.filter(user=request.user).exists():
        messages.info(request, 'قبلاً در این رویداد ثبت‌نام کرده‌ای.')
    elif not event.registration_opens <= now < event.registration_closes:
        messages.error(request, 'مهلت ثبت‌نام این رویداد باز نیست.')
    elif registrations.count() >= event.capacity:
        messages.error(request, 'ظرفیت این رویداد تکمیل شده است.')
    else:
        registrations.create(user=request.user)
        messages.success(request, 'ثبت‌نامت در رویداد انجام شد.')
    return redirect(reverse('Dpages:game_events', args=[game_slug]) + f'#event-{event.pk}')


def game_detail_view(request, game_slug):
    game = next((game for game in game_entries() if game['slug'] == game_slug), None)
    if game is None:
        raise Http404

    aliases = GAMES[game_slug][3]
    categories = Category.objects.filter(slug__in=(game_slug, *aliases)).in_bulk(field_name='slug')
    category = next((categories[slug] for slug in (game_slug, *aliases) if slug in categories), None)
    products = Product.objects.filter(
        is_active=True, category__in=categories.values(),
    ).select_related('category')[:12]
    if game['style'] == 'fire':
        for product in products:
            product.hub_art = product_art(product)
            product.hub_price = f'{product.price:,}'
    posts = []
    if game_slug != COD_CATEGORY_SLUG:
        posts = Post.objects.filter(is_published=True, category__slug__in=(game_slug, *aliases))[:6]

    tehran = ZoneInfo('Asia/Tehran')
    today = timezone.localdate(timezone=tehran)
    first_month = datetime(today.year, today.month, 1, tzinfo=tehran)
    end_year, end_month = divmod(today.month + 1, 12)
    first_excluded_month = datetime(today.year + end_year, end_month + 1, 1, tzinfo=tehran)
    calendar_events = GameEvent.objects.filter(
        game_slug=game_slug, published=True, ends_at__gt=first_month,
        starts_at__lt=first_excluded_month,
    )

    countdown_event = None
    if game['style'] in ('pubg', 'fire'):
        countdown_event = GameEvent.objects.filter(
            game_slug=game_slug, published=True, ends_at__gt=timezone.now(),
        ).first()

    return render(request, 'Dpages/game_detail.html', {
        'game': game,
        'season': SEASONS[game['style']],
        'category': category,
        'products': products,
        'posts': posts,
        'calendar_events': calendar_events,
        'countdown_event': countdown_event,
        **current_month_context(),
        'faqs': GAME_FAQS[game['style']],
        'game_headline': GAME_HEADLINES.get(game['style']),
    })
