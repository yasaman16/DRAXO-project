const eventHero = document.querySelector('[data-event-hero]');
const eventMotion = matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');

const burst = document.querySelector('[data-event-burst]');
if (burst && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const compact = matchMedia('(max-width: 620px)').matches;
    const count = compact ? 12 : 24;
    for (let index = 0; index < count; index += 1) {
        const spark = document.createElement('span');
        const angle = index * 2.39996;
        const radius = (compact ? 72 : 145) * (.55 + Math.random() * .65);
        spark.style.setProperty('--spark-x', `${Math.cos(angle) * radius}px`);
        spark.style.setProperty('--spark-y', `${Math.sin(angle) * radius}px`);
        spark.style.setProperty('--spark-angle', `${angle}rad`);
        spark.style.animationDelay = `${index % 5 * 18}ms`;
        burst.append(spark);
    }
    burst.classList.add('is-playing');
    eventHero.classList.add('event-arrival');
    setTimeout(() => burst.replaceChildren(), 1150);

    const schedule = document.querySelector('.event-schedule');
    if (schedule.querySelector('[data-next-event], [data-open-registration]')) {
        const observer = new IntersectionObserver(([entry]) => {
            if (!entry.isIntersecting) return;
            schedule.classList.add('event-schedule-arrival');
            observer.disconnect();
        });
        observer.observe(schedule.querySelector('[data-next-event], [data-open-registration]'));
    }
}

eventHero?.addEventListener('pointermove', (event) => {
    if (!eventMotion.matches || event.pointerType === 'touch') return;
    const bounds = eventHero.getBoundingClientRect();
    eventHero.style.setProperty('--yaw', `${(event.clientX - bounds.left) / bounds.width * 14 - 7}deg`);
    eventHero.style.setProperty('--pitch', `${7 - (event.clientY - bounds.top) / bounds.height * 14}deg`);
});
eventHero?.addEventListener('pointerleave', () => {
    eventHero.style.removeProperty('--yaw');
    eventHero.style.removeProperty('--pitch');
});

const eventClock = document.querySelector('[data-event-clock]');
if (eventClock) {
    const phases = [
        [Date.parse(eventClock.dataset.registration), 'تا پایان ثبت‌نام'],
        [Date.parse(eventClock.dataset.start), 'تا شروع مسابقه'],
        [Date.parse(eventClock.dataset.end), 'تا پایان مسابقه'],
    ];
    const formatter = new Intl.NumberFormat('fa-IR', {minimumIntegerDigits: 2, useGrouping: false});
    const digits = eventClock.querySelectorAll('[data-clock-digit]');
    const title = eventClock.querySelector('[data-clock-title]');
    const display = eventClock.querySelector('[role="timer"]');

    function updateClock() {
        const now = Date.now();
        const active = phases.find(([deadline]) => deadline > now);
        const seconds = active ? Math.ceil((active[0] - now) / 1000) : 0;
        title.textContent = active ? active[1] : 'مسابقه به پایان رسید';
        const values = [Math.floor(seconds / 86400), Math.floor(seconds / 3600) % 24,
            Math.floor(seconds / 60) % 60, seconds % 60];
        digits.forEach((digit, index) => {
            const value = formatter.format(values[index]);
            if (digit.textContent !== value) digit.textContent = value;
        });
        if (active) setTimeout(updateClock, 1000 - now % 1000);
    }

    if (Number.isFinite(phases[1][0]) && Number.isFinite(phases[2][0])) {
        updateClock();
        eventClock.querySelector('[data-clock-fallback]').hidden = true;
        display.hidden = false;
    }
}
