from urllib.parse import urlsplit

from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static
from django.urls import reverse

from .categories import COD_CATEGORY_SLUG, COD_CATEGORY_SLUGS
from .editorial import EDITORIAL_ARTICLES, editorial_cover
from .models import Post

def post_list_view(request):
    posts = Post.objects.filter(is_published=True).select_related('category')
    cod_blog = request.GET.get('game') == COD_CATEGORY_SLUG
    if cod_blog:
        posts = posts.filter(category__slug__in=COD_CATEGORY_SLUGS)
    return render(request, 'Dblog/post_list.html', {
        'posts': posts, 'cod_blog': cod_blog, 'cod_category_slugs': COD_CATEGORY_SLUGS,
    })

def post_detail_view(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True)
    cod_blog = post.category_id is not None and post.category.slug in COD_CATEGORY_SLUGS
    editorial = EDITORIAL_ARTICLES.get(post.slug)
    cover = editorial_cover(post.slug)
    sections = []
    for line in post.content.splitlines():
        if line.startswith('## '):
            sections.append({'title': line[3:], 'lines': []})
        else:
            if not sections:
                sections.append({'title': None, 'lines': []})
            sections[-1]['lines'].append(line)
    for section in sections:
        lines = section.pop('lines')
        while (cod_blog or editorial) and lines and not lines[-1].strip():
            lines.pop()
        if (cod_blog or editorial) and lines:
            candidate = lines[-1].strip()
            if candidate.startswith('https://') and not any(char.isspace() for char in candidate):
                try:
                    source = urlsplit(candidate)
                except ValueError:
                    source = None
                if source and source.hostname:
                    section['source_url'] = lines.pop().strip()
                    section['source_domain'] = source.hostname.removeprefix('www.')
        section['body'] = '\n'.join(lines)
    return render(request, 'Dblog/post_detail.html', {
        'post': post, 'sections': sections, 'cod_blog': cod_blog,
        'editorial': editorial,
        'game_url': reverse('Dpages:game_detail', args=[editorial[0]]) if editorial else None,
        'cover_url': request.build_absolute_uri(post.image.url if post.image else static(cover['path'])) if cover else None,
        'canonical_url': request.build_absolute_uri(reverse('Dblog:post_detail', args=[post.slug])),
        'blog_url': reverse('Dblog:post_list', query={'game': COD_CATEGORY_SLUG} if cod_blog else None),
    })
