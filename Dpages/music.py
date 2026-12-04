import re
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponse, StreamingHttpResponse
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe


MUSIC_DIR = Path(__file__).with_name('music_tracks')
TRACKS = {
    'cod': {'game': 'کالاف دیوتی موبایل', 'title': 'آمادهٔ نبرد', 'file': 'call-of-duty.mp3', 'art': 'Dpages/art/cod-banner.webp'},
    'pubg': {'game': 'پابجی موبایل', 'title': 'تا آخرین بازمانده', 'file': 'pubgy2.mp3', 'art': 'Dpages/art/pubg-banner.webp'},
    'fire': {'game': 'فری فایر', 'title': 'Exit the Premises', 'file': 'free-fire-soundtrack.mp3', 'art': 'Dpages/art/season-fire.webp', 'credit': 'https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1500029'},
    'clash': {'game': 'کلش رویال', 'title': 'Heroic Age', 'file': 'clash-royale-soundtrack.mp3', 'art': 'Dpages/art/clash-banner.webp', 'credit': 'https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1100848'},
    'drax': {'title': 'موسیقی DRAXO', 'file': 'bg-music.mp3'},
    'volatile-reaction': {
        'title': 'Volatile Reaction',
        'file': 'volatile-reaction.mp3',
        'credit': 'https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1400039',
    },
    'mechanolith': {
        'title': 'Mechanolith',
        'file': 'mechanolith.mp3',
        'credit': 'https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1100879',
    },
    'club-diver': {
        'title': 'Club Diver',
        'file': 'club-diver.mp3',
        'credit': 'https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1200020',
    },
    'angevin': {
        'title': 'Angevin',
        'file': 'angevin.mp3',
        'credit': 'https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1200110',
    },
}

PLAYLISTS = {
    'cod': ('cod', 'volatile-reaction', 'mechanolith', 'drax'),
    'pubg': ('pubg', 'mechanolith', 'volatile-reaction', 'fire'),
    'fire': ('fire', 'club-diver', 'volatile-reaction', 'drax'),
    'clash': ('clash', 'angevin', 'mechanolith', 'drax'),
}


@require_safe
def library(request):
    return render(request, 'Dpages/music.html', {
        'tracks': TRACKS,
        'playlists': [
            (slug, TRACKS[slug], [(key, TRACKS[key]) for key in track_keys])
            for slug, track_keys in PLAYLISTS.items()
        ],
    })


def track_path(slug):
    track = TRACKS.get(slug)
    if track is None:
        raise Http404
    return MUSIC_DIR / track['file']


def audio_response(path, *, download):
    try:
        audio = path.open('rb')
    except FileNotFoundError as error:
        raise Http404 from error
    return FileResponse(audio, as_attachment=download, filename=path.name, content_type='audio/mpeg')


def audio_chunks(path, start, length):
    with path.open('rb') as audio:
        audio.seek(start)
        while length:
            chunk = audio.read(min(length, 64 * 1024))
            if not chunk:
                break
            yield chunk
            length -= len(chunk)


@require_safe
def stream(request, slug):
    path = track_path(slug)
    byte_range = re.fullmatch(r'bytes=([0-9]{0,20})-([0-9]{0,20})', request.headers.get('Range', ''))
    if not byte_range or not any(byte_range.groups()) or request.method == 'HEAD':
        response = audio_response(path, download=False)
        response['Accept-Ranges'] = 'bytes'
        return response

    try:
        size = path.stat().st_size
    except FileNotFoundError as error:
        raise Http404 from error
    first, last = byte_range.groups()
    start = int(first) if first else max(0, size - int(last))
    end = min(int(last), size - 1) if first and last else size - 1
    if start > end:
        return HttpResponse(status=416, headers={'Content-Range': f'bytes */{size}'})
    length = end - start + 1
    return StreamingHttpResponse(
        audio_chunks(path, start, length),
        status=206,
        content_type='audio/mpeg',
        headers={
            'Accept-Ranges': 'bytes',
            'Content-Length': str(length),
            'Content-Range': f'bytes {start}-{end}/{size}',
        },
    )


@never_cache
@login_required
@require_safe
def download(request, slug):
    return audio_response(track_path(slug), download=True)
