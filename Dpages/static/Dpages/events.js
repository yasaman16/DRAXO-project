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

const eventCountdown = document.querySelector('[data-event-countdown]');
if (eventCountdown) {
    const deadline = Date.parse(eventCountdown.dateTime);
    const number = new Intl.NumberFormat('fa-IR');
    function updateEventCountdown() {
        const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 60000));
        const days = Math.floor(remaining / 1440);
        const hours = Math.floor(remaining / 60) % 24;
        const minutes = remaining % 60;
        eventCountdown.textContent = remaining
            ? `${number.format(days)} روز، ${number.format(hours)} ساعت و ${number.format(minutes)} دقیقه`
            : 'مهلت ثبت‌نام تمام شد';
        if (remaining) setTimeout(updateEventCountdown, 1000);
    }
    if (Number.isFinite(deadline)) updateEventCountdown();
}
