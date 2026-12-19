const chat = document.querySelector('[data-support-chat]');
if (chat) {
    const panel = chat.querySelector('section');
    const launch = chat.querySelector('.support-launch');
    const log = chat.querySelector('[role="log"]');
    const form = chat.querySelector('form');
    const staff = chat.querySelector('[data-chat-staff]');
    const ticket = chat.querySelector('[data-chat-ticket]');
    const feedback = chat.querySelector('[data-chat-feedback]');
    let pending = false;
    let snapshot = '';

    async function update(data) {
        if (!form || pending || panel.hidden) return;
        pending = true;
        try {
            const response = await fetch(form.action, data ? {method: 'POST', body: data} : {});
            const result = await response.json();
            if (response.status === 401) {
                feedback.textContent = 'برای ادامه دوباره وارد حساب شو.';
                feedback.hidden = false;
                return;
            }
            if (!response.ok) throw new Error(result.error);
            const next = JSON.stringify(result.messages);
            if (next !== snapshot) {
                log.querySelectorAll('article').forEach(message => message.remove());
                for (const message of result.messages) {
                    const bubble = document.createElement('article');
                    const name = document.createElement('strong');
                    bubble.dataset.kind = message.kind;
                    name.textContent = message.name;
                    bubble.append(name, document.createTextNode(message.body));
                    log.append(bubble);
                }
                snapshot = next;
                log.scrollTop = log.scrollHeight;
            }
            chat.querySelector('[data-chat-status]').textContent = result.label;
            staff.hidden = !['new', 'closed'].includes(result.status);
            ticket.hidden = !result.url;
            if (result.url) ticket.href = result.url;
            feedback.hidden = true;
            if (data?.has('body') && form.elements.body.value === data.get('body')) form.reset();
        } catch (error) {
            feedback.textContent = error.message === 'پیام باید بین ۱ تا ۳۰۰۰ نویسه باشد.'
                ? error.message : 'ارتباط با پشتیبانی برقرار نشد. دوباره تلاش کن.';
            feedback.hidden = false;
        } finally {
            pending = false;
        }
    }

    function toggle(open) {
        panel.hidden = !open;
        launch.setAttribute('aria-expanded', String(open));
        if (open) {
            panel.querySelector('input[name="body"], .support-chat-login')?.focus();
            update();
        } else {
            launch.focus();
        }
    }

    launch.addEventListener('click', () => toggle(panel.hidden));
    chat.querySelector('[data-chat-close]').addEventListener('click', () => toggle(false));
    panel.addEventListener('keydown', event => {
        if (event.key === 'Escape') toggle(false);
    });
    form?.addEventListener('submit', event => {
        event.preventDefault();
        update(new FormData(form));
    });
    staff?.addEventListener('click', () => {
        const data = new FormData(form);
        data.delete('body');
        data.set('action', 'staff');
        update(data);
    });
    if (form) window.setInterval(() => update(), 4000);
    if (new URLSearchParams(location.search).get('chat') === 'open') toggle(true);
}
