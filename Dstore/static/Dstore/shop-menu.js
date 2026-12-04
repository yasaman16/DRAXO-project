(() => {
    const menu = document.querySelector('#shop-menu');
    if (!menu) return;

    const trigger = menu.querySelector('summary');
    function openMenu() {
        menu.open = true;
        document.querySelector('.game-dropdown[open]')?.removeAttribute('open');
    }

    trigger.addEventListener('wheel', openMenu, { passive: true });

    document.addEventListener('pointerdown', event => {
        if (!menu.contains(event.target)) menu.open = false;
    });

    document.addEventListener('keydown', event => {
        if (event.key === 'Escape' && menu.open) {
            menu.open = false;
            trigger.focus();
        }
    });
})();
