from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .clans_catalog import CLANS_GEMS, CLANS_HEROES, CLANS_SKINS, clans_gem_preview
from .fire_catalog import FIRE_PREVIEWS, FIRE_SECTIONS, fire_art
from .models import Category, Product


GAMES = {
    'call-of-duty-mobile': ('کالاف دیوتی موبایل', 'cod', ('codm', 'call-of-duty')),
    'pubg-mobile': ('پابجی موبایل', 'pubg', ('pubg',)),
    'free-fire': ('فری فایر', 'fire', ('free-fire-mobile',)),
    'clash-royale': ('کلش رویال', 'clash', ('clash-royale-mobile',)),
    'clash-of-clans': ('کلش آف کلنز', 'clans', ('coc',)),
}
ROYALE_SLUGS = ('clash-royale', *GAMES['clash-royale'][2])
PUBG_SLUGS = ('pubg-mobile', *GAMES['pubg-mobile'][2])
FIRE_SLUGS = ('free-fire', *GAMES['free-fire'][2])
CLANS_SLUGS = ('clash-of-clans', *GAMES['clash-of-clans'][2])
PUBG_PACKS = (60, 120, 180, 325, 660, 1800, 3850, 8100)
PUBG_UNAVAILABLE_PACKS = (30, 40, 10800, 10920)


