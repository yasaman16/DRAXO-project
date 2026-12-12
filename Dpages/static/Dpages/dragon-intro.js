(() => {
    if (location.hash || typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;

    const root = document.documentElement;
    root.dataset.dragonIntro = 'pending';

    function showIntro() {
        const intro = document.getElementById('dragon-intro');
        const skip = intro?.querySelector('.dragon-intro-skip');
        if (!skip) return;
        observer.disconnect();
        clearTimeout(pendingTimeout);

        try {
            intro.showModal();
        } catch {
            delete root.dataset.dragonIntro;
            return;
        }
        root.dataset.dragonIntro = 'playing';
        const close = () => { if (intro.open) intro.close(); };
        skip.addEventListener('click', close);
        intro.addEventListener('close', () => {
            delete root.dataset.dragonIntro;
            window.removeEventListener('pagehide', close);
        }, {once: true});
        window.addEventListener('pagehide', close, {once: true});

        if (intro.hasAttribute('data-fire-seal')) {
            if (typeof initializeFireSeal === 'function') initializeFireSeal(intro, close);
            else close();
            return;
        }

        const roar = intro.querySelector('.dragon-intro-roar');
        const roarTimer = setTimeout(() => {
            if (!roar || !intro.open) return;
            roar.volume = .45;
            roar.play().catch(() => {});
        }, 180);
        const roarStopTimer = setTimeout(() => roar?.pause(), 1000);
        const timeout = setTimeout(close, 3900);
        intro.addEventListener('animationend', event => {
            if (event.target === intro) close();
        });
        intro.addEventListener('close', () => {
            clearTimeout(roarTimer);
            clearTimeout(roarStopTimer);
            roar?.pause();
            clearTimeout(timeout);
        }, {once: true});
    }

    const observer = new MutationObserver(showIntro);
    observer.observe(root, {childList: true, subtree: true});
    const pendingTimeout = setTimeout(() => {
        observer.disconnect();
        delete root.dataset.dragonIntro;
    }, 3500);
    showIntro();
})();
