from xml.etree import ElementTree as ET

from django.conf import settings
from django.http import HttpResponse
from django.urls import reverse
from django.utils.encoding import iri_to_uri
from django.utils.text import slugify
from django.views.decorators.http import require_safe

from Dblog.categories import COD_CATEGORY_SLUG
from Dblog.models import Post
from Dpages.game_tools import TOOLS
from Dpages.models import GameBuild
from Dpages.views import GAMES as PAGE_GAMES
from Dstore.models import Category, Product
from Dstore.views import CLANS_SKINS, CLANS_SLUGS, GAMES, public_product_types


STORE_ALIASES = {alias: slug for slug, (_, _, aliases) in GAMES.items() for alias in aliases}
PRIVATE_APPS = {'admin', 'Daccount', 'Dorder'}


def absolute_url(request, path):
    origin = settings.SEO_SITE_ORIGIN
    return iri_to_uri(f'{origin}{path}') if origin else request.build_absolute_uri(path)


def metadata(request):
    match = request.resolver_match
    if not match:
        return {}
    if match.namespace in PRIVATE_APPS or match.view_name in {'Dsupport:tickets', 'Dsupport:ticket'}:
        return {'seo_noindex': True}

    path = request.path
    if match.view_name == 'Dstore:category_detail':
        slug = match.kwargs['category_slug']
        path = reverse(match.view_name, args=[STORE_ALIASES.get(slug, slug)])
    elif match.view_name == 'Dblog:post_list' and request.GET.get('game') == COD_CATEGORY_SLUG:
        path = reverse(match.view_name, query={'game': COD_CATEGORY_SLUG})

    return {'seo_canonical': absolute_url(request, path)}


def public_paths():
    for name in (
        'Dpages:home', 'Dpages:about', 'Dpages:music', 'Dpages:tools', 'Dpages:events',
        'Dpages:game_calendar', 'Dstore:store_home', 'Dstore:clans_skins',
        'Dblog:post_list', 'Dsupport:contact',
    ):
        yield reverse(name)
    yield reverse('Dblog:post_list', query={'game': COD_CATEGORY_SLUG})

    for slug in PAGE_GAMES:
        yield reverse('Dpages:game_detail', args=[slug])
        yield reverse('Dpages:game_events', args=[slug])
    for tool, config in TOOLS.items():
        yield reverse('Dpages:tool_catalog', args=[tool])
        if 'modes' in config:
            builds = GameBuild.objects.filter(published=True, mode__in=config['modes'])
            for slug, item in builds.values_list('slug', 'item'):
                yield reverse('Dpages:tool_build', args=[tool, slug])
                if tool == 'codm-loadouts' and (weapon_slug := slugify(item)):
                    yield reverse('Dpages:codm_weapon', args=[weapon_slug])

    for slug in GAMES:
        yield reverse('Dstore:category_detail', args=[slug])
    for slug in Category.objects.exclude(slug__in=STORE_ALIASES).values_list('slug', flat=True):
        yield reverse('Dstore:category_detail', args=[slug])
    for slug, category, product_type in Product.objects.filter(
        public_product_types(), is_active=True,
    ).values_list('slug', 'category__slug', 'product_type'):
        skin = slug.removeprefix('clans-skin-')
        if category in CLANS_SLUGS and product_type == 'skin' and skin != slug and skin in CLANS_SKINS:
            continue
        yield reverse('Dstore:product_detail', args=[slug])
    for slug in CLANS_SKINS:
        yield reverse('Dstore:clans_skin', args=[slug])
    for slug in Post.objects.filter(is_published=True).values_list('slug', flat=True):
        yield reverse('Dblog:post_detail', args=[slug])


@require_safe
def sitemap(request):
    root = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in sorted(set(public_paths())):
        ET.SubElement(ET.SubElement(root, 'url'), 'loc').text = absolute_url(request, path)
    return HttpResponse(ET.tostring(root, encoding='utf-8', xml_declaration=True), content_type='application/xml')


@require_safe
def robots(request):
    sitemap_url = absolute_url(request, reverse('sitemap'))
    return HttpResponse(f'User-agent: *\nDisallow: /admin/\nSitemap: {sitemap_url}\n', content_type='text/plain')
