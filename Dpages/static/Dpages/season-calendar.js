const month = document.querySelector('#iran-month');
if (month) {
    const persian = new Intl.DateTimeFormat('fa-IR-u-ca-persian-nu-latn', {
        timeZone: 'Asia/Tehran', year: 'numeric', month: 'numeric', day: 'numeric',
    });
    const label = new Intl.DateTimeFormat('fa-IR-u-ca-persian', {
        timeZone: 'Asia/Tehran', year: 'numeric', month: 'long',
    });
    const gregorian = new Intl.DateTimeFormat('en-CA', {
        timeZone: 'Asia/Tehran', year: 'numeric', month: '2-digit', day: '2-digit',
    });
    const numeral = new Intl.NumberFormat('fa-IR');
    const days = (date, offset) => new Date(date.getTime() + offset * 86400000);
    const parts = (formatter, date) => Object.fromEntries(
        formatter.formatToParts(date).map(({type, value}) => [type, value]),
    );
    const iso = date => {
        const {year, month, day} = parts(gregorian, date);
        return [year, month, day].join('-');
    };
    const today = new Date(iso(new Date()) + 'T12:00:00Z');
    let first = days(today, 1 - Number(parts(persian, today).day));
    const entries = Array.from(document.querySelectorAll('[data-calendar-start]'));
    const grid = month.querySelector('tbody');
    function render() {
        month.querySelector('caption').textContent = label.format(first);
        grid.replaceChildren();
        const offset = (first.getUTCDay() + 1) % 7;
        const firstMonth = parts(persian, first).month;
        let row;
        for (let index = 0; index < 42; index++) {
            const date = days(first, index - offset);
            const {month: currentMonth, day} = parts(persian, date);
            if (index % 7 === 0) {
                if (index > 0 && currentMonth !== firstMonth) break;
                row = grid.insertRow();
            }
            const cell = row.insertCell();
            if (index < offset || currentMonth !== firstMonth) continue;
            const key = iso(date);
            cell.textContent = numeral.format(Number(day));
            if (key === iso(today)) cell.setAttribute('aria-current', 'date');
            for (const entry of entries) {
                if (key < entry.dataset.calendarStart || key > (entry.dataset.calendarEnd || entry.dataset.calendarStart)) continue;
                const marker = document.createElement('a');
                marker.href = '#' + entry.id;
                marker.className = entry.dataset.calendarKind === 'discount' ? 'month-mark discount-mark' : 'month-mark event-mark';
                marker.title = entry.dataset.calendarTitle;
                marker.setAttribute('aria-label', entry.dataset.calendarTitle);
                cell.append(marker);
            }
        }
    }
    month.querySelectorAll('[data-month-step]').forEach(button => {
        button.addEventListener('click', () => {
            const offset = Number(button.dataset.monthStep);
            const probe = offset < 0 ? days(first, -1) : days(first, 32);
            first = days(probe, 1 - Number(parts(persian, probe).day));
            render();
        });
    });
    render();
}
