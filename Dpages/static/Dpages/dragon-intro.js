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

        if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
            const flames = intro.querySelector('.dragon-intro-flames');
            for (let index = 0; index < 16; index += 1) {
                const flame = document.createElement('span');
                flame.style.setProperty('--flame-position', `${(index + .5) * 100 / 16}%`);
                flame.style.setProperty('--flame-size', .68 + (index * 7 % 11) * .075);
                flame.style.setProperty('--flame-lean', `${index % 2 ? 18 : -16}deg`);
                flame.style.setProperty('--flame-delay', `${1290 + index * 42}ms`);
                flame.style.setProperty('--flame-speed', `${470 + (index * 43 % 290)}ms`);
                flames.append(flame);
            }
        }
        const roar = intro.querySelector('.dragon-intro-roar');
        const roarTimer = setTimeout(() => {
            if (!roar || !intro.open) return;
            roar.volume = .45;
            roar.play().catch(() => {});
        }, 380);
        const timeout = setTimeout(close, 3900);
        intro.addEventListener('animationend', event => {
            if (event.target === intro) close();
        });
        intro.addEventListener('close', () => {
            clearTimeout(roarTimer);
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
