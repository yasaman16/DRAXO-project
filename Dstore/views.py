from django.db.models import Q, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .clans_catalog import (
    CLANS_CHEST_ART, CLANS_FEATURED_SKINS, CLANS_FILTERS, CLANS_GEMS, CLANS_HEROES, CLANS_OFFERS,
    CLANS_OPTIONS, CLANS_PRODUCT_TYPES, CLANS_SKINS, CLANS_SLUGS, clans_gem_preview,
)
from .cod_catalog import COD_SLUGS, CP_ART, OFFER_ART, cod_reference_catalog
from .fire_catalog import FIRE_PREVIEWS, FIRE_SECTIONS, FIRE_SLUGS, diamond_art
from .models import Category, Product
from .pubg_catalog import PUBG_COIN_ART, PUBG_LABEL, PUBG_PACKS, PUBG_SLUGS, PUBG_UNAVAILABLE_PACKS, pubg_preview
from .royale_catalog import ROYALE_ART, ROYALE_CATALOGUE, ROYALE_FILTERS, ROYALE_OPTIONS, ROYALE_SLUGS


GAMES = {
    'call-of-duty-mobile': ('کالاف دیوتی موبایل', 'cod', ('codm', 'call-of-duty')),
    'pubg-mobile': ('پابجی موبایل', 'pubg', ('pubg',)),
    'free-fire': ('فری فایر', 'fire', ('free-fire-mobile',)),
    'clash-royale': ('کلش رویال', 'clash', ('clash-royale-mobile',)),
    'clash-of-clans': ('کلش آف کلنز', 'clans', ('coc',)),
}


def pubg_preview_view(request, amount):
    if amount not in (*PUBG_PACKS, *PUBG_UNAVAILABLE_PACKS):
        raise Http404
    product = Product.objects.filter(
        slug=f'pubg-uc-{amount}', category__slug__in=PUBG_SLUGS,
        is_active=True, product_type='currency',
    ).first()
    if product:
        return redirect('Dstore:product_detail', product.slug)
    preview = pubg_preview(amount)
    return render_pubg_detail(request, preview['title'], preview['art'], unavailable=preview['unavailable'])

def royale_preview_view(request, slug):
    preview = ROYALE_CATALOGUE.get(slug) or ROYALE_OPTIONS.get(slug)
    if preview is None:
        raise Http404
    product = Product.objects.filter(
        slug=slug, category__slug__in=ROYALE_SLUGS,
        is_active=True, product_type__in=PRODUCT_SECTIONS,
    ).first()
    if product:
        return redirect('Dstore:product_detail', product.slug)
    return render_royale_detail(request, slug, preview)

PRODUCT_SECTIONS = {
    'currency': 'ارز بازی',
    'battle_pass': 'بتل‌پس و پاس',
    'special_offer': 'پیشنهادهای ویژه',
}
COD_PACKS = {
    'standard': ('سی‌پی معمولی', (80, 160, 240, 320, 420, 500, 580, 880, 960, 2400, 5000, 10800)),
    'slow': ('سی‌پی زمان‌بر', (420, 880, 2400, 5000, 10800, 21600)),
    'double': ('سی‌پی دوبرابر', (80, 400, 800, 2000, 4000, 8000)),
}
OPERATOR_COUNT = 4
COD_OFFERS = {
    'rebate-upgrade-card': ('ریبیت آپگرید کارت', 'Rebate Upgrade Card'),
    'vault': ('آفر والت', 'Vault'),
    'limited-time-offer': ('آفر زمان محدود', 'Limited Time Offer'),
    'bonus-deals': ('آفر بونوس دیلز', 'Bonus Deals'),
    'chain-offer': ('آفر زنجیره‌ای', 'Chain Offer'),
    'supply-pass': ('ساپلای پس', 'Supply Pass'),
    'special-airdrop': ('آفر ایردراپ ویژه', 'Special Airdrop'),
    'limited-time-premium': ('آفر ویژهٔ زمان محدود', 'Limited Time Offer'),
    'battle-pass': ('بتل‌پس کالاف دیوتی موبایل', 'Battle Pass'),
    'ground-forces': ('بتل‌پس گرند فورس', 'Ground Forces'),
    'starter-pack': ('استارتر پک کالاف دیوتی', 'Starter Pack'),
}


def operator_art(number):
    return f'Dstore/art/operator-{number}.webp'


