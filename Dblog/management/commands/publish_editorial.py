from pathlib import Path

from django.contrib.auth import get_user_model
from django.contrib.staticfiles import finders
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from Dblog.editorial import EDITORIAL_ARTICLES, editorial_cover
from Dblog.models import Post, PostCategory


class Command(BaseCommand):
    help = 'Publish the bundled DRAXO blog guides under an existing author.'

    def add_arguments(self, parser):
        parser.add_argument('--author', required=True)

    @transaction.atomic
    def handle(self, *args, **options):
        users = get_user_model()
        try:
            author = users.objects.get_by_natural_key(options['author'])
        except users.DoesNotExist as error:
            raise CommandError('Choose an existing author.') from error

        content_dir = Path(__file__).resolve().parents[2] / 'articles'
        for slug, (category_slug, category_name, title, summary, _) in EDITORIAL_ARTICLES.items():
            if not finders.find(editorial_cover(slug)['path']):
                raise CommandError(f'Missing cover for {slug}')

            category, _ = PostCategory.objects.get_or_create(
                slug=category_slug, defaults={'name': category_name},
            )
            _, created = Post.objects.get_or_create(slug=slug, defaults={
                'category': category,
                'title': title,
                'summary': summary,
                'content': (content_dir / f'{slug}.txt').read_text(encoding='utf-8').strip(),
                'author': author,
                'is_published': True,
            })
            self.stdout.write(f'{"Published" if created else "Already exists"}: {slug}')
