/* Ported from the prototype (Code/frontend/assets/js/main.js). Runs on import; does nothing if its markup is absent. */

/** Pinned steps: the step nearest the middle of the screen is active, the big number flips to it and the ring fills with scroll progress. */
export function initScrollSteps() {
	document.querySelectorAll( '[data-pin-steps]' ).forEach( ( root ) => {
		const items = [ ...root.querySelectorAll( '[data-pin-item]' ) ];
		const nums = [ ...root.querySelectorAll( '[data-pin-num]' ) ];
		const labels = [ ...root.querySelectorAll( '[data-pin-label]' ) ];
		if ( ! items.length ) return;
		root.classList.add( 'is-live' );
		let current = -1;
		const setActive = ( index ) => {
			if ( index === current ) return;
			current = index;
			items.forEach( ( el, i ) => el.classList.toggle( 'is-active', i === index ) );
			[ nums, labels ].forEach( ( set ) => set.forEach( ( el, i ) => {
				el.classList.toggle( 'is-active', i === index );
				el.classList.toggle( 'is-past', i < index );
			} ) );
		};
		let queued = false;
		const update = () => {
			queued = false;
			const mid = window.innerHeight / 2;
			let best = 0;
			let bestDist = Infinity;
			items.forEach( ( el, i ) => {
				const r = el.getBoundingClientRect();
				const d = Math.abs( r.top + r.height / 2 - mid );
				if ( d < bestDist ) { bestDist = d; best = i; }
			} );
			setActive( best );
			const first = items[ 0 ].getBoundingClientRect();
			const last = items[ items.length - 1 ].getBoundingClientRect();
			const start = first.top + first.height / 2;
			const end = last.top + last.height / 2;
			const progress = Math.min( 1, Math.max( 0, ( mid - start ) / ( end - start || 1 ) ) );
			root.style.setProperty( '--progress', ( 0.25 + progress * 0.75 ).toFixed( 3 ) );
		};
		const queue = () => { if ( ! queued ) { queued = true; requestAnimationFrame( update ); } };
		window.addEventListener( 'scroll', queue, { passive: true } );
		window.addEventListener( 'resize', queue );
		update();
	} );
}

initScrollSteps();
