import json
from pathlib import Path


CLANS_GEMS = (80, 240, 500, 1200, 1700, 2500, 6500, 14000)
CLANS_HEROES = {
    'king': 'پادشاه بربر',
    'queen': 'ملکه کماندار',
    'warden': 'نگهبان بزرگ',
    'champion': 'قهرمان سلطنتی',
    'prince': 'شاهزاده مینیون',
    'duke': 'دوک اژدها',
}

with Path(__file__).with_name('clans_skins.json').open(encoding='utf-8') as catalog:
    CLANS_SKINS = {
        skin['slug']: skin
        for skin in json.load(catalog)
    }


def clans_gem_preview(amount):
    return {
        'slug': f'clans-gems-{amount}',
        'amount': amount,
        'title': f'{amount:,} جم کلش آف کلنز',
        'label': 'جم کلش آف کلنز',
    }
