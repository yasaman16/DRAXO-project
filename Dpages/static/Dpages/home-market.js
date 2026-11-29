const marketQuantity = document.getElementById('market-quantity');
const marketTotal = document.getElementById('market-total');

if (marketQuantity && marketTotal) {
    const stepButtons = document.querySelectorAll('[data-market-step]');
    const price = Number(marketQuantity.dataset.unitPrice);
    const format = new Intl.NumberFormat('fa-IR');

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
