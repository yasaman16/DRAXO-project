function initializeFireSeal(intro, close) {
    const imprint = intro.querySelector('.fire-seal-imprint');
    const logo = intro.querySelector('.fire-seal-reformed img');
    const canvas = intro.querySelector('.fire-seal-powder');
    const context = canvas.getContext('2d');
    const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let plan;
    let animation;

    if (context && !reducedMotion) {
        Promise.all([imprint.decode(), logo.decode()]).then(() => {
            plan = makeSealPowder(imprint, logo);
        }).catch(() => {});
    }

    const emblem = document.querySelector('.masthead-emblem');
    const target = emblem?.getBoundingClientRect();
    if (target?.width) {
        intro.style.setProperty('--seal-logo-x', `${target.left}px`);
        intro.style.setProperty('--seal-logo-y', `${target.top}px`);
        intro.style.setProperty('--seal-logo-width', `${target.width}px`);
        intro.style.setProperty('--seal-logo-height', `${target.height}px`);
        intro.style.setProperty('--seal-logo-font', getComputedStyle(emblem.closest('.masthead-brand')).fontSize);
    }
    const width = intro.clientWidth;
    const height = intro.clientHeight;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    context?.scale(ratio, ratio);
    const source = imprint.getBoundingClientRect();
    const destination = target?.width ? target : {left: 16, top: 16, width: 42, height: 42};
    const breakTime = 1530;
    const reformTime = reducedMotion ? 1040 : 4820;
    const fit = Math.min(destination.width / 256, destination.height / 164);
    const logoWidth = 256 * fit;
    const logoHeight = 164 * fit;
    const logoBounds = {
        left: destination.left + (destination.width - logoWidth) / 2,
        top: destination.top + (destination.height - logoHeight) / 2,
        width: logoWidth,
        height: logoHeight,
    };

    const start = performance.now();
    intro.dataset.sealPlaying = 'true';
    const endTimeout = setTimeout(close, reformTime + 720);
    const audio = playSealSound(start, breakTime, reformTime);
    function frame(time) {
        if (!intro.open) return;
        const elapsed = time - start;
        if (elapsed >= breakTime && plan) {
            if (!intro.dataset.sealPowder) intro.dataset.sealPowder = 'true';
            context.clearRect(0, 0, width, height);
            paintSealPowder(context, plan, elapsed - breakTime, source, logoBounds);
        }
        if (elapsed >= reformTime) {
            intro.dataset.sealReformed = 'true';
            return;
        }
        animation = requestAnimationFrame(frame);
    }
    animation = requestAnimationFrame(frame);
    intro.addEventListener('close', () => {
        clearTimeout(endTimeout);
        cancelAnimationFrame(animation);
        audio?.close().catch(() => {});
    }, {once: true});
}

function sealPixels(image, columns, rows) {
    const sample = document.createElement('canvas');
    sample.width = columns;
    sample.height = rows;
    const probe = sample.getContext('2d');
    probe.drawImage(image, 0, 0, columns, rows);
    const pixels = probe.getImageData(0, 0, columns, rows).data;
    const points = [];
    for (let y = 0; y < rows; y += 1) {
        for (let x = 0; x < columns; x += 1) {
            const pixel = (y * columns + x) * 4;
            if (pixels[pixel + 3] < 105) continue;
            const [r, g, b] = [pixels[pixel], pixels[pixel + 1], pixels[pixel + 2]];
            points.push({x: (x + .5) / columns, y: (y + .5) / rows, color: `rgb(${r}, ${g}, ${b})`});
        }
    }
    return points;
}

function makeSealPowder(imprint, logo) {
    const columns = 63;
    const targets = sealPixels(logo, 46, 30);
    if (!targets.length) return null;
    return sealPixels(imprint, columns, columns).map((point, index) => ({
        ...point,
        target: targets[index % targets.length],
        cell: 1 / columns,
        delay: 360 * (1 - point.y) + Math.random() * 270,
        dx: (point.x - .5) * 58 + (Math.random() - .5) * 125,
        dy: (Math.random() - .22) * 73,
        shard: .22 + Math.random() * .52,
    }));
}

