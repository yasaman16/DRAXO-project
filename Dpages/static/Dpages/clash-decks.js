const analysisSource = document.getElementById('royale-analysis-cards');
const cardProfiles = analysisSource ? JSON.parse(analysisSource.textContent) : {};
const builderCardButtons = Array.from(document.querySelectorAll('.deck-card-pool [data-card-key]'));

function normalizeCardQuery(value) {
    return value.trim().toLowerCase().replace(/ي/g, 'ی').replace(/ك/g, 'ک').replace(/‌/g, ' ');
}

function renderInsights(target, keys, detailed = false) {
    const profiles = keys.map(key => cardProfiles[key]).filter(Boolean);
    const complete = profiles.length === 8;
    const count = trait => profiles.filter(profile => profile.traits.includes(trait)).length;
    const findings = [];
    const add = (good, label) => findings.push({ good, label });
    const air = count('air');
    const attack = count('attack');
    const tank = count('tank');
    const splash = count('splash');
    const reset = count('reset');
    const smallSpell = count('small_spell');
    const heavySpell = count('heavy_spell');

    if (air >= 2) add(true, 'چند پاسخ برای تهدید هوایی');
    else if (complete) add(false, air ? 'دفاع هوایی به یک کارت وابسته‌ست' : 'کارت دفاع هوایی شناسایی نشد');
    if (tank) add(true, 'پاسخ به نیروهای سنگین');
    else if (complete) add(false, 'ضدتانک تخصصی شناسایی نشد');
    if (splash >= 2) add(true, 'پوشش پخشی برای دسته‌ها');
    else if (complete) add(false, 'پوشش پخشی محدود');
    if (detailed && attack) add(true, `تهدیدهای اصلی برج: ${attack}`);
    else if (attack > 1) add(true, 'چند راه برای فشار به برج');
    if (complete && !attack) add(false, 'کارت اصلی برای فشار به برج شناسایی نشد');
    if (smallSpell && heavySpell) add(true, 'طلسم سبک و سنگین دارد');
    if (complete && !smallSpell) add(false, 'طلسم سبکِ ضربه‌زن ندارد');
    if (complete && !heavySpell) add(false, 'طلسم سنگینِ ضربه‌زن ندارد');
    if (detailed && reset) add(true, 'می‌تواند حملهٔ شارژی را قطع کند');
    if (complete && profiles.every(profile => profile.cost === null || profile.cost > 2)) {
        add(false, 'کارت ۱ یا ۲ اکسیری ندارد');
    }

    const items = findings.map(({ good, label }) => {
        const item = document.createElement('li');
        item.className = good ? 'insight-good' : 'insight-risk';
        const mark = document.createElement('span');
        mark.setAttribute('aria-hidden', 'true');
        mark.textContent = good ? '✓' : '×';
        item.append(mark, label);
        return item;
    });
    target.replaceChildren(...items);
    target.hidden = items.length === 0;
}

for (const list of document.querySelectorAll('[data-royale-insights]')) {
    renderInsights(list, list.dataset.royaleInsights.split(',').filter(Boolean));
}

const movingDeck = document.querySelector('[data-royale-motion]');
if (movingDeck) {
    const motion = matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');
    movingDeck.addEventListener('pointermove', event => {
        if (!motion.matches || event.pointerType === 'touch') return;
        const bounds = movingDeck.getBoundingClientRect();
        const x = (event.clientX - bounds.left) / bounds.width - .5;
        const y = (event.clientY - bounds.top) / bounds.height - .5;
        movingDeck.style.setProperty('--deck-x', `${x * 9}px`);
        movingDeck.style.setProperty('--deck-y', `${y * 7}px`);
    });
    movingDeck.addEventListener('pointerleave', () => {
        movingDeck.style.removeProperty('--deck-x');
        movingDeck.style.removeProperty('--deck-y');
    });
}

const builder = document.querySelector('[data-deck-builder]');

