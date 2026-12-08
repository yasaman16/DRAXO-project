from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.utils.text import slugify

from .battle_royale_gear import GUIDES, gear_directory
from .codm_roster import ROSTER
from .models import GameBuild
from .royale_decks import ANALYSIS_CARDS, deck_catalog, deck_data


TOOLS = {
    'codm-loadouts': {
        'name': 'اتچمنت کالاف موبایل', 'game': 'CALL OF DUTY MOBILE',
        'art': 'Dpages/art/codm-gunsmith-skins.webp',
        'tile_art': 'Dpages/art/spotlight-cod.webp',
        'accent': 'cod',
        'description': 'لودات‌های مولتی‌پلیر و بتل رویال را پیدا کن و قطعه‌ها را به ترتیب گان‌اسمیت ببین.',
        'modes': (GameBuild.Mode.MULTIPLAYER, GameBuild.Mode.BATTLE_ROYALE),
    },
    'clash-decks': {
        'name': 'ترکیب‌های کلش رویال', 'game': 'CLASH ROYALE',
        'art': 'Dpages/art/clash-decks-poster.webp',
        'tile_art': 'Dpages/art/spotlight-clash.webp',
        'accent': 'clash',
        'description': 'دک‌ها را براساس کارت اصلی یا سبک بازی پیدا کن و نقش هر کارت را ببین.',
        'modes': (GameBuild.Mode.DECK,),
    },
    'pubg-attachments': {
        'name': 'اتچمنت‌های پابجی موبایل', 'game': 'PUBG MOBILE',
        'art': 'Dpages/art/pubg-banner.webp',
        'tile_art': 'Dpages/art/spotlight-pubg.webp',
        'accent': 'pubg',
        'description': 'سلاح را انتخاب کن و قطعه‌های پیشنهادی را جایگاه‌به‌جایگاه ببین.',
    },
    'free-fire-attachments': {
        'name': 'راهنمای تجهیزات فری فایر', 'game': 'FREE FIRE',
        'art': 'Dpages/art/fire-anniversary.webp',
        'tile_art': 'Dpages/art/spotlight-fire.webp',
        'accent': 'fire',
        'description': 'قطعه‌های رایج فری فایر و کاربردشان را برای سلاح‌های منتخب بررسی کن.',
    },
}


def index(request):
    return render(request, 'Dpages/tools_index.html', {'tools': TOOLS})


def codm_directory(request, weapon_slug=None):
    weapons = {
        slugify(name): {'slug': slugify(name), 'name': name, 'category': category, 'builds': []}
        for category, names in ROSTER.items() for name in names.split('|')
    }
    config = TOOLS['codm-loadouts']
    builds = GameBuild.objects.filter(published=True, mode__in=config['modes'])
    for build in builds.prefetch_related('pieces'):
        slug = slugify(build.item)
        if slug:
            weapon = weapons.setdefault(slug, {
                'slug': slug, 'name': build.item, 'category': build.category, 'builds': [],
            })
            weapon['builds'].append(build)
    if weapon_slug and weapon_slug not in weapons:
        raise Http404

    q = request.GET.get('q', '').strip()[:100]
    category = request.GET.get('category', '')
    groups = {}
    for weapon in weapons.values():
        weapon['mp_count'] = sum(build.mode == 'mp' for build in weapon['builds'])
        weapon['br_count'] = sum(build.mode == 'br' for build in weapon['builds'])
        groups.setdefault(weapon['category'], []).append(weapon)
    matches = [
        weapon for weapon in weapons.values()
        if (not category or weapon['category'] == category)
        and (q.casefold() in weapon['name'].casefold()
             or any(q.casefold() in build.aliases.casefold() for build in weapon['builds']))
    ]
    matches.sort(key=lambda weapon: not weapon['builds'])
    selected = weapons.get(weapon_slug or request.GET.get('weapon', ''))
    if selected is None:
        selected = next((weapon for weapon in matches if weapon['builds']), next(iter(matches), None))
    modes = [
        {'key': mode.value, 'label': mode.label, 'builds': [
            build for build in selected['builds'] if build.mode == mode.value
        ]}
        for mode in config['modes']
    ] if selected else []
    active_mode = request.GET.get('loadout', 'mp')
    if active_mode not in config['modes']:
        active_mode = 'mp'
    variants = next((mode['builds'] for mode in modes if mode['key'] == active_mode), [])
    active_build = next(
        (build for build in variants if build.slug == request.GET.get('build')),
        variants[0] if variants else None,
    )
    perks = [perk.strip() for perk in active_build.perks.replace('،', ',').split(',') if perk.strip()] if active_build else []
    return render(request, 'Dpages/codm_directory.html', {
        'tool': 'codm-loadouts', 'config': config, 'weapon_page': bool(weapon_slug),
        'weapon': selected, 'modes': modes, 'groups': groups, 'matches': matches,
        'query': q, 'category': category, 'weapon_count': len(weapons), 'active_mode': active_mode,
        'variants': variants, 'active_build': active_build, 'perks': perks,
        'configured_count': sum(bool(weapon['builds']) for weapon in weapons.values()),
    })


def catalog(request, tool, slug=None):
    if tool not in TOOLS:
        raise Http404
    config = TOOLS[tool]
    if tool in GUIDES:
        if slug is not None:
            raise Http404
        return gear_directory(request, tool, config)
    if tool == 'codm-loadouts' and slug is None and not request.GET.get('mode'):
        return codm_directory(request)
    published = GameBuild.objects.filter(published=True, mode__in=config['modes'])
    if slug:
        build = get_object_or_404(published.prefetch_related('pieces'), slug=slug)
        if tool == 'clash-decks':
            return render(request, 'Dpages/clash_deck_detail.html', {
                'tool': tool, 'config': config, 'deck': deck_data(build),
                'analysis_cards': ANALYSIS_CARDS,
            })
        related = published.filter(item=build.item).exclude(pk=build.pk)
        return render(request, 'Dpages/tool_build.html', {
            'tool': tool, 'config': config, 'build': build, 'related': related,
        })
    if tool == 'clash-decks':
        return deck_catalog(request, config, published)

    query = request.GET.get('q', '').strip()[:100]
    mode = request.GET.get('mode', '')
    category = request.GET.get('category', '')
    categories = published.order_by('category').values_list('category', flat=True).distinct()
    builds = published
    if query:
        builds = builds.filter(Q(item__icontains=query) | Q(aliases__icontains=query) | Q(title__icontains=query))
    if mode in config['modes']:
        builds = builds.filter(mode=mode)
    if category:
        builds = builds.filter(category=category)
    return render(request, 'Dpages/tool_catalog.html', {
        'tool': tool, 'config': config, 'builds': builds, 'categories': categories,
        'query': query, 'mode': mode, 'category': category,
        'latest': published.first() if not (query or mode or category) else None,
    })
