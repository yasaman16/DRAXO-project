const fireHero = document.querySelector('.game-fire .hub-hero');
const fireParallax = matchMedia('(pointer: fine) and (prefers-reduced-motion: no-preference)');

if (fireHero) {
    const resetFireParallax = () => {
        fireHero.style.removeProperty('--fire-x');
        fireHero.style.removeProperty('--fire-y');
    };

    fireHero.addEventListener('pointermove', event => {
        if (!fireParallax.matches || event.pointerType === 'touch') return;
        const bounds = fireHero.getBoundingClientRect();
        fireHero.style.setProperty('--fire-x', (event.clientX - bounds.left) / bounds.width - 0.5);
        fireHero.style.setProperty('--fire-y', (event.clientY - bounds.top) / bounds.height - 0.5);
    });
    fireHero.addEventListener('pointerleave', resetFireParallax);
    fireParallax.addEventListener('change', resetFireParallax);
}
