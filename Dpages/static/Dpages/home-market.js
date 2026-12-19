function initializeMarket(panel) {
    if (!panel) return;
    for (const selector of ['.pack-game-links', '.market-pack-list']) {
        const list = panel.querySelector(selector);
        const selected = list?.querySelector('[aria-current]');
        if (!selected) continue;
        const listBounds = list.getBoundingClientRect();
        const cardBounds = selected.getBoundingClientRect();
        if (cardBounds.top < listBounds.top) list.scrollTop += cardBounds.top - listBounds.top - 4;
        else if (cardBounds.bottom > listBounds.bottom) list.scrollTop += cardBounds.bottom - listBounds.bottom + 4;
        if (cardBounds.left < listBounds.left) list.scrollLeft += cardBounds.left - listBounds.left - 4;
        else if (cardBounds.right > listBounds.right) list.scrollLeft += cardBounds.right - listBounds.right + 4;
    }

    const marketQuantity = panel.querySelector('#market-quantity');
    const marketTotal = panel.querySelector('#market-total');
    if (!marketQuantity || !marketTotal) return;

    const stepButtons = panel.querySelectorAll('[data-market-step]');
    const price = Number(marketQuantity.dataset.unitPrice);
    const format = new Intl.NumberFormat('fa-IR');
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    let totalAnimation;
    let previousTotal;

    function updateMarketTotal() {
        const quantity = marketQuantity.valueAsNumber;
        const valid = marketQuantity.validity.valid;
        const total = valid ? format.format(quantity * price) : '\u2014';
        marketTotal.value = total;
        if (previousTotal !== undefined && total !== previousTotal && !motion.matches) {
            totalAnimation?.cancel();
            totalAnimation = marketTotal.animate([
                { transform: 'translateY(4px)', opacity: .55 },
                { transform: 'translateY(0)', opacity: 1 },
            ], { duration: 230, easing: 'ease-out' });
        }
        previousTotal = total;
        for (const button of stepButtons) {
            const limit = Number(button.dataset.marketStep) < 0 ? marketQuantity.min : marketQuantity.max;
            button.disabled = valid && quantity === Number(limit);
        }
    }

    for (const button of stepButtons) {
        button.hidden = false;
        button.addEventListener('click', () => {
            if (!marketQuantity.validity.valid) {
                marketQuantity.value = marketQuantity.min;
            } else {
                marketQuantity.stepUp(Number(button.dataset.marketStep));
            }
            updateMarketTotal();
        });
    }
    marketQuantity.addEventListener('input', updateMarketTotal);
    marketTotal.closest('p').hidden = false;
    updateMarketTotal();
}

initializeMarket(document.getElementById('packs'));
document.addEventListener('in-place-tabs:updated', event => {
    if (event.target.id === 'packs') initializeMarket(event.target);
});