if (builder) {
    const format = new Intl.NumberFormat('fa-IR');
    const decimal = new Intl.NumberFormat('fa-IR', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    const selection = builder.querySelector('[data-deck-selection]');
    const status = builder.querySelector('[data-deck-status]');
    const copy = builder.querySelector('[data-deck-copy]');
    const clear = builder.querySelector('[data-deck-clear]');
    const query = builder.querySelector('[data-card-query]');
    const empty = builder.querySelector('[data-card-empty]');
    const analysis = builder.querySelector('[data-deck-analysis]');
    const analysisEmpty = builder.querySelector('[data-deck-analysis-empty]');
    const cardButtons = builderCardButtons;
    const cards = new Map(cardButtons.map(button => [button.dataset.cardKey, button]));
    const selected = new Set(JSON.parse(document.getElementById('royale-selected-cards').textContent));
    const maximum = 8;

    function validForms(lineup) {
        const evolutions = lineup.filter(card => card.dataset.cardForm === 'evo').length;
        const champions = lineup.filter(card => card.dataset.cardChampion === 'true').length;
        const heroes = lineup.filter(card => card.dataset.cardForm === 'hero').length;
        return evolutions <= 2 && champions <= 1 && heroes + champions <= 2 && evolutions + champions + heroes <= 3;
    }

    function renderDeck(focusKey) {
        const lineup = Array.from(selected, key => cards.get(key));
        const tiles = document.createDocumentFragment();
        for (const card of lineup) {
            const tile = document.createElement('li');
            const button = card.cloneNode(true);
            button.removeAttribute('aria-pressed');
            button.setAttribute('aria-label', `حذف ${card.dataset.cardLabel} از دک`);
            tile.append(button);
            tiles.append(tile);
        }
        for (let index = lineup.length; index < maximum; index += 1) {
            const tile = document.createElement('li');
            tile.className = 'deck-vacant';
            tile.setAttribute('aria-hidden', 'true');
            tile.textContent = '+';
            tiles.append(tile);
        }
        selection.replaceChildren(tiles);
        for (const card of cardButtons) {
            card.setAttribute('aria-pressed', String(selected.has(card.dataset.cardKey)));
        }

        const isComplete = lineup.length === maximum;
        const fixedCosts = lineup.every(card => card.dataset.cardCost !== '');
        renderInsights(analysis, Array.from(selected), true);
        analysisEmpty.hidden = !analysis.hidden;
        status.textContent = `${format.format(lineup.length)} از ۸ کارت`;
        if (lineup.length && fixedCosts) {
            const costs = lineup.map(card => Number(card.dataset.cardCost)).sort((first, second) => first - second);
            const total = costs.reduce((sum, cost) => sum + cost, 0);
            status.textContent += ` · میانگین اکسیر ${decimal.format(total / costs.length)}`;
            if (isComplete) {
                const cycle = costs.slice(0, 4).reduce((sum, cost) => sum + cost, 0);
                status.textContent += ` · چرخهٔ ۴ کارت ${format.format(cycle)}`;
            }
        } else if (lineup.length) {
            status.textContent += ' · هزینهٔ اکسیر این دک متغیره';
        }

        clear.disabled = !lineup.length;
        copy.hidden = !isComplete;
        if (isComplete) {
            const ids = lineup.map(card => card.dataset.cardId).join(';');
            const params = new URLSearchParams({ 'clashroyale://copyDeck?deck': ids });
            copy.href = `https://link.clashroyale.com/en?${params}`;
        } else {
            copy.removeAttribute('href');
        }
        if (focusKey) {
            const original = cards.get(focusKey);
            (original.closest('li').hidden ? query : original).focus();
        }
    }

    builder.addEventListener('click', event => {
        const button = event.target.closest('[data-card-key]');
        if (!button) return;
        const key = button.dataset.cardKey;
        const original = cards.get(key);
        const previousForm = Array.from(selected).find(
            id => cards.get(id).dataset.cardBase === original.dataset.cardBase,
        );
        if (selected.has(key)) {
            selected.delete(key);
        } else if (selected.size < maximum || previousForm) {
            const nextLineup = Array.from(selected).filter(id => id !== previousForm).map(id => cards.get(id));
            if (!validForms([...nextLineup, original])) {
                status.textContent = 'جایگاه ویژه پره. اول یکی از کارت‌های تکامل، هیرو یا چمپیون رو بردار.';
                return;
            }
            if (previousForm) selected.delete(previousForm);
            selected.add(key);
        } else {
            status.textContent = 'دک پره. اول یکی از هشت کارت رو بردار.';
            return;
        }
        renderDeck(selection.contains(button) ? key : null);
    });

    clear.addEventListener('click', () => {
        selected.clear();
        renderDeck();
        query.focus();
    });

    query.addEventListener('input', () => {
        const term = normalizeCardQuery(query.value);
        let visible = 0;
        for (const button of cardButtons) {
            const haystack = normalizeCardQuery(`${button.dataset.cardLabel} ${button.dataset.cardName} ${button.dataset.cardFormLabel}`);
            const matches = haystack.includes(term);
            button.closest('li').hidden = !matches;
            if (matches) visible += 1;
        }
        empty.hidden = visible > 0;
    });

    renderDeck();
}

const finder = document.querySelector('[data-deck-finder]');
if (finder) {
    const query = finder.querySelector('[data-finder-query]');
    const suggestions = finder.querySelector('[data-finder-suggestions]');
    const inputs = finder.querySelector('[data-finder-inputs]');
    const empty = finder.querySelector('[data-finder-empty]');
    const lists = {
        include: finder.querySelector('[data-finder-list="include"]'),
        exclude: finder.querySelector('[data-finder-list="exclude"]'),
    };
    const initial = JSON.parse(document.getElementById('royale-finder-selected').textContent);
    const selected = { include: new Set(initial.include), exclude: new Set(initial.exclude) };
    const baseCards = new Map(
        builderCardButtons.filter(button => !button.dataset.cardForm).map(button => [button.dataset.cardKey, button]),
    );
    const samples = ['hog-rider', 'graveyard', 'fireball', 'valkyrie', 'balloon', 'cannon', 'the-log', 'skeletons'];

    function chip(key, removeFrom) {
        const source = baseCards.get(key);
        const button = document.createElement('button');
        button.className = 'finder-chip';
        button.type = 'button';
        button.dataset.finderKey = key;
        const image = source.querySelector('img')?.cloneNode();
        if (image) button.append(image);
        button.append(source.dataset.cardLabel);
        if (removeFrom) {
            button.dataset.removeFrom = removeFrom;
            button.append(' ×');
            button.setAttribute('aria-label', `حذف ${source.dataset.cardLabel} از فیلتر`);
        }
        return button;
    }

    function renderSuggestions() {
        const term = normalizeCardQuery(query.value);
        const keys = term ? Array.from(baseCards).filter(([, card]) => (
            normalizeCardQuery(`${card.dataset.cardLabel} ${card.dataset.cardName}`).includes(term)
        )).map(([key]) => key).slice(0, 10) : samples;
        suggestions.replaceChildren(...keys.map(key => chip(key)));
        empty.hidden = keys.length > 0;
    }

    function renderFilters() {
        const descriptors = [];
        for (const [mode, list] of Object.entries(lists)) {
            const keys = Array.from(selected[mode]);
            list.replaceChildren(...keys.map(key => chip(key, mode)));
            if (!keys.length) list.textContent = '—';
            for (const key of keys) {
                const input = document.createElement('input');
                input.type = 'hidden';
                input.name = mode;
                input.value = key;
                descriptors.push(input);
            }
        }
        inputs.replaceChildren(...descriptors);
    }

    finder.addEventListener('click', event => {
        const button = event.target.closest('[data-finder-key]');
        if (!button) return;
        const key = button.dataset.finderKey;
        if (button.dataset.removeFrom) {
            selected[button.dataset.removeFrom].delete(key);
        } else {
            const mode = finder.querySelector('[name="finder-mode"]:checked').value;
            selected[mode === 'include' ? 'exclude' : 'include'].delete(key);
            selected[mode].add(key);
            query.value = '';
            renderSuggestions();
        }
        renderFilters();
        query.focus();
    });
    query.addEventListener('input', renderSuggestions);
    renderSuggestions();
    renderFilters();
}
