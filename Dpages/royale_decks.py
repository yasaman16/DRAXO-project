import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlencode

from django.shortcuts import render
from django.utils.text import slugify


CARD_LABELS = {
    'hog-rider': 'هوگ رایدر', 'the-log': 'لاگ', 'skeletons': 'اسکلت‌ها',
    'ice-spirit': 'آیس اسپیریت', 'ice-golem': 'آیس گالم', 'fireball': 'فایربال',
    'musketeer': 'ماسکتیر', 'cannon': 'کنون', 'lava-hound': 'لاوا هاند',
    'balloon': 'بالن', 'baby-dragon': 'بیبی دراگون', 'mega-minion': 'مگا مینیون',
    'graveyard': 'گریویارد', 'poison': 'پویزن', 'tornado': 'تورنادو',
    'knight': 'نایت', 'goblin-barrel': 'بشکه گابلین', 'princess': 'پرنسس',
    'rocket': 'راکت', 'inferno-tower': 'اینفرنو تاور', 'x-bow': 'ایکس‌بو',
    'tesla': 'تسلا', 'archers': 'آرچرها', 'battle-ram': 'بتل رم',
    'pekka': 'پکا', 'bandit': 'بندیت', 'royal-ghost': 'رویال گوست',
    'electro-wizard': 'الکترو ویزارد', 'magic-archer': 'مجیک آرچر',
    'barbarian-barrel': 'بشکه بربر', 'giant': 'جاینت', 'miner': 'ماینر',
    'valkyrie': 'والکری', 'earthquake': 'زلزله', 'arrows': 'ارو',
    'furnace': 'کوره', 'ice-wizard': 'آیس ویزارد', 'goblin-hut': 'کلبهٔ گابلین',
    'tombstone': 'سنگ قبر', 'hunter': 'هانتر', 'zap': 'زپ',
}
CARD_TYPES = {'Troop': 'نیرو', 'Spell': 'طلسم', 'Building': 'ساختمان'}
RARITIES = {
    'Common': 'common', 'Rare': 'rare', 'Epic': 'epic',
    'Legendary': 'legendary', 'Champion': 'champion',
}
FORMS = {'evo': ('ev1', 'تکامل'), 'hero': ('hero', 'هیرو')}
AVAILABLE_FORMS = {
    'furnace': ('evo',), 'ice-wizard': ('hero',), 'knight': ('evo',),
    'skeletons': ('evo',), 'cannon': ('evo',), 'musketeer': ('hero',),
}
CARD_TRAITS = {
    'attack': (
        'hog-rider balloon lava-hound graveyard goblin-barrel x-bow mortar battle-ram ram-rider '
        'giant royal-giant goblin-giant electro-giant elixir-golem golem royal-hogs miner '
        'wall-breakers skeleton-barrel goblin-drill three-musketeers'
    ).split(),
    'air': (
        'musketeer archers baby-dragon mega-minion ice-wizard wizard princess spear-goblins '
        'minions minion-horde dart-goblin flying-machine electro-wizard magic-archer inferno-dragon '
        'hunter executioner inferno-tower tesla bats firecracker phoenix electro-dragon skeleton-dragons '
        'zappies mother-witch archer-queen witch furnace goblin-hut'
    ).split(),
    'tank': (
        'cannon inferno-tower inferno-dragon pekka mini-pekka hunter sparky mighty-miner tesla '
        'goblin-cage barbarians elite-barbarians'
    ).split(),
    'splash': (
        'baby-dragon ice-wizard wizard executioner bowler valkyrie dark-prince princess bomber '
        'royal-ghost magic-archer firecracker electro-dragon skeleton-dragons mega-knight furnace '
        'fireball arrows poison the-log barbarian-barrel zap giant-snowball rocket tornado'
    ).split(),
    'reset': 'zap electro-wizard electro-dragon electro-spirit lightning zappies'.split(),
    'small_spell': 'zap the-log arrows barbarian-barrel giant-snowball'.split(),
    'heavy_spell': 'fireball poison lightning rocket'.split(),
}

with Path(__file__).with_name('royale_cards.json').open(encoding='utf-8') as catalog:
    CARDS = json.load(catalog)
for card in CARDS:
    card['label'] = CARD_LABELS.get(card['key'], card['name'])
    card['role'] = CARD_TYPES[card['type']]
    card['frame'] = RARITIES[card['rarity']]
    card['image'] = f"Dpages/art/royale-cards/{card['key']}.png"
    card['base'] = card['key']
    card['traits'] = [trait for trait, keys in CARD_TRAITS.items() if card['key'] in keys]

