for (const initialPanel of document.querySelectorAll('[data-in-place-tabs]')) {
    let panel = initialPanel;
    let pending;
    let currentQuery = location.search;
    const status = document.createElement('span');
    status.setAttribute('role', 'status');
    panel.after(status);

    async function update(url, clickedLink) {
        pending?.abort();
        const request = new AbortController();
        pending = request;
        panel.setAttribute('aria-busy', 'true');
        status.textContent = '';
        try {
            const response = await fetch(url, {signal: request.signal});
            if (!response.ok) throw new Error('Unable to load tab');
            const doc = new DOMParser().parseFromString(await response.text(), 'text/html');
            const replacement = doc.getElementById(panel.id);
            if (!replacement?.hasAttribute('data-in-place-tabs')) throw new Error('Tab panel missing');
            if (request.signal.aborted) return;

            const scrollY = window.scrollY;
            const listSelector = '.codm-picker-list, .gear-roster';
            const listScroll = panel.querySelector(listSelector)?.scrollTop;
            const restoreFocus = clickedLink && document.activeElement === clickedLink;
            panel.replaceWith(replacement);
            panel = replacement;
            const list = panel.querySelector(listSelector);
            if (list && listScroll !== undefined) list.scrollTop = listScroll;
            if (restoreFocus) {
                [...panel.querySelectorAll('[data-in-place-tab]')].find(link => link.href === url.href)
                    ?.focus({preventScroll: true});
            }
            if (clickedLink && url.href !== location.href) history.pushState(history.state, '', url);
            currentQuery = url.search;
            panel.dispatchEvent(new CustomEvent('in-place-tabs:updated', {bubbles: true}));
            if (window.scrollY !== scrollY) window.scrollTo({top: scrollY, behavior: 'instant'});
        } catch {
            if (!request.signal.aborted) status.textContent = 'بارگذاری انجام نشد. دوباره تلاش کن.';
        } finally {
            if (pending === request) {
                panel.removeAttribute('aria-busy');
                pending = undefined;
            }
        }
    }

    document.addEventListener('click', event => {
        const link = event.target.closest('[data-in-place-tab]');
        if (!link || !panel.contains(link) || event.defaultPrevented || event.button !== 0 ||
            event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        const url = new URL(link.href);
        if (url.origin !== location.origin || url.pathname !== location.pathname) return;
        event.preventDefault();
        update(url, link);
    });

    window.addEventListener('popstate', () => {
        if (location.search !== currentQuery) update(new URL(location.href));
        else pending?.abort();
    });
}
