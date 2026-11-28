const pubgHero = document.querySelector('.game-pubg .hub-hero');
const pubgPointer = matchMedia('(pointer: fine) and (prefers-reduced-motion: no-preference)');

if (pubgHero) {
    function resetPubgParallax() {
        pubgHero.style.removeProperty('--pubg-x');
        pubgHero.style.removeProperty('--pubg-y');
    }

    pubgHero.addEventListener('pointermove', event => {
        if (!pubgPointer.matches || event.pointerType === 'touch') return;
        const bounds = pubgHero.getBoundingClientRect();
        pubgHero.style.setProperty('--pubg-x', (2 * (event.clientX - bounds.left) / bounds.width - 1).toFixed(3));
        pubgHero.style.setProperty('--pubg-y', (2 * (event.clientY - bounds.top) / bounds.height - 1).toFixed(3));
    });
    pubgHero.addEventListener('pointerleave', resetPubgParallax);
    pubgPointer.addEventListener('change', resetPubgParallax);
}
