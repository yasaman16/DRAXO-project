const themeButton = document.querySelector('#theme-toggle');

function readTheme() {
    try { return localStorage.getItem('draxo-theme'); }
    catch { return null; }
}
function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    if (!themeButton) return;
    themeButton.setAttribute('aria-pressed', String(theme === 'light'));
    const label = theme === 'light' ? 'حالت شب' : 'حالت روز';
    themeButton.setAttribute('aria-label', label);
    themeButton.title = label;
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
