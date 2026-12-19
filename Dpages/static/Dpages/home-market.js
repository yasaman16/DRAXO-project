function initializeMarket(panel) {
    if (!panel) return;
    const marketQuantity = panel.querySelector('#market-quantity');
    const marketTotal = panel.querySelector('#market-total');
    if (!marketQuantity || !marketTotal) return;

    const stepButtons = panel.querySelectorAll('[data-market-step]');
    const price = Number(marketQuantity.dataset.unitPrice);
    const format = new Intl.NumberFormat('fa-IR');
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    let totalAnimation;
    let previousTotal;

    const list = panel.querySelector('.market-pack-list');
    const selected = list?.querySelector('[aria-current]');
    if (selected) {
        const listBounds = list.getBoundingClientRect();
        const cardBounds = selected.getBoundingClientRect();
        if (cardBounds.top < listBounds.top) list.scrollTop += cardBounds.top - listBounds.top - 4;
        else if (cardBounds.bottom > listBounds.bottom) list.scrollTop += cardBounds.bottom - listBounds.bottom + 4;
    }

    function updateMarketTotal() {
        const quantity = marketQuantity.valueAsNumber;
        const valid = marketQuantity.validity.valid;
        marketTotal.value = valid ? format.format(quantity * price) : '—';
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