def pack_preview(group, amount):
    label, amounts = COD_PACKS[group]
    size = f'{amount:,}'
    if group == 'double':
        size = f'{size} + {size}'
    return {
        'group': group, 'amount': amount, 'title': f'{size} سی‌پی',
        'label': label, 'art': f'Dstore/art/cp-{group}-{amount}.webp',
    }


def offer_preview(slug):
    title, label = COD_OFFERS[slug]
    return {'slug': slug, 'title': title, 'label': label, 'art': f'Dstore/art/{slug}.webp'}


def product_art(product):
    if product.category.slug in FIRE_SLUGS:
        preview = FIRE_PREVIEWS.get(product.slug)
        return preview['art'] if preview else diamond_art(0)
    if product.category.slug in PUBG_SLUGS and not product.image:
        return next((
            pubg_preview(amount)['art'] for amount in (*PUBG_PACKS, *PUBG_UNAVAILABLE_PACKS)
            if product.slug == f'pubg-uc-{amount}'
        ), PUBG_COIN_ART)
    if product.category.slug in ROYALE_SLUGS and not product.image:
        preview = ROYALE_CATALOGUE.get(product.slug) or ROYALE_OPTIONS.get(product.slug)
        return preview['art'] if preview else ROYALE_ART
    if product.category.slug not in COD_SLUGS or product.image:
        return None
    entry = cod_reference_catalog().get(product.slug)
    if entry:
        return entry['art']
    if product.slug in COD_OFFERS:
        return offer_preview(product.slug)['art']
    for group, (_, amounts) in COD_PACKS.items():
        for amount in amounts:
            if product.slug == f'cp-{group}-{amount}':
                return pack_preview(group, amount)['art']
    return operator_art((product.pk - 1) % OPERATOR_COUNT + 1)


def public_product_types():
    return (
        Q(product_type__in=PRODUCT_SECTIONS)
        | Q(category__slug__in=FIRE_SLUGS, product_type='gift_card')
        | Q(category__slug__in=CLANS_SLUGS, product_type='skin')
    )


def product_detail_view(request, product_slug):
    skin_slug = product_slug.removeprefix('clans-skin-')
    if product_slug.startswith('clans-skin-') and skin_slug in CLANS_SKINS and Product.objects.filter(
        slug=product_slug, category__slug__in=CLANS_SLUGS, is_active=True, product_type='skin',
    ).exists():
        return redirect('Dstore:clans_skin', skin_slug)
    product = get_object_or_404(
        Product.objects.select_related('category'),
        public_product_types(),
        slug=product_slug, is_active=True,
    )
    if product.category.slug in COD_SLUGS:
        return render_cod_detail(
            request, product.title, product_art(product), product=product,
            currency=product.product_type == 'currency',
        )
    if product.category.slug in PUBG_SLUGS and product.product_type == 'currency':
        return render_pubg_detail(request, product.title, product_art(product), product=product)
    if product.category.slug in FIRE_SLUGS:
        return render_fire_detail(request, FIRE_PREVIEWS.get(product.slug), product=product)
    if product.category.slug in ROYALE_SLUGS:
        preview = ROYALE_CATALOGUE.get(product.slug) or ROYALE_OPTIONS.get(product.slug, {})
        return render_royale_detail(request, product.slug, preview, product=product)
    if product.category.slug in CLANS_SLUGS:
        preview = clans_catalogue().get(product.slug) or CLANS_OPTIONS.get(product.slug, {})
        return render_clans_detail(request, product.slug, preview, product=product)
    return render(request, 'Dstore/product_detail.html', {
        'product': product,
        'catalog_art': product_art(product),
        'pubg_products': product.category.slug in PUBG_SLUGS,
        'category_slug': product.category.slug,
    })


def fire_preview_view(request, slug):
    preview = FIRE_PREVIEWS.get(slug)
    if preview is None:
        raise Http404
    if Product.objects.filter(
        slug=slug, is_active=True, category__slug__in=FIRE_SLUGS,
        product_type__in=(*PRODUCT_SECTIONS, 'gift_card'),
    ).exists():
        return redirect('Dstore:product_detail', slug)
    return render_fire_detail(request, preview)


