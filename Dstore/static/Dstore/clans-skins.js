(() => {
    const categories = [...document.querySelectorAll('[data-clans-hero-nav] a')];
    const groups = [...document.querySelectorAll('[data-clans-hero-group]')];

    function updateCategory() {
        const active = categories.find(link => link.hash === window.location.hash) ?? categories[0];
        if (!active) return;

        for (const link of categories) {
            if (link === active) link.setAttribute('aria-current', 'true');
            else link.removeAttribute('aria-current');
        }
        for (const group of groups) {
            group.hidden = active !== categories[0] && active.hash !== `#${group.id}`;
        }
    }

    window.addEventListener('hashchange', updateCategory);
    updateCategory();

    if (!('IntersectionObserver' in window)) return;
    const observer = new IntersectionObserver(entries => {
        for (const { target, isIntersecting } of entries) {
            target.toggleAttribute('data-skin-visible', isIntersecting);
        }
    });
    document.querySelectorAll('[data-skin-motion]').forEach(item => observer.observe(item));
})();
