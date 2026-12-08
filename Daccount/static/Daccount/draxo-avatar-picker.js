for (const picker of document.querySelectorAll('[data-draxo-avatar-picker]')) {
    const preview = picker.querySelector('.draxo-avatar-preview');
    const portraits = [...picker.querySelectorAll('input[name="player_avatar"]')];
    const tiles = picker.querySelectorAll('.draxo-avatar-portraits .player-avatar');
    const random = picker.querySelector('[data-avatar-random]');

    function updatePreview() {
        const color = picker.querySelector('input[name="player_avatar_color"]:checked')?.value || 'sky';
        tiles.forEach(tile => { tile.dataset.avatarColor = color; });
        const selected = portraits.find(radio => radio.checked) ?? portraits[0];
        const tile = selected.closest('label').querySelector('.player-avatar');
        preview.querySelector('.player-avatar').replaceWith(tile.cloneNode(true));
    }

    picker.addEventListener('change', updatePreview);
    random.addEventListener('click', () => {
        const alternatives = portraits.filter(radio => radio.value && !radio.checked && !radio.closest('details'));
        const portrait = alternatives[Math.floor(Math.random() * alternatives.length)];
        portrait.click();
        portrait.focus();
    });

    updatePreview();
    const classic = portraits.find(radio => radio.checked)?.closest('details');
    if (classic) classic.open = true;
    random.hidden = false;
}