def render_fire_detail(request, preview, *, product=None):
    title = product.title if product else preview['title']
    return render(request, 'Dstore/fire_detail.html', {
        'package_title': title.translate(COD_DIGITS),
        'product': product,
        'catalog_art': preview['art'] if preview else diamond_art(0),
        'gift_code': product.product_type == 'gift_card' if product else preview['filter'] == 'gift-codes',
        'cart_count': cart_item_count(request.user),
    })


def render_royale_detail(request, slug, preview, *, product=None):
    return render_supercell_detail(
        request, slug, preview, ROYALE_SLUGS, ('special_offer',), product=product,
        template='Dstore/royale_detail.html', store_base='Dstore/_royale_base.html',
        store_class='royale-store', royale_order=True, game_name='کلش رویال',
        products_anchor='royale-products', default_art=ROYALE_ART,
    )


def render_clans_detail(request, slug, preview, *, product=None):
    return render_supercell_detail(
        request, slug, preview, CLANS_SLUGS, CLANS_PRODUCT_TYPES, product=product,
        template='Dstore/clans_detail.html', store_base='Dstore/_clans_base.html',
        store_class='clans-store', clans_order=True, game_name='کلش آف کلنز',
        products_anchor='shop-clans-gems', default_art=CLANS_CHEST_ART,
    )


def render_supercell_detail(request, slug, preview, category_slugs, option_types, *,
                            product, template, default_art, **page):
    choices = preview.get('choices', {})
    options = [
        {'slug': f'{slug}-{option}', 'title': title.translate(COD_DIGITS)}
        for option, title in choices.items()
    ]
    option_products = Product.objects.filter(
        slug__in=[option['slug'] for option in options], category__slug__in=category_slugs,
        product_type__in=option_types, is_active=True,
    ).in_bulk(field_name='slug') if options else {}
    for option in options:
        option['product'] = option_products.get(option['slug'])
    return render(request, template, {
        **page,
        'game_slug': category_slugs[0],
        'package_title': (product.title if product else preview['title']).translate(COD_DIGITS),
        'product': product,
        'catalog_art': preview.get('art', default_art),
        'options': options,
        'parent_offer': preview.get('parent'),
        'cart_count': cart_item_count(request.user),
    })


def cod_preview_view(request, amount, group='standard'):
    slug = f'cp-{group}-{amount}'
    if slug in cod_reference_catalog():
        return cod_reference_detail_view(request, slug)
    if group not in COD_PACKS or amount not in COD_PACKS[group][1]:
        raise Http404
    pack = pack_preview(group, amount)
    product = Product.objects.filter(
        slug=f'cp-{group}-{amount}', category__slug__in=COD_SLUGS,
        is_active=True, product_type='currency',
    ).first()
    if product:
        return redirect('Dstore:product_detail', product.slug)
    return render_cod_detail(request, pack['title'], pack['art'])


def cod_offer_view(request, offer_slug):
    if offer_slug not in COD_OFFERS:
        raise Http404
    product = Product.objects.filter(
        slug=offer_slug, category__slug__in=COD_SLUGS,
        is_active=True, product_type__in=PRODUCT_SECTIONS,
    ).first()
    if product:
        return redirect('Dstore:product_detail', product.slug)
    offer = offer_preview(offer_slug)
    return render_cod_detail(request, offer['title'], offer['art'], currency=False)


def cod_reference_detail_view(request, slug):
    preview = cod_reference_catalog().get(slug)
    if preview is None:
        raise Http404
    if Product.objects.filter(
        slug=slug, is_active=True, category__slug__in=COD_SLUGS,
        product_type__in=PRODUCT_SECTIONS,
    ).exists():
        return redirect('Dstore:product_detail', slug)
    return render_cod_detail(
        request, preview['title'], preview['art'],
        currency=preview['filter'] == 'cp', unavailable=preview.get('unavailable', False),
    )


COD_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
COD_SEARCH = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩يك', '01234567890123456789یک', ',٬\u200c')


def cart_item_count(user):
    if not user.is_authenticated:
        return 0
    return user.orders.filter(status='cart').aggregate(count=Sum('items__quantity', default=0))['count']


def render_cod_detail(request, title, art, *, product=None, currency=True, unavailable=False):
    return render(request, 'Dstore/cod_detail.html', {
        'package_title': title.translate(COD_DIGITS),
        'catalog_art': art,
        'product': product,
        'currency': currency,
        'unavailable': unavailable,
        'cart_count': cart_item_count(request.user),
    })


