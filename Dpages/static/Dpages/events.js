const eventHero = document.querySelector('[data-event-hero]');
const eventMotion = matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');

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
