from django.shortcuts import render, get_object_or_404
from .models import Post

def post_list_view(request):
    posts = Post.objects.filter(is_published=True)
    return render(request, 'Dblog/post_list.html', {'posts': posts})

def post_detail_view(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True)
    sections = []
    for line in post.content.splitlines():
        if line.startswith('## '):
            sections.append({'title': line[3:], 'lines': []})
        else:
            if not sections:
                sections.append({'title': None, 'lines': []})
            sections[-1]['lines'].append(line)
    for section in sections:
        section['body'] = '\n'.join(section.pop('lines'))
    return render(request, 'Dblog/post_detail.html', {'post': post, 'sections': sections})