def cod_store(request):
    catalogue = cod_reference_catalog()
    products = Product.objects.filter(
        category__slug__in=COD_SLUGS, is_active=True, product_type__in=PRODUCT_SECTIONS,
    ).order_by('price', 'pk').select_related('category')
    for product in products:
        entry = catalogue.setdefault(product.slug, {
            'slug': product.slug, 'filter': 'cp' if product.product_type == 'currency' else 'offers',
            'group': 'standard' if product.product_type == 'currency' else 'offers',
            'label': PRODUCT_SECTIONS[product.product_type],
        })
        entry.update(
            product=product, title=product.title, unavailable=False,
            art=product_art(product) or (CP_ART if entry['filter'] == 'cp' else OFFER_ART),
        )
    query = request.GET.get('q', '').strip()
    terms = query.lower().translate(COD_SEARCH).split()
    for index, entry in enumerate(catalogue.values()):
        entry['title'] = entry['title'].translate(COD_DIGITS)
        entry['units'] = entry.get('units', '').translate(COD_DIGITS)
        entry['operator'] = (2, 1, 4, 3)[index % 4]
        search_text = ' '.join((entry['title'], entry['units'], entry['label'], entry['slug']))
        entry['search_match'] = all(term in search_text.lower().translate(COD_SEARCH) for term in terms)
    return render(request, 'Dstore/cod_store.html', {
        'catalogue': catalogue.values(),
        'query': query,
        'has_matches': any(entry['search_match'] for entry in catalogue.values()),
        'compare_view': request.GET.get('view') == 'compare',
        'opened_packages': [slug for slug in request.GET.getlist('package')[:2] if slug in catalogue],
        'cart_count': cart_item_count(request.user),
    })


def render_pubg_detail(request, title, art, *, product=None, unavailable=False):
    return render(request, 'Dstore/pubg_detail.html', {
        'package_title': title.translate(COD_DIGITS),
        'catalog_art': art,
        'product': product,
        'unavailable': unavailable,
        'cart_count': cart_item_count(request.user),
    })


def pubg_store(request):
    catalogue = {}
    for amount in (*PUBG_PACKS, *PUBG_UNAVAILABLE_PACKS):
        entry = pubg_preview(amount)
        catalogue[entry['slug']] = entry
    products = Product.objects.filter(
        category__slug__in=PUBG_SLUGS, product_type='currency', is_active=True,
    ).order_by('price', 'pk')
    for product in products:
        entry = catalogue.setdefault(product.slug, {
            'slug': product.slug, 'filter': 'uc', 'label': PUBG_LABEL, 'art': PUBG_COIN_ART,
        })
        entry.update(product=product, title=product.title, unavailable=False)

    query = request.GET.get('q', '').strip()[:100]
    terms = query.lower().translate(COD_SEARCH).split()
    for index, entry in enumerate(catalogue.values()):
        entry['operator'] = index % 4 + 1
        entry['title'] = entry['title'].translate(COD_DIGITS)
        entry['units'] = entry.get('units', '').translate(COD_DIGITS)
        search_text = ' '.join((entry['title'], entry['units'], entry['label'], entry['slug']))
        entry['search_match'] = all(term in search_text.lower().translate(COD_SEARCH) for term in terms)

    return render(request, 'Dstore/pubg_store.html', {
        'catalogue': catalogue.values(),
        'query': query,
        'has_matches': any(entry['search_match'] for entry in catalogue.values()),
        'compare_view': request.GET.get('view') == 'compare',
        'opened_packages': [slug for slug in request.GET.getlist('package')[:2] if slug in catalogue],
        'cart_count': cart_item_count(request.user),
    })


def fire_store(request):
    catalogue = {slug: entry.copy() for slug, entry in FIRE_PREVIEWS.items()}
    products = Product.objects.filter(
        slug__in=catalogue, category__slug__in=FIRE_SLUGS, is_active=True,
        product_type__in=(*PRODUCT_SECTIONS, 'gift_card'),
    )
    for product in products:
        catalogue[product.slug].update(product=product, title=product.title, gift_code=product.product_type == 'gift_card')

    return render_gem_catalogue(
        request, 'Dstore/fire_store.html', catalogue, [(group, label) for group, label, _ in FIRE_SECTIONS],
        store_base='Dstore/_fire_base.html', game_name='فری فایر',
        products_anchor='fire-products', store_class='fire-store', fire_order=True,
    )


