const eventsPanel = document.querySelector('.storefront #events');

if (eventsPanel) {
    const canTilt = matchMedia('(pointer: fine) and (prefers-reduced-motion: no-preference)');
    const resetTilt = () => {
        eventsPanel.style.removeProperty('--events-x');
        eventsPanel.style.removeProperty('--events-y');
    };

    eventsPanel.addEventListener('pointermove', event => {
        if (!canTilt.matches || event.pointerType === 'touch') return;
        const bounds = eventsPanel.getBoundingClientRect();
        eventsPanel.style.setProperty('--events-x', (event.clientX - bounds.left) / bounds.width - .5);
        eventsPanel.style.setProperty('--events-y', (event.clientY - bounds.top) / bounds.height - .5);
    });
    eventsPanel.addEventListener('pointerleave', resetTilt);
    canTilt.addEventListener('change', resetTilt);
}
