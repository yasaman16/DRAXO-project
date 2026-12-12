(() => {
    if (location.hash || typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;

    const key = 'draxo-dragon-intro';
    try {
        if (sessionStorage.getItem(key)) return;
    } catch {
        return;
    }

    const root = document.documentElement;
    root.dataset.dragonIntro = 'pending';
    const pendingTimeout = setTimeout(() => delete root.dataset.dragonIntro, 2000);

    document.addEventListener('DOMContentLoaded', () => {
        clearTimeout(pendingTimeout);
        const intro = document.getElementById('dragon-intro');
        if (!intro || root.dataset.dragonIntro !== 'pending' || location.hash) {
            delete root.dataset.dragonIntro;
            return;
        }

        try {
            intro.showModal();
            sessionStorage.setItem(key, 'seen');
        } catch {
            if (intro.open) intro.close();
            delete root.dataset.dragonIntro;
            return;
        }

        root.dataset.dragonIntro = 'playing';
        const close = () => { if (intro.open) intro.close(); };
        const timeout = setTimeout(close, 2700);
        intro.querySelector('.dragon-intro-skip').addEventListener('click', close);
        intro.addEventListener('animationend', event => {
            if (event.target === intro) close();
        });
        intro.addEventListener('close', () => {
            clearTimeout(timeout);
            delete root.dataset.dragonIntro;
            window.removeEventListener('pagehide', close);
        }, {once: true});
        window.addEventListener('pagehide', close, {once: true});
    }, {once: true});
})();