def royale_store(request):
    labels = dict(ROYALE_FILTERS)
    filters_by_type = {'currency': 'gems', 'battle_pass': 'passes', 'special_offer': 'offers'}
    catalogue = {
        slug: dict(entry, slug=slug, label=labels[entry['filter']])
        for slug, entry in ROYALE_CATALOGUE.items()
    }
    products = Product.objects.filter(
        category__slug__in=ROYALE_SLUGS, is_active=True, product_type__in=PRODUCT_SECTIONS,
    ).order_by('price', 'pk')
    for product in products:
        option = ROYALE_OPTIONS.get(product.slug)
        if option:
            if product.product_type == 'special_offer':
                catalogue[option['parent']].setdefault('starting_price', product.price)
            continue
        group = filters_by_type[product.product_type]
        entry = catalogue.setdefault(product.slug, {
            'slug': product.slug, 'filter': group, 'label': labels[group], 'art': ROYALE_ART,
        })
        entry.update(product=product, title=product.title)
    return render_gem_catalogue(
        request, 'Dstore/royale_store.html', catalogue, ROYALE_FILTERS,
        store_base='Dstore/_royale_base.html', game_name='کلش رویال',
        products_anchor='royale-products', store_class='royale-store', royale_order=True,
    )


def render_gem_catalogue(request, template, catalogue, filters, **page):
    query = request.GET.get('q', '').strip()[:100]
    terms = query.lower().translate(COD_SEARCH).split()
    for entry in catalogue.values():
        entry['title'] = entry['title'].translate(COD_DIGITS)
        entry['units'] = entry.get('units', '').translate(COD_DIGITS)
        search_text = ' '.join((entry['title'], entry['units'], entry['label'], entry['slug'], entry.get('subtitle', ''),
                                ' '.join(entry.get('choices', {}).values())))
        entry['search_match'] = all(term in search_text.lower().translate(COD_SEARCH) for term in terms)

    return render(request, template, {
        **page,
        'catalogue': catalogue.values(),
        'filters': filters,
        'query': query,
        'has_matches': any(entry['search_match'] for entry in catalogue.values()),
        'compare_view': request.GET.get('view') == 'compare',
        'opened_packages': [slug for slug in dict.fromkeys(request.GET.getlist('package')[:2]) if slug in catalogue],
        'cart_count': cart_item_count(request.user),
    })


def store_home_view(request):
    game_slugs = {key for slug, (_, _, aliases) in GAMES.items() for key in (slug, *aliases)}
    categories = Category.objects.filter(
        products__is_active=True,
        products__product_type__in=PRODUCT_SECTIONS,
    ).exclude(slug__in=game_slugs).distinct()
    return render(request, 'Dstore/store_home.html', {'categories': categories})


def clans_skin_groups():
    groups = [
        (hero, title, [skin for skin in CLANS_SKINS.values() if skin['hero'] == hero])
        for hero, title in CLANS_HEROES.items()
    ]
    products = Product.objects.filter(
        category__slug__in=CLANS_SLUGS, is_active=True, product_type='skin',
        slug__in=[f'clans-skin-{slug}' for slug in CLANS_SKINS],
    ).in_bulk(field_name='slug')
    return [
        (hero, title, [
            {**skin, 'product': products.get(f"clans-skin-{skin['slug']}")}
            for skin in skins
        ]) for hero, title, skins in groups if skins
    ]


def clans_skins_view(request):
    skin_groups = clans_skin_groups()
    return render(request, 'Dstore/clans_skins.html', {
        'skin_groups': skin_groups,
        'skin_count': sum(len(skins) for _, _, skins in skin_groups),
        'showcase_skins': [CLANS_SKINS[slug] for slug in (
            'wolf-king', 'eternal-warden', 'hydra-duke',
        )],
    })


def clans_skin_view(request, slug):
    skin = CLANS_SKINS.get(slug)
    if skin is None:
        raise Http404
    product = Product.objects.filter(
        category__slug__in=CLANS_SLUGS, slug=f'clans-skin-{slug}',
        is_active=True, product_type='skin',
    ).first()
    return render(request, 'Dstore/clans_skin.html', {
        'skin': skin, 'hero_name': CLANS_HEROES[skin['hero']], 'product': product,
    })


