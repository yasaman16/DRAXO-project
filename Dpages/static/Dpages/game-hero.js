{
    const countdown = document.querySelector('.event-countdown');
    if (countdown) {
        const clock = countdown.querySelector('.event-countdown-clock');
        const title = countdown.querySelector('[data-countdown-title]');
        const status = countdown.querySelector('[data-countdown-status]');
        const digits = clock.querySelectorAll('[data-countdown-unit]');
        const number = new Intl.NumberFormat('fa-IR', { minimumIntegerDigits: 2 });
        const tehranTime = new Intl.DateTimeFormat('en-GB', {
            timeZone: 'Asia/Tehran', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23',
        });
        const start = Date.parse(countdown.dataset.eventStart);
        const end = Date.parse(countdown.dataset.eventEnd);

        function updateCountdown() {
            const now = new Date();
            let remaining;
            if (Number.isFinite(start) && Number.isFinite(end) && now.getTime() < end) {
                const active = now.getTime() >= start;
                title.textContent = countdown.dataset.eventTitle;
                status.textContent = active ? 'زمان باقی‌مانده تا پایان رویداد' : 'زمان باقی‌مانده تا شروع رویداد';
                remaining = Math.ceil(((active ? end : start) - now.getTime()) / 1000);
            } else {
                const parts = Object.fromEntries(tehranTime.formatToParts(now).map(({ type, value }) => [type, value]));
                remaining = 86400 - Number(parts.hour) * 3600 - Number(parts.minute) * 60 - Number(parts.second);
                title.textContent = 'تقویم روزانه';
                status.textContent = 'زمان باقی‌مانده تا آغاز روز جدید به وقت تهران';
            }
            const values = [Math.floor(remaining / 86400), Math.floor(remaining / 3600) % 24,
                Math.floor(remaining / 60) % 60, remaining % 60];
            digits.forEach((element, index) => {
                element.textContent = number.format(values[index]);
            });
        }

        updateCountdown();
        clock.hidden = false;
        window.setInterval(updateCountdown, 1000);
    }

    const toggle = document.querySelector('.game-update-toggle');
    const motion = matchMedia('(prefers-reduced-motion: reduce)');
    if (toggle) {
        const updateVisibility = () => { toggle.hidden = motion.matches; };
        updateVisibility();
        motion.addEventListener('change', updateVisibility);
        toggle.addEventListener('click', () => {
            const paused = toggle.parentElement.classList.toggle('is-paused');
            toggle.textContent = paused ? 'ادامه حرکت' : 'توقف حرکت';
        });
    }
}
