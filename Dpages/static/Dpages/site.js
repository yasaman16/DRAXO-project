const themeButton = document.querySelector('#theme-toggle');

function readTheme() {
    try { return localStorage.getItem('draxo-theme'); }
    catch { return null; }
}
function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    if (!themeButton) return;
    themeButton.setAttribute('aria-pressed', String(theme === 'light'));
    themeButton.textContent = theme === 'light' ? 'حالت شب' : 'حالت روز';
}
function syncTheme() {
    applyTheme(readTheme() === 'light' ? 'light' : 'dark');
}

syncTheme();
window.addEventListener('pageshow', event => {
    if (event.persisted) syncTheme();
});
window.addEventListener('storage', event => {
    if (event.storageArea === localStorage && (event.key === 'draxo-theme' || event.key === null)) {
        syncTheme();
    }
});
themeButton?.addEventListener('click', () => {
    const theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('draxo-theme', theme); } catch {}
    applyTheme(theme);
});

const musicButton = document.querySelector('#music-toggle');
const soundtrackAudio = musicButton && document.getElementById(`${musicButton.dataset.track}-soundtrack`);
if (soundtrackAudio) {
    soundtrackAudio.volume = 0.35;
    const updateMusicState = () => {
        const playing = !soundtrackAudio.paused;
        musicButton.setAttribute('aria-pressed', String(playing));
        musicButton.title = playing ? 'توقف موسیقی' : 'پخش موسیقی';
    };
    soundtrackAudio.addEventListener('play', updateMusicState);
    soundtrackAudio.addEventListener('pause', updateMusicState);
    updateMusicState();

    if (soundtrackAudio.autoplay) {
        const retryAutoplay = event => {
            if (!event.isTrusted || musicButton.contains(event.target)) return;
            soundtrackAudio.play().catch(() => {});
        };
        const clearAutoplayRetry = () => {
            document.removeEventListener('click', retryAutoplay, true);
        };
        if (soundtrackAudio.paused) {
            document.addEventListener('click', retryAutoplay, true);
            soundtrackAudio.addEventListener('play', clearAutoplayRetry, { once: true });
        }
        musicButton.addEventListener('click', () => {
            soundtrackAudio.autoplay = false;
            clearAutoplayRetry();
        }, { once: true });
    }

    musicButton.addEventListener('click', async () => {
        if (!soundtrackAudio.paused) {
            soundtrackAudio.pause();
            updateMusicState();
            return;
        }
        try {
            await soundtrackAudio.play();
        } catch (error) {
            if (error.name === 'AbortError') return;
            updateMusicState();
            musicButton.title = "پخش موسیقی در دسترس نیست";
        }
    });
    window.addEventListener('pagehide', () => soundtrackAudio.pause());
}
