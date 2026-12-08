import json
import logging
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.cache import cache


logger = logging.getLogger(__name__)

GUIDES = {
    'supercell': 'در تنظیمات بازی بخش Supercell ID را باز کنید. موقع ثبت سفارش، ایمیل متصل به حساب بازی را در فرم بسته وارد کنید.',
    'buy': 'در فروشگاه، بازی و بسته را انتخاب کنید. پس از ورود، تعداد و اطلاعات لازم را در فرم بسته وارد کنید. سپس سبد خرید را باز کنید و سفارش را بازبینی و ثبت کنید.',
    'tracking': 'در حساب کاربری، بخش پیگیری سفارش‌ها را باز کنید. شماره و وضعیت سفارش‌های ثبت‌شده در آن بخش نمایش داده می‌شود.',
}

HANDOFF_TERMS = (
    'مشکل', 'خطا', 'ناموفق', 'نرسید', 'نشد', 'نمی', 'اشتباه', 'لغو', 'بازگشت',
    'بازپرداخت', 'برداشت', 'تاخیر', 'تأخیر', 'رمز', 'هک', 'پشتیبان', 'سفارش من',
    'سفارشم', 'شماره سفارش', 'مشکلی', 'refund', 'failed', 'missing', 'human', '@',
)


def guide_topic(subject, body):
    text = f'{subject} {body}'.casefold().replace('\u200c', ' ').translate(str.maketrans('يك', 'یک'))
    text = ' '.join(text.split())
    if any(term in text for term in HANDOFF_TERMS) or any(char.isdecimal() for char in text):
        return None
    if ('سوپرسل' in text or 'supercell' in text) and any(word in text for word in ('کجا', 'پیدا', 'چیست', 'چطور')):
        return 'supercell'
    if any(phrase in text for phrase in ('روش خرید', 'مراحل خرید', 'چطور خرید', 'چگونه خرید', 'چطور سفارش', 'چگونه سفارش')):
        return 'buy'
    if any(phrase in text for phrase in ('روش پیگیری', 'چطور پیگیری', 'چگونه پیگیری', 'وضعیت سفارش را از کجا')):
        return 'tracking'
    return None


def ai_answer(topic):
    guide = GUIDES[topic]
    key = settings.SUPPORT_OPENAI_API_KEY
    if not key:
        return None

    cache_key = f'dsupport:guide:v1:{settings.SUPPORT_OPENAI_MODEL}:{topic}'
    if cached := cache.get(cache_key):
        return cached

    # Only public store guidance leaves DRAXO. User messages and order information stay in tickets.
    payload = {
        'model': settings.SUPPORT_OPENAI_MODEL,
        'instructions': (
            'You are the DRAXO store assistant. Rewrite only the supplied public guidance in friendly, concise Persian. '
            'Use plain text. Do not promise outcomes, request personal data, or invent steps.'
        ),
        'input': guide,
        'store': False,
        'max_output_tokens': 320,
    }
    request = Request(
        'https://api.openai.com/v1/responses', data=json.dumps(payload).encode('utf-8'),
        headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}, method='POST',
    )
    try:
        with urlopen(request, timeout=5) as response:
            data = json.load(response)
        if data.get('status') != 'completed':
            return None
        answer = '\n'.join(
            part['text'] for item in data['output'] if item['type'] == 'message'
            for part in item['content'] if part['type'] == 'output_text'
        ).strip()
    except (OSError, ValueError, KeyError, TypeError):
        logger.warning('Support AI reply unavailable for topic %s', topic)
        return None
    if 0 < len(answer) <= 1400:
        cache.set(cache_key, answer, timeout=86400)
        return answer
    return None