def pubg_preview(amount):
    art = (
        'Dpages/art/spotlight-pubg.webp' if amount == 1800
        else f'Dstore/art/pubg-uc-{amount}.webp'
    )
    return {
        'amount': amount, 'title': f'{amount:,} یوسی', 'label': 'پابجی موبایل',
        'art': art,
        'unavailable': amount in PUBG_UNAVAILABLE_PACKS,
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
    return render(request, 'Dstore/product_detail.html', {
        'offer': preview, 'catalog_art': preview['art'], 'category_slug': PUBG_SLUGS[0],
        'pubg_products': True,
    })

ROYALE_PRODUCTS = {
    'gems': ('بسته‌های جم', {
        f'royale-gems-{amount}': (f'{amount:,} جم', card)
        for amount, card in zip(
            (80, 240, 500, 1200, 1700, 2500, 6500, 14000),
            ('knight-ev1', 'magic-archer', 'inferno-dragon', 'phoenix', 'mega-knight',
             'mighty-miner', 'archer-queen', 'skeleton-king'),
            strict=True,
        )
    }),
    'royale-offers': ('آفرهای کلش رویال', {
        'royale-hero-launch': ('آفر شروع قهرمان', 'golden-knight'),
        'royale-special-offer': ('آفر کلش رویال', 'royal-ghost'),
    }),
    'royale-pass': ('پس رویال', {
        'royale-diamond-pass': ('رویال بلیط (دیاموند پس)', 'monk'),
    }),
}


def royale_preview(slug):
    for label, products in ROYALE_PRODUCTS.values():
        if slug in products:
            title, card = products[slug]
            return {
                'slug': slug, 'title': title, 'label': label,
                'art': f'Dpages/art/royale-cards/{card}.png',
            }


def royale_preview_view(request, slug):
    preview = royale_preview(slug)
    if preview is None:
        raise Http404
    product = Product.objects.filter(
        slug=slug, category__slug__in=ROYALE_SLUGS,
        is_active=True, product_type__in=PRODUCT_SECTIONS,
    ).first()
    if product:
        return redirect('Dstore:product_detail', product.slug)
    return render(request, 'Dstore/product_detail.html', {
        'offer': preview, 'catalog_art': preview['art'], 'category_slug': ROYALE_SLUGS[0],
        'royale_products': True,
    })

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
COD_SLUGS = ('call-of-duty-mobile', *GAMES['call-of-duty-mobile'][2])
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
        return preview['art'] if preview else fire_art(product.pk)
    if product.category.slug in PUBG_SLUGS and not product.image:
        return next((
            pubg_preview(amount)['art'] for amount in (*PUBG_PACKS, *PUBG_UNAVAILABLE_PACKS)
            if product.slug == f'pubg-uc-{amount}'
        ), 'Dpages/art/spotlight-pubg.webp')
    if product.category.slug in ROYALE_SLUGS and not product.image:
        preview = royale_preview(product.slug)
        return preview['art'] if preview else 'Dpages/art/royale-cards/knight.png'
    if product.category.slug not in COD_SLUGS or product.image:
        return None
    if product.slug in COD_OFFERS:
        return offer_preview(product.slug)['art']
    for group, (_, amounts) in COD_PACKS.items():
        for amount in amounts:
            if product.slug == f'cp-{group}-{amount}':
                return pack_preview(group, amount)['art']
    return operator_art((product.pk - 1) % OPERATOR_COUNT + 1)


def product_detail_view(request, product_slug):
    skin_slug = product_slug.removeprefix('clans-skin-')
    if product_slug.startswith('clans-skin-') and skin_slug in CLANS_SKINS and Product.objects.filter(
        slug=product_slug, category__slug__in=CLANS_SLUGS, is_active=True, product_type='skin',
    ).exists():
        return redirect('Dstore:clans_skin', skin_slug)
    product = get_object_or_404(
        Product.objects.select_related('category'),
        Q(product_type__in=PRODUCT_SECTIONS) | Q(category__slug__in=FIRE_SLUGS, product_type='gift_card'),
        slug=product_slug, is_active=True,
    )
    return render(request, 'Dstore/product_detail.html', {
        'product': product,
        'catalog_art': product_art(product),
        'cod_products': product.category.slug in COD_SLUGS,
        'royale_products': product.category.slug in ROYALE_SLUGS,
        'pubg_products': product.category.slug in PUBG_SLUGS,
        'fire_products': product.category.slug in FIRE_SLUGS,
        'category_slug': product.category.slug,
        'clans_products': product.category.slug in CLANS_SLUGS and product.product_type == 'currency',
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
    return render(request, 'Dstore/product_detail.html', {
        'offer': preview, 'catalog_art': preview['art'], 'category_slug': FIRE_SLUGS[0],
        'fire_products': True,
    })


def cod_preview_view(request, amount, group='standard'):
    if group not in COD_PACKS or amount not in COD_PACKS[group][1]:
        raise Http404
    pack = pack_preview(group, amount)
    product = Product.objects.filter(
        slug=f'cp-{group}-{amount}', category__slug__in=COD_SLUGS,
        is_active=True, product_type='currency',
    ).first()
    if product:
        return redirect('Dstore:product_detail', product.slug)
    return render(request, 'Dstore/product_detail.html', {
        'offer': pack,
        'catalog_art': pack['art'],
        'cod_products': True,
        'category_slug': COD_SLUGS[0],
    })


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
    return render(request, 'Dstore/product_detail.html', {
        'offer': offer, 'catalog_art': offer['art'], 'category_slug': COD_SLUGS[0],
        'cod_products': True,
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
    return render(request, 'Dstore/clans_skins.html', {'skin_groups': clans_skin_groups()})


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
    return render(request, 'Dstore/product_detail.html', {
        'offer': preview, 'clans_products': True, 'category_slug': CLANS_SLUGS[0],
    })


def category_detail_view(request, category_slug):
    game_slug = next(
        (slug for slug, (_, _, aliases) in GAMES.items() if category_slug in (slug, *aliases)),
        None,
    )
    art = None
    if game_slug:
        name, art, aliases = GAMES[game_slug]
        categories = Category.objects.filter(slug__in=(game_slug, *aliases))
    else:
        category = get_object_or_404(Category, slug=category_slug)
        name = category.name
        categories = Category.objects.filter(pk=category.pk)

    sections = PRODUCT_SECTIONS.copy()
    if art == 'cod':
        sections['currency'] = 'بسته‌های سی‌پی'
    if art == 'fire':
        sections['currency'] = 'بسته‌های جم موجود'
        sections['gift_card'] = 'کدهای گیفت موجود'
    if art == 'clans':
        sections = {'currency': 'بسته‌های جم موجود'}
        if request.GET.get('tab') == 'skins':
            return redirect('Dstore:clans_skins')
    products_by_type = {kind: [] for kind in sections}

    products = Product.objects.filter(
        category__in=categories, is_active=True, product_type__in=sections,
    ).select_related('category').order_by('price', 'pk')
    active_slugs = set()
    for product in products:
        products_by_type[product.product_type].append((product, product_art(product)))
        active_slugs.add(product.slug)

    return render(request, 'Dstore/category_detail.html', {
        'category_name': name,
        'banner_art': f'Dstore/art/{art}-store-hero.webp' if art else None,
        'banner_frame': (
            'Dstore/art/cod-store-frame.png' if art == 'cod'
            else f'Dstore/art/{art}-store-frame.webp' if art else None
        ),
        'product_sections': [
            (kind, title, products_by_type[kind])
            for kind, title in sections.items()
            if products_by_type[kind]
        ],
        'cod_products': art == 'cod',
        'royale_products': art == 'clash',
        'pubg_products': art == 'pubg',
        'fire_products': art == 'fire',
        'clans_products': art == 'clans',
        'featured_clans_skins': [
            CLANS_SKINS[slug] for slug in ('titan-king', 'titan-queen', 'titan-champion')
        ] if art == 'clans' else [],
        'clans_sections': [
            ('clans-gems', 'بسته‌های جم کلش آف کلنز', [
                clans_gem_preview(amount) for amount in CLANS_GEMS
                if f'clans-gems-{amount}' not in active_slugs
            ]),
        ] if art == 'clans' else [],
        'fire_sections': [
            (group, title, [FIRE_PREVIEWS[slug] for slug, _ in entries if slug not in active_slugs])
            for group, title, entries in FIRE_SECTIONS
        ] if art == 'fire' else [],
        'pubg_sections': [
            (group, title, [
                pubg_preview(amount) for amount in amounts
                if f'pubg-uc-{amount}' not in active_slugs
            ])
            for group, title, amounts in (
                ('uc', 'بسته‌های یوسی', PUBG_PACKS),
                ('uc-unavailable', 'بسته‌های ناموجود', PUBG_UNAVAILABLE_PACKS),
            )
        ] if art == 'pubg' else [],
        'royale_sections': [
            (group, title, [royale_preview(slug) for slug in entries if slug not in active_slugs])
            for group, (title, entries) in ROYALE_PRODUCTS.items()
        ] if art == 'clash' else [],
        'preview_packs': [
            (group, title, [
                pack_preview(group, amount) for amount in amounts
                if f'cp-{group}-{amount}' not in active_slugs
            ]) for group, (title, amounts) in COD_PACKS.items()
        ] if art == 'cod' else [],
        'preview_offers': [
            offer_preview(slug) for slug in COD_OFFERS if slug not in active_slugs
        ] if art == 'cod' else (),
    })