CARDS_BY_NAME = {slugify(card['name']): card for card in CARDS}
PICKER_CARDS = []
VARIANTS = {}
for card in CARDS:
    PICKER_CARDS.append(card)
    for form in AVAILABLE_FORMS.get(card['key'], ()):
        suffix, label = FORMS[form]
        variant = {
            **card, 'key': f"{card['key']}-{suffix}", 'form': form, 'form_label': label,
            'image': f"Dpages/art/royale-cards/{card['key']}-{suffix}.png",
        }
        VARIANTS[card['key'], form] = variant
        PICKER_CARDS.append(variant)

ANALYSIS_CARDS = {card['key']: {'traits': card['traits'], 'cost': card['elixir']} for card in PICKER_CARDS}
SEARCH_ALIASES = {'هاگ': 'هوگ', 'بالون': 'بالن', 'آیس': 'ایس'}


def search_text(value):
    value = value.casefold().translate(str.maketrans('يكى٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', 'یکی01234567890123456789'))
    value = re.sub(r'[\W_]+', ' ', value)
    return ' '.join(SEARCH_ALIASES.get(word, word) for word in value.split())


def deck_data(build):
    cards = []
    for piece in build.pieces.all():
        card = CARDS_BY_NAME.get(slugify(piece.name))
        if card:
            card = VARIANTS.get((card['key'], piece.royale_form), card)
            cards.append({**card, 'role': piece.slot or card['role'], 'note': piece.note})
        else:
            cards.append({'label': piece.name, 'name': piece.name, 'role': piece.slot, 'note': piece.note})
    costs = [card.get('elixir') for card in cards]
    complete = len(cards) == 8 and len({card.get('id') for card in cards}) == 8 and all(
        card.get('id') for card in cards
    )
    fixed_cost = complete and all(cost is not None for cost in costs)
    copy_url = ''
    if complete:
        deck_ids = ';'.join(str(card['id']) for card in cards)
        params = urlencode({'clashroyale://copyDeck?deck': deck_ids})
        copy_url = f'https://link.clashroyale.com/en?{params}'

    average = (Decimal(sum(costs)) / 8).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP) if fixed_cost else None

    return {
        'build': build,
        'cards': cards,
        'average': average,
        'cycle': sum(sorted(costs)[:4]) if fixed_cost else None,
        'copy_url': copy_url,
        'keys': [card['key'] for card in cards if 'key' in card],
    }


def deck_catalog(request, config, published):
    decks = [deck_data(build) for build in published.prefetch_related('pieces')]
    query = request.GET.get('q', '').strip()[:100]
    category = request.GET.get('category', '')
    terms = search_text(query).split()
    matches = []
    for deck in decks:
        if category and deck['build'].category != category:
            continue
        searchable = deck_search_text(deck)
        if all(term in searchable for term in terms):
            matches.append(deck)
    by_slug = {deck['build'].slug: deck for deck in decks}
    featured = by_slug.get('graveyard-arena') or by_slug.get('hog-cycle') or next(iter(decks), None)
    requested_deck = request.GET.get('deck')
    selected = next((deck for deck in decks if deck['build'].slug == requested_deck), None)
    card_keys = {card['key'] for card in CARDS}
    required = card_keys.intersection(request.GET.getlist('include'))
    forbidden = card_keys.intersection(request.GET.getlist('exclude')) - required
    elixir = request.GET.get('elixir', '')
    finder_active = bool(required or forbidden or elixir)
    finder_decks = []
    if finder_active:
        for deck in decks:
            base_cards = {card['base'] for card in deck['cards'] if 'base' in card}
            if required <= base_cards and not (forbidden & base_cards) and fits_elixir(deck['average'], elixir):
                finder_decks.append(deck)
    return render(request, 'Dpages/clash_decks.html', {
        'tool': 'clash-decks', 'config': config, 'decks': matches, 'featured': featured,
        'query': query, 'category': category, 'categories': sorted({deck['build'].category for deck in decks}),
        'cards': PICKER_CARDS, 'selected_cards': selected['keys'] if selected else [],
        'analysis_cards': ANALYSIS_CARDS, 'finder_decks': finder_decks, 'finder_active': finder_active,
        'finder_selected': {'include': sorted(required), 'exclude': sorted(forbidden)},
        'elixir': elixir,
    })


def deck_search_text(deck):
    build = deck['build']
    labels = [card['label'] for card in deck['cards']]
    names = [card['name'] for card in deck['cards']]
    return search_text(' '.join([build.title, build.item, build.aliases, build.category, *labels, *names]))


def fits_elixir(average, band):
    if band not in ('light', 'medium', 'heavy'):
        return True
    if average is None:
        return False
    if band == 'light':
        return average < 3
    if band == 'heavy':
        return average >= 4
    return 3 <= average < 4
