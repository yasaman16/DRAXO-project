(() => {
    const thread = document.querySelector('[data-ticket-thread]');
    if (!thread) return;

    let conversation = thread.querySelector('[data-ticket-conversation]');
    const reply = thread.querySelector('[data-ticket-reply]');
    const handoff = thread.querySelector('[data-ticket-handoff]');
    const url = new URL(location.href);
    url.searchParams.set('fragment', 'conversation');

    async function refresh() {
        if (conversation.dataset.status === 'closed') return;
        try {
            if (!document.hidden) {
                const response = await fetch(url, {redirect: 'error'});
                if (response.ok) {
                    const template = document.createElement('template');
                    template.innerHTML = await response.text();
                    const updated = template.content.querySelector('[data-ticket-conversation]');
                    if (updated && updated.dataset.revision !== conversation.dataset.revision) {
                        conversation.replaceWith(updated);
                        conversation = updated;
                        if (reply) reply.hidden = updated.dataset.status === 'closed';
                        if (handoff) handoff.hidden = ['waiting', 'closed'].includes(updated.dataset.status);
                    }
                }
            }
        } catch {
            // The thread remains usable while a refresh is unavailable.
        }
        window.setTimeout(refresh, 12000);
    }

    window.setTimeout(refresh, 12000);
})();
