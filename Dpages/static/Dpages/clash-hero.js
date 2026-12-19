{
    const clock = document.querySelector('[data-war-clock]');
    if (clock) {
        const status = document.querySelector('[data-war-status]');
        const digits = clock.querySelectorAll('[data-war-unit]');
        const number = new Intl.NumberFormat('fa-IR', { minimumIntegerDigits: 2 });
        const day = 86_400_000;

        function updateWarClock() {
            const now = new Date();
            const reset = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate(), 10);
            // Thursday at 10:00 UTC is 13:30 in Tehran. Battle lasts through Monday's reset.
            const thisThursday = reset - ((now.getUTCDay() + 3) % 7) * day;
            const start = now >= thisThursday ? thisThursday : thisThursday - 7 * day;
            const end = start + 4 * day;
            const active = now < end;
            const seconds = Math.ceil(((active ? end : start + 7 * day) - now) / 1000);
            const values = [Math.floor(seconds / 86400), Math.floor(seconds / 3600) % 24,
                Math.floor(seconds / 60) % 60, seconds % 60];

            status.textContent = active ? 'زمان باقی‌مانده تا پایان نبرد' : 'زمان باقی‌مانده تا شروع نبرد';
            digits.forEach((element, index) => {
                element.textContent = number.format(values[index]);
            });
        }

        updateWarClock();
        clock.hidden = false;
        setInterval(updateWarClock, 1000);
    }
}