function paintSealPowder(context, grains, elapsed, source, destination) {
    for (const grain of grains) {
        const age = Math.max(0, elapsed - grain.delay);
        const scatter = Math.min(age / 1100, 1);
        const lift = Math.min(Math.max(0, age - 680) / 1920, 1);
        const assemble = lift * lift * (3 - 2 * lift);
        const x = source.left + grain.x * source.width + grain.dx * scatter;
        const y = source.top + grain.y * source.height + grain.dy * scatter;
        const endX = destination.left + grain.target.x * destination.width;
        const endY = destination.top + grain.target.y * destination.height;
        const atX = x + (endX - x) * assemble + Math.sin(lift * Math.PI) * grain.dx;
        const atY = y + (endY - y) * assemble;
        const size = Math.max(.65, source.width * grain.cell * (1.05 - scatter * grain.shard - assemble * .32));

        context.fillStyle = assemble > .78 ? grain.target.color : grain.color;
        context.globalAlpha = 1 - assemble * .13;
        context.fillRect(atX - size / 2, atY - size / 2, size, size * (1 - grain.shard * scatter));
    }
    context.globalAlpha = 1;
}

function playSealSound(start, breakTime, reformTime) {
    if (!window.AudioContext) return null;
    let audio;
    try { audio = new AudioContext(); } catch { return null; }
    audio.resume().then(() => {
        if (audio.state !== 'running') return;
        const elapsed = (performance.now() - start) / 1000;
        const output = audio.createGain();
        output.gain.value = .36;
        output.connect(audio.destination);
        if (elapsed < .84) scheduleSealImpact(audio, output, audio.currentTime + Math.max(.01, .74 - elapsed));
        if (reformTime > breakTime && elapsed < reformTime / 1000) {
            scheduleSealFire(audio, output, breakTime / 1000 - elapsed, (reformTime - breakTime) / 1000);
        }
    }).catch(() => {});
    return audio;
}

function scheduleSealImpact(audio, output, hit) {
    const thump = audio.createOscillator();
    thump.type = 'triangle';
    thump.frequency.setValueAtTime(130, hit);
    thump.frequency.exponentialRampToValueAtTime(42, hit + .22);
    const body = audio.createGain();
    body.gain.setValueAtTime(.32, hit);
    body.gain.exponentialRampToValueAtTime(.001, hit + .29);
    thump.connect(body).connect(output);
    thump.start(hit);
    thump.stop(hit + .3);

    const noise = audio.createBufferSource();
    const length = Math.floor(audio.sampleRate * .19);
    noise.buffer = audio.createBuffer(1, length, audio.sampleRate);
    const samples = noise.buffer.getChannelData(0);
    for (let index = 0; index < samples.length; index += 1) {
        samples[index] = (Math.random() * 2 - 1) * (1 - index / length) ** 2.8;
    }
    const strike = audio.createBiquadFilter();
    strike.type = 'bandpass';
    strike.frequency.value = 980;
    strike.Q.value = .7;
    noise.connect(strike).connect(output);
    noise.start(hit);
}

function scheduleSealFire(audio, output, delay, duration) {
    const fire = audio.createBufferSource();
    const length = Math.floor(audio.sampleRate * duration);
    fire.buffer = audio.createBuffer(1, length, audio.sampleRate);
    const samples = fire.buffer.getChannelData(0);
    let hiss = 0;
    let crackle = 0;
    for (let index = 0; index < length; index += 1) {
        const noise = Math.random() * 2 - 1;
        const seconds = index / audio.sampleRate;
        hiss = .93 * hiss + .07 * noise;
        if (Math.random() < 24 / audio.sampleRate) crackle = .25 + Math.random() * .65;
        const envelope = Math.min(1, seconds / .27, (duration - seconds) / .55);
        samples[index] = (hiss * .56 + noise * (.05 + crackle)) * envelope;
        crackle *= .993;
    }
    const filter = audio.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 2800;
    fire.connect(filter).connect(output);
    fire.start(audio.currentTime + Math.max(0, delay), Math.max(0, -delay));
}
