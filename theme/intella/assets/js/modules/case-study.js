/* Case study page: reveal charts and frames on scroll, count up the headline numbers, and control the hero video.
   Everything is visible without JavaScript; this only adds motion. */

(() => {
	const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
	const revealTargets = document.querySelectorAll('.csx-results, [data-csx-charts], [data-csx-frames]');

	// Stagger the frame strip.
	document.querySelectorAll('[data-csx-frames] > li').forEach((frame, i) => frame.style.setProperty('--i', i));

	/** Count a number up from zero. */
	const countUp = (el) => {
		const target = Number(el.dataset.csxCount);
		if (reduceMotion || !target) {
			return;
		}
		const start = performance.now();
		const duration = 1400;
		const tick = (now) => {
			const t = Math.min((now - start) / duration, 1);
			el.textContent = Math.round(target * (1 - Math.pow(1 - t, 3))).toLocaleString('en-US');
			if (t < 1) {
				requestAnimationFrame(tick);
			}
		};
		el.textContent = '0';
		requestAnimationFrame(tick);
	};

	if (reduceMotion || !('IntersectionObserver' in window)) {
		revealTargets.forEach((el) => el.classList.add('is-in'));
	} else {
		const observer = new IntersectionObserver((entries) => {
			entries.forEach((entry) => {
				if (!entry.isIntersecting) {
					return;
				}
				entry.target.classList.add('is-in');
				entry.target.querySelectorAll('[data-csx-count]').forEach(countUp);
				observer.unobserve(entry.target);
			});
		}, { threshold: 0.3 });
		revealTargets.forEach((el) => observer.observe(el));
	}

	// Videos: one pause button per media group (e.g. desktop and phone recordings together),
	// no autoplay for reduced motion, and pause while off screen.
	const videos = [...document.querySelectorAll('[data-csx-video]')];
	let userPaused = reduceMotion;

	if (reduceMotion) {
		videos.forEach((video) => {
			video.removeAttribute('autoplay');
			video.pause();
		});
	}

	document.querySelectorAll('[data-csx-video-toggle]').forEach((toggle) => {
		const group = toggle.closest('[data-csx-media], .csx-hero__visual') || document;
		const own = [...group.querySelectorAll('[data-csx-video]')];
		const label = toggle.querySelector('[data-csx-video-label]');
		const sync = () => {
			const paused = own.every((v) => v.paused);
			toggle.setAttribute('aria-pressed', String(paused));
			label.textContent = paused ? 'Play video' : 'Pause video';
		};
		toggle.addEventListener('click', () => {
			if (own.every((v) => v.paused)) {
				userPaused = false;
				own.forEach((v) => v.play().catch(() => {}));
			} else {
				userPaused = true;
				own.forEach((v) => v.pause());
			}
		});
		own.forEach((v) => {
			v.addEventListener('play', sync);
			v.addEventListener('pause', sync);
		});
		sync();
	});

	if ('IntersectionObserver' in window) {
		const watcher = new IntersectionObserver((entries) => {
			entries.forEach((entry) => {
				if (!entry.isIntersecting) {
					entry.target.pause();
				} else if (!userPaused) {
					entry.target.play().catch(() => {});
				}
			});
		}, { threshold: 0.2 });
		videos.forEach((video) => watcher.observe(video));
	}
})();
