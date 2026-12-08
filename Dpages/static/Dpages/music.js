(() => {
    const library = document.querySelector('[data-music-library]');
    if (library) {
        const collections = [...library.querySelectorAll('[data-music-collection]')];
        const playlists = library.querySelectorAll('[data-music-playlist]');

        function showPlaylist(collection) {
            const active = library.querySelector(collection.hash);
            collections.forEach(link => {
                if (link === collection) link.setAttribute('aria-current', 'true');
                else link.removeAttribute('aria-current');
            });
            playlists.forEach(playlist => {
                playlist.hidden = playlist !== active;
                playlist.toggleAttribute('data-music-active', playlist === active);
            });
            return active;
        }

        function selectFromHash() {
            const match = collections.find(link => link.hash === window.location.hash);
            showPlaylist(match || collections[0]);
        }

        collections.forEach(collection => {
            collection.addEventListener('click', event => {
                if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
                event.preventDefault();
                const playlist = showPlaylist(collection);
                window.history.replaceState(window.history.state, '', collection.hash);
                if (event.detail === 0) playlist.querySelector('h2').focus({preventScroll: true});
                const bounds = playlist.getBoundingClientRect();
                if (bounds.top < 0 || bounds.top + Math.min(bounds.height, 180) > window.innerHeight) {
                    playlist.scrollIntoView({block: 'start'});
                }
            });
        });
        window.addEventListener('hashchange', selectFromHash);
        selectFromHash();
    }

    const audio = document.querySelector('#site-music');
    const toggle = document.querySelector('#music-toggle');
    if (!audio || !toggle) return;

    const feedback = document.querySelector('#music-feedback');
    const previews = document.querySelectorAll('[data-music-preview]');
    const storageKey = 'draxo-music';
    let selected = read(storageKey);
    let preview = null;
    let pendingTime = 0;

    function read(key) {
        try { return JSON.parse(sessionStorage.getItem(key)); }
        catch { return null; }
    }

    function save(key, value) {
        try { sessionStorage.setItem(key, JSON.stringify(value)); }
        catch {}
    }

    function savePosition() {
        if (selected && !preview && audio.getAttribute('src') === selected.url) {
            selected.time = audio.readyState ? audio.currentTime : pendingTime;
            save(storageKey, selected);
        }
    }

    function syncControls() {
        const playing = !audio.paused;
        toggle.setAttribute('aria-pressed', String(playing));
        const label = playing ? 'توقف موسیقی' : selected ? 'ادامهٔ پخش موسیقی' : 'رفتن به صفحهٔ موسیقی';
        toggle.setAttribute('aria-label', label);
        toggle.title = label;
        previews.forEach(button => {
            const active = playing && preview === button.dataset.musicPreview;
            button.setAttribute('aria-pressed', String(active));
            button.title = active ? 'توقف' : 'پخش';
        });
    }

    function load(url, time = 0) {
        if (audio.getAttribute('src') === url) return;
        pendingTime = time;
        audio.src = url;
    }

    async function play(interactive) {
        try {
            await audio.play();
            return true;
        } catch (error) {
            if (error.name === 'AbortError') return false;
            if (interactive && feedback) feedback.textContent = 'پخش انجام نشد. دوباره امتحان کن.';
            syncControls();
            return false;
        }
    }

    audio.volume = 0.35;
    audio.addEventListener('loadedmetadata', () => {
        if (pendingTime > 0) audio.currentTime = pendingTime;
        pendingTime = 0;
    });
    audio.addEventListener('play', syncControls);
    audio.addEventListener('pause', syncControls);
    audio.addEventListener('ended', syncControls);
    audio.addEventListener('seeked', savePosition);

    function restoreSelection() {
        selected = read(storageKey);
        preview = null;
        if (selected) {
            audio.loop = true;
            load(selected.url, selected.time);
            if (selected.playing) play(false);
            else audio.pause();
        } else {
            audio.pause();
        }
        syncControls();
    }

    toggle.addEventListener('click', () => {
        if (!audio.paused) {
            audio.pause();
            if (selected) {
                selected.playing = false;
                save(storageKey, selected);
                savePosition();
            }
        } else if (selected) {
            preview = null;
            audio.loop = true;
            load(selected.url, selected.time);
            selected.playing = true;
            save(storageKey, selected);
            play(true);
        } else {
            window.location.assign(toggle.dataset.library);
        }
    });

    previews.forEach(button => button.addEventListener('click', () => {
        const url = button.dataset.musicPreview;
        if (preview === url && !audio.paused) {
            audio.pause();
            return;
        }
        savePosition();
        preview = url;
        audio.loop = false;
        const sameSource = audio.getAttribute('src') === url;
        load(url);
        if (sameSource) audio.currentTime = 0;
        feedback.textContent = '';
        play(true);
    }));

    document.querySelectorAll('[data-music-select]').forEach(button => {
        button.addEventListener('click', async () => {
            const url = button.dataset.musicSelect;
            const time = audio.getAttribute('src') === url && audio.readyState ? audio.currentTime : 0;
            preview = null;
            selected = {url, time, playing: true};
            save(storageKey, selected);
            audio.loop = true;
            load(url, time);
            if (await play(true) && selected?.url === url && !preview && !audio.paused) {
                feedback.textContent = `${button.dataset.musicTitle} انتخاب شد. پخش را از کلید ♪ کنترل کن.`;
            }
        });
    });

    window.addEventListener('pagehide', () => {
        savePosition();
        audio.pause();
    });
    window.addEventListener('pageshow', event => {
        if (event.persisted) restoreSelection();
    });
    restoreSelection();

    const invite = document.querySelector('#music-invite');
    if (invite && !selected && !read('draxo-music-invite-dismissed')) {
        invite.hidden = false;
        invite.querySelector('button').addEventListener('click', () => {
            save('draxo-music-invite-dismissed', true);
            invite.hidden = true;
        });
        invite.querySelector('a').addEventListener('click', () => save('draxo-music-invite-dismissed', true));
    }
})();
