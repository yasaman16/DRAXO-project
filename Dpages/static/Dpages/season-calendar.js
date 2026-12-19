{
    const map = document.querySelector('.month-map');
    if (map) {
        const timeZone = 'Asia/Tehran';
        const tehranDate = new Intl.DateTimeFormat('en-CA-u-ca-gregory-nu-latn', {
            timeZone, year: 'numeric', month: '2-digit', day: '2-digit',
        });
        const gregorianMonth = new Intl.DateTimeFormat('fa-IR-u-ca-gregory', {
            timeZone, month: 'long', year: 'numeric',
        });
        const persianMonth = new Intl.DateTimeFormat('fa-IR-u-ca-persian', {
            timeZone, month: 'long', year: 'numeric',
        });
        const persianDay = new Intl.DateTimeFormat('fa-IR-u-ca-persian', {timeZone, day: 'numeric'});
        const numeral = new Intl.NumberFormat('fa-IR');
        const parts = (formatter, date) => Object.fromEntries(
            formatter.formatToParts(date).map(({type, value}) => [type, value]),
        );
        const localKey = date => {
            const {year, month, day} = parts(tehranDate, date);
            return [year, month, day].join('-');
        };
        const todayKey = localKey(new Date());
        const [year, month] = todayKey.split('-').map(Number);
        const dateAt = (offset, day) => new Date(Date.UTC(year, month - 1 + offset, day, 12));
        const eventKey = value => value.length === 10 ? value : localKey(new Date(value));
        const entries = Array.from(map.querySelector('template').content.querySelectorAll('a'), link => ({
            link,
            start: eventKey(link.dataset.start),
            end: eventKey(link.dataset.end || link.dataset.start),
        }));
        const grid = map.querySelector('tbody');
        const buttons = map.querySelectorAll('[data-month-offset]');

        function sampleEntries(offset, days) {
            const seed = map.dataset.game + dateAt(offset, 1).toISOString();
            let state = 0;
            for (const character of seed) state = Math.imul(31, state) + character.charCodeAt(0) | 0;
            const pick = limit => {
                state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
                return Math.floor(state / 4294967296 * limit);
            };
            const schedule = [
                ['season', 'شروع فصل'],
                ['event', 'چالش هفتگی'],
                ['discount', 'تخفیف بسته‌های بازی'],
                ['event', 'جشنوارهٔ امتیاز'],
                ['discount', 'پیشنهاد ویژهٔ فروشگاه'],
                ['event', 'مسابقهٔ آخر هفته'],
                ['discount', 'تخفیف پایان ماه'],
            ];
            function sample(kind, title, day, duration) {
                const marker = document.createElement('span');
                marker.dataset.kind = kind;
                marker.textContent = title + ' (نمونه)';
                return {
                    link: marker,
                    start: dateAt(offset, Math.max(1, day)).toISOString().slice(0, 10),
                    end: dateAt(offset, Math.min(days, day + duration - 1)).toISOString().slice(0, 10),
                };
            }
            const samples = schedule.map(([kind, title], index) =>
                sample(kind, title, 1 + index * 4 + pick(3), kind === 'season' ? 1 : 2 + pick(3)),
            );
            if (map.dataset.game === 'call-of-duty-mobile') {
                for (let day = -4; day <= days; day++) {
                    if (dateAt(offset, day).getUTCDay() === 2) {
                        samples.unshift(sample('clan', 'کلن وارز', day, 6));
                    }
                }
            }
            return samples;
        }

        function renderBars(week, monthEntries) {
            const lanes = [];
            for (const {start, end, link} of monthEntries) {
                const first = week.findIndex(({key}) => key >= start && key <= end);
                if (first === -1) continue;

                const last = week.findLastIndex(({key}) => key >= start && key <= end);
                const segment = week.slice(first, last + 1);
                let lane = lanes.findIndex(used => segment.every(({key}) => !used.has(key)));
                if (lane === -1) {
                    lane = lanes.length;
                    lanes.push(new Set());
                }
                segment.forEach(({key}) => lanes[lane].add(key));

                const bar = link.cloneNode(true);
                bar.className = 'month-map-bar month-map-' + link.dataset.kind;
                bar.title = link.textContent;
                bar.style.setProperty('--span', segment.length);
                bar.style.setProperty('--lane', lane);
                segment[0].cell.append(bar);
            }
            if (week.length) week[0].cell.parentElement.style.setProperty('--lanes', lanes.length);
        }

        function render(offset) {
            const first = dateAt(offset, 1);
            const last = dateAt(offset + 1, 0);
            const start = parts(persianMonth, first);
            const end = parts(persianMonth, last);
            map.querySelector('#month-map-title').textContent = gregorianMonth.format(first);
            map.querySelector('#month-map-persian').textContent = start.year !== end.year
                ? persianMonth.format(first) + ' و ' + persianMonth.format(last)
                : start.month + ' و ' + end.month + ' ' + end.year;
            buttons.forEach(button => button.setAttribute('aria-pressed', Number(button.dataset.monthOffset) === offset));

            grid.replaceChildren();
            const blanks = (first.getUTCDay() + 1) % 7;
            const days = last.getUTCDate();
            const monthEntries = [...entries, ...sampleEntries(offset, days)];
            for (let weekStart = 1 - blanks; weekStart <= days; weekStart += 7) {
                const row = grid.insertRow();
                const week = [];
                for (let day = weekStart; day < weekStart + 7; day++) {
                    const cell = row.insertCell();
                    if (day < 1 || day > days) continue;
                    const date = dateAt(offset, day);
                    const key = date.toISOString().slice(0, 10);
                    const time = document.createElement('time');
                    time.dateTime = key;
                    const primary = document.createElement('strong');
                    primary.textContent = numeral.format(day);
                    const secondary = document.createElement('small');
                    secondary.textContent = persianDay.format(date);
                    time.append(primary, secondary);
                    if (key === todayKey) {
                        cell.setAttribute('aria-current', 'date');
                        const badge = document.createElement('span');
                        badge.className = 'month-map-badge';
                        badge.textContent = 'امروز';
                        time.append(badge);
                    }
                    cell.append(time);
                    week.push({cell, key});
                }
                renderBars(week, monthEntries);
            }
        }

        buttons.forEach(button => button.addEventListener('click', () => render(Number(button.dataset.monthOffset))));
        render(0);
        map.querySelector('.month-map-panel').hidden = false;
    }
}