def clans_gem_view(request, amount):
    if amount not in CLANS_GEMS:
        raise Http404
    preview = clans_gem_preview(amount)
    if Product.objects.filter(
        category__slug__in=CLANS_SLUGS, slug=preview['slug'],
        is_active=True, product_type='currency',
    ).exists():
        return redirect('Dstore:product_detail', preview['slug'])
    return render_clans_detail(request, preview['slug'], preview)


def clans_offer_view(request, slug):
    preview = CLANS_OFFERS.get(slug) or CLANS_OPTIONS.get(slug)
    if preview is None:
        raise Http404
    if Product.objects.filter(
        category__slug__in=CLANS_SLUGS, slug=slug,
        is_active=True, product_type__in=PRODUCT_SECTIONS,
    ).exists():
        return redirect('Dstore:product_detail', slug)
    return render_clans_detail(request, slug, preview)


def clans_catalogue():
    entries = [clans_gem_preview(amount) for amount in CLANS_GEMS]
    entries.extend(dict(entry, slug=slug) for slug, entry in CLANS_OFFERS.items())
    for slug in CLANS_FEATURED_SKINS:
        skin = CLANS_SKINS[slug]
        entries.append({
            'slug': f'clans-skin-{slug}', 'skin_slug': slug, 'filter': 'skins',
            'title': skin['title'], 'subtitle': skin['name'],
            'art': skin.get('art', 'Dstore/art/clans-guardian.webp'),
            'soft_art': skin.get('art_opaque') or skin.get('art_wide'),
        })
    labels = dict(CLANS_FILTERS)
    return {entry['slug']: dict(entry, label=labels[entry['filter']]) for entry in entries}


def clans_store(request):
    if request.GET.get('tab') == 'skins':
        return redirect('Dstore:clans_skins')
    catalogue = clans_catalogue()
    labels = dict(CLANS_FILTERS)
    filters_by_type = {'currency': 'gems', 'battle_pass': 'passes', 'special_offer': 'offers', 'skin': 'skins'}
    products = Product.objects.filter(
        category__slug__in=CLANS_SLUGS, is_active=True, product_type__in=CLANS_PRODUCT_TYPES,
    ).order_by('price', 'pk')
    for product in products:
        option = CLANS_OPTIONS.get(product.slug)
        if option:
            if product.product_type in PRODUCT_SECTIONS:
                catalogue[option['parent']].setdefault('starting_price', product.price)
            continue
        group = filters_by_type[product.product_type]
        skin = CLANS_SKINS.get(product.slug.removeprefix('clans-skin-')) if group == 'skins' else None
        entry = catalogue.setdefault(product.slug, {
            'slug': product.slug, 'filter': group, 'label': labels[group],
            'art': skin.get('art', CLANS_CHEST_ART) if skin else CLANS_CHEST_ART,
        })
        if skin:
            entry.update(skin_slug=skin['slug'], subtitle=skin['name'],
                         soft_art=skin.get('art_opaque') or skin.get('art_wide'))
        entry.update(product=product, title=product.title)
    return render_gem_catalogue(
        request, 'Dstore/clans_store.html', catalogue, CLANS_FILTERS,
        store_base='Dstore/_clans_base.html', game_name='کلش آف کلنز',
        products_anchor='shop-clans-gems', store_class='clans-store', clans_order=True,
    )


def category_detail_view(request, category_slug):
    if category_slug in COD_SLUGS:
        return cod_store(request)
    if category_slug in PUBG_SLUGS:
        return pubg_store(request)
    if category_slug in FIRE_SLUGS:
        return fire_store(request)
    if category_slug in ROYALE_SLUGS:
        return royale_store(request)
    if category_slug in CLANS_SLUGS:
        return clans_store(request)
    category = get_object_or_404(Category, slug=category_slug)

    products_by_type = {kind: [] for kind in PRODUCT_SECTIONS}

    products = Product.objects.filter(
        category=category, is_active=True, product_type__in=PRODUCT_SECTIONS,
    ).select_related('category').order_by('price', 'pk')
    for product in products:
        products_by_type[product.product_type].append((product, product_art(product)))

    return render(request, 'Dstore/category_detail.html', {
        'category_name': category.name,
        'product_sections': [
            (kind, title, products_by_type[kind])
            for kind, title in PRODUCT_SECTIONS.items()
            if products_by_type[kind]
        ],
    })
