function initializeCopyButtons(root) {
    for (const copyBuild of root.querySelectorAll('[data-copy-build]')) {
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
}

initializeCopyButtons(document);
document.addEventListener('in-place-tabs:updated', event => initializeCopyButtons(event.target));

const codmScene = document.querySelector('[data-codm-scene]');
const sceneMotion = matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');
if (codmScene) {
    codmScene.addEventListener('pointermove', (event) => {
        if (!sceneMotion.matches || event.pointerType === 'touch') return;
        const bounds = codmScene.getBoundingClientRect();
        const x = (event.clientX - bounds.left) / bounds.width - .5;
        const y = (event.clientY - bounds.top) / bounds.height - .5;
        codmScene.style.setProperty('--scene-x', `${x * 18}px`);
        codmScene.style.setProperty('--scene-y', `${y * 14}px`);
        codmScene.style.setProperty('--scene-tilt', `${x * 5}deg`);
    });
    codmScene.addEventListener('pointerleave', () => {
        for (const property of ['--scene-x', '--scene-y', '--scene-tilt']) {
            codmScene.style.removeProperty(property);
        }
    });
}
