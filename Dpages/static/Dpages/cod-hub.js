{
    const clock = document.querySelector('.cod-reset-clock');
    if (clock) {
        const hours = clock.querySelector('[data-reset-hours]');
        const minutes = clock.querySelector('[data-reset-minutes]');
        const seconds = clock.querySelector('[data-reset-seconds]');
        const number = new Intl.NumberFormat('fa-IR', {minimumIntegerDigits: 2});
        function updateReset() {
            const day = 86400000;
            const remaining = Math.ceil((day - Date.now() % day) / 1000);
            hours.textContent = number.format(Math.floor(remaining / 3600));
            minutes.textContent = number.format(Math.floor(remaining / 60) % 60);
            seconds.textContent = number.format(remaining % 60);
        }
        updateReset();
        clock.hidden = false;
        window.setInterval(updateReset, 1000);
    }
}
