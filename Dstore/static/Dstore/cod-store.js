(() => {
    const formatNumber = new Intl.NumberFormat('fa-IR', { maximumFractionDigits: 2 });
    const formatPrice = price => price == null ? '— تومان' : `${formatNumber.format(price)} تومان`;

    function bindQuantity(form, update) {
        const quantity = form.elements.quantity;
        const current = () => Math.min(99, Math.max(1, Number(quantity.value) || 1));
        form.querySelectorAll('[data-step]').forEach(button => {
            button.addEventListener('click', () => {
                quantity.value = Math.min(99, Math.max(1, current() + Number(button.dataset.step)));
                update(current());
            });
        });
        quantity.addEventListener('input', () => update(current()));
    }

    const detailForm = document.querySelector('[data-cod-detail-form]');
    if (detailForm) {
        const price = detailForm.dataset.price === '' ? null : Number(detailForm.dataset.price);
        const total = detailForm.querySelector('[data-cod-total]');
        const summaryQuantity = detailForm.querySelector('[data-cod-summary-quantity]');
        bindQuantity(detailForm, quantity => {
            total.textContent = formatPrice(price == null ? null : price * quantity);
            summaryQuantity.textContent = formatNumber.format(quantity);
        });
    }

    const store = document.querySelector('[data-cod-store]');
    if (!store) return;

    const comparing = store.dataset.mode === 'compare';
    const currency = store.dataset.currency || 'CP';
    const fireStore = store.hasAttribute('data-fire-store');
    const supercellStore = store.hasAttribute('data-supercell-store');
    const signedIn = store.hasAttribute('data-authenticated');
    const filters = store.querySelector('[data-cod-filters]');
    const searchForm = store.querySelector('[data-cod-search]');
    const search = searchForm.elements.q;
    const empty = store.querySelector('[data-cod-empty]');
    const more = store.querySelector('[data-cod-more]');
    const skinGalleryLink = store.querySelector('[data-skin-gallery-link]');
    const modeLink = store.querySelector('.cod-mode-switch');
    const drawer = store.querySelector('[data-cod-drawer]');
    const orderForm = drawer.querySelector('[data-cod-order]');
    const orderStatus = drawer.querySelector('[data-cod-order-status]');
    const title = drawer.querySelector('[data-cod-drawer-name]');
    const total = drawer.querySelector('[data-cod-total]');
    const submit = drawer.querySelector('[data-cod-submit]');
    const signIn = drawer.querySelector('[data-cod-sign-in]');
    const detailLink = drawer.querySelector('[data-cod-detail]');
    const productInputs = drawer.querySelector('[data-cod-order-products]');
    const playerRow = drawer.querySelector('[data-cod-player-row]');
    const delivery = drawer.querySelector('[data-cod-delivery]');
    const drawerImage = drawer.querySelector('.cod-drawer-banner img');
    const comparePanel = store.querySelector('[data-cod-compare]');
    const compareStatus = store.querySelector('[data-cod-compare-status]');
    const compareTable = store.querySelector('[data-cod-compare-table]');
    const buyPair = store.querySelector('[data-cod-buy-pair]');
    const clear = store.querySelector('[data-cod-clear]');
    const catalogPageSize = Number(store.dataset.pageSize) || (supercellStore ? 13 : 6);
    const pageSize = comparing ? 4 : catalogPageSize;
    const selection = new Set();
    let orderPrice = null;
    let filter = 'all';
    let limit = pageSize;

    function normalize(text) {
        return text.toLowerCase()
            .replace(/[۰-۹٠-٩]/g, digit => String(digit.charCodeAt(0) & 15))
            .replace(/[٬,‌]/g, '')
            .replace(/ي/g, 'ی')
            .replace(/ك/g, 'ک');
    }

    const cards = Array.from(store.querySelectorAll('[data-cod-card]'), node => {
        const { slug, kind, title: name, units, label, price, product, startingPrice, choices, subtitle } = node.dataset;
        return {
            node, slug, kind, name, units, product,
            price: price === '' ? null : Number(price),
            startingPrice: startingPrice ? Number(startingPrice) : null,
            unavailable: node.hasAttribute('data-unavailable'),
            giftCode: node.hasAttribute('data-gift-code'),
            image: node.querySelector('.cod-card-figure img').src,
            url: node.querySelector('[data-cod-buy]').href,
            button: node.querySelector('[data-cod-select]'),
            searchText: normalize([name, units, label, slug, choices, subtitle].join(' ')),
        };
    });

    function syncCatalog() {
        let matches = 0;
        let firstNewCard;
        const words = normalize(search.value).trim().split(/\s+/);
        for (const card of cards) {
            const matchesFilter = filter === 'all' || card.kind === filter;
            const show = matchesFilter && words.every(word => card.searchText.includes(word)) && ++matches <= limit;
            if (show && card.node.hidden && !firstNewCard) firstNewCard = card;
            card.node.hidden = !show;
        }
        empty.hidden = matches !== 0;
        const browsingSkins = skinGalleryLink && filter === 'skins';
        more.hidden = matches <= limit || browsingSkins;
        if (skinGalleryLink) skinGalleryLink.hidden = !browsingSkins && filter !== 'all';
        const modeUrl = new URL(modeLink.href);
        if (search.value.trim()) modeUrl.searchParams.set('q', search.value.trim());
        else modeUrl.searchParams.delete('q');
        modeLink.href = modeUrl;
        return firstNewCard;
    }

    function changeSearch() {
        limit = pageSize;
        syncCatalog();
    }

    function openDrawer(packages) {
        const purchasable = packages.every(card => card.product);
        orderForm.reset();
        orderPrice = purchasable ? packages.reduce((sum, card) => sum + card.price, 0) : null;
        total.textContent = formatPrice(orderPrice);
        title.textContent = packages.map(card => card.name).join(' و ');
        productInputs.replaceChildren();
        for (const card of packages) {
            if (!card.product) continue;
            const input = document.createElement('input');
            input.type = 'hidden';
            input.name = 'product_id';
            input.value = card.product;
            productInputs.append(input);
        }
        const uid = orderForm.elements.player_uid;
        const needsUid = packages.some(card => !card.giftCode);
        if (uid) uid.disabled = !purchasable || !signedIn || !needsUid;
        if (fireStore) {
            const includesGiftCode = packages.some(card => card.giftCode);
            playerRow.hidden = !needsUid;
            delivery.textContent = includesGiftCode
                ? (needsUid ? 'شارژ با آیدی و دریافت کد گیفت' : 'دریافت کد گیفت')
                : 'واریز مستقیم به حساب بازی';
        }
        if (fireStore || supercellStore) drawerImage.src = packages[0].image;
        const playerName = orderForm.elements.player_name;
        if (playerName) playerName.disabled = uid.disabled;
        const supercellEmail = orderForm.elements.supercell_email;
        if (supercellEmail) supercellEmail.disabled = !purchasable || !signedIn;
        submit.hidden = !signedIn && purchasable;
        submit.disabled = !purchasable;
        signIn.hidden = signedIn || !purchasable;
        if (!signIn.hidden) {
            const login = new URL(store.dataset.login, location.href);
            const returnUrl = new URL(location.href);
            returnUrl.searchParams.delete('package');
            packages.forEach(card => returnUrl.searchParams.append('package', card.slug));
            login.searchParams.set('next', returnUrl.pathname + returnUrl.search);
            signIn.href = login;
        }
        orderStatus.hidden = purchasable;
        orderStatus.textContent = packages.some(card => card.unavailable)
            ? 'این بسته فعلاً ناموجود است.'
            : 'قیمت و موجودی این بسته هنوز ثبت نشده است.';
        detailLink.hidden = packages.length !== 1;
        detailLink.href = packages[0].url;
        drawer.showModal();
    }

    function tableCell(row, tag, content) {
        const cell = document.createElement(tag);
        if (tag === 'th') cell.scope = row.parentElement.tagName === 'THEAD' ? 'col' : 'row';
        cell.textContent = content;
        row.append(cell);
        return cell;
    }

    function updateComparison(replacementMessage) {
        const selected = [...selection];
        const count = selected.length;
        for (const card of cards) card.button.setAttribute('aria-pressed', selection.has(card));
        compareStatus.textContent = replacementMessage ?? [
            'دو بسته را برای مقایسه انتخاب کن.',
            'یک بستهٔ دیگر برای مقایسه انتخاب کن.',
            'دو بسته برای مقایسه انتخاب شده‌اند.',
        ][count];
        buyPair.disabled = count !== 2 || selected.some(card => !card.product);
        clear.disabled = count === 0;
        compareTable.hidden = count === 0;
        if (!count) return;

        const table = document.createElement('table');
        const header = table.createTHead().insertRow();
        tableCell(header, 'th', 'مشخصات');
        for (const card of selected) {
            const cell = tableCell(header, 'th', card.units && !fireStore && !supercellStore ? `${card.units} ${currency}` : card.name);
            const remove = document.createElement('button');
            remove.type = 'button';
            remove.textContent = '×';
            remove.setAttribute('aria-label', `حذف ${card.name} از مقایسه`);
            remove.addEventListener('click', () => {
                selection.delete(card);
                updateComparison();
                (card.node.hidden ? search : card.button).focus();
            });
            cell.append(remove);
        }
        const body = table.createTBody();
        const rowData = [
            [currency === 'جم' ? 'تعداد جم' : currency === 'UC' ? 'مقدار یوسی' : 'مقدار سی‌پی', card => card.units || '—'],
            ['قیمت بسته', card => {
                if (card.unavailable) return 'ناموجود';
                if (card.startingPrice !== null) return `از ${formatPrice(card.startingPrice)}`;
                return formatPrice(card.price);
            }],
            ...(supercellStore ? [['قیمت هر جم', card =>
                card.kind === 'gems' && card.price !== null && card.units
                    ? formatPrice(card.price / Number(normalize(card.units)))
                    : '—',
            ]] : []),
            ['روش تحویل', card => supercellStore ? 'سوپرسل آیدی' : card.giftCode ? 'کد گیفت' : 'واریز به حساب بازی'],
        ];
        for (const [label, value] of rowData) {
            const row = body.insertRow();
            tableCell(row, 'th', label);
            selected.forEach(card => tableCell(row, 'td', value(card)));
        }
        compareTable.replaceChildren(table);
    }

    filters?.addEventListener('click', event => {
        const button = event.target.closest('[data-filter]');
        if (!button) return;
        filter = button.dataset.filter;
        filters.querySelectorAll('button').forEach(item => item.setAttribute('aria-pressed', item === button));
        changeSearch();
    });
    search.addEventListener('input', changeSearch);
    searchForm.addEventListener('submit', event => {
        event.preventDefault();
        changeSearch();
        const url = new URL(location.href);
        if (search.value.trim()) url.searchParams.set('q', search.value.trim());
        else url.searchParams.delete('q');
        history.replaceState(null, '', url);
    });
    more.addEventListener('click', () => {
        limit += pageSize;
        const firstNewCard = syncCatalog();
        if (firstNewCard) firstNewCard.node.querySelector('.cod-card-visual').focus();
    });

    if (comparing) {
        comparePanel.hidden = false;
        for (const card of cards) {
            card.node.querySelector('[data-cod-buy]').hidden = true;
            card.button.hidden = false;
            card.button.addEventListener('click', () => {
                if (selection.delete(card)) {
                    updateComparison();
                    return;
                }
                let replacementMessage;
                if (selection.size === 2) {
                    const [oldest] = selection;
                    selection.delete(oldest);
                    replacementMessage = `«${card.name}» جایگزین «${oldest.name}» شد.`;
                }
                selection.add(card);
                updateComparison(replacementMessage);
            });
        }
        clear.addEventListener('click', () => {
            selection.clear();
            updateComparison();
            search.focus();
        });
        buyPair.addEventListener('click', () => openDrawer([...selection]));
    } else if (!store.hasAttribute('data-detail-purchase') && typeof drawer.showModal === 'function') {
        for (const card of cards) {
            if (supercellStore && !card.product) continue;
            const buy = card.node.querySelector('[data-cod-buy]');
            buy.setAttribute('aria-haspopup', 'dialog');
            buy.addEventListener('click', event => {
                if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
                event.preventDefault();
                openDrawer([card]);
            });
        }
    }

    bindQuantity(orderForm, quantity => {
        total.textContent = formatPrice(orderPrice == null ? null : orderPrice * quantity);
    });
    drawer.querySelector('[data-cod-close]').addEventListener('click', () => drawer.close());
    drawer.addEventListener('click', event => {
        if (event.target === drawer) drawer.close();
    });

    store.classList.add('cod-interactive');
    if (filters) filters.hidden = false;
    syncCatalog();

    const reopened = JSON.parse(document.getElementById('cod-opened-packages').textContent);
    const packages = reopened.map(slug => cards.find(card => card.slug === slug))
        .filter(card => card && (!supercellStore || card.product));
    if (packages.length && typeof drawer.showModal === 'function') {
        if (comparing) {
            packages.forEach(card => selection.add(card));
            updateComparison();
        }
        openDrawer(packages);
        const url = new URL(location.href);
        url.searchParams.delete('package');
        history.replaceState(null, '', url);
    }
})();
