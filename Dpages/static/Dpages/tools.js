for (const copyBuild of document.querySelectorAll('[data-copy-build]')) {
    if (!navigator.clipboard) break;
    const scope = copyBuild.closest('[data-copy-scope]') || document;
    copyBuild.hidden = false;
    copyBuild.addEventListener('click', async () => {
        const build = scope.querySelector('[data-build-text]');
        const status = scope.querySelector('[data-copy-status]');
        try {
            await navigator.clipboard.writeText(build.innerText.replace(/\n{3,}/g, '\n\n').trim());
            status.textContent = 'ترکیب کپی شد.';
        } catch {
            status.textContent = 'کپی انجام نشد. متن ترکیب رو انتخاب و کپی کن.';
        }
    });
}
