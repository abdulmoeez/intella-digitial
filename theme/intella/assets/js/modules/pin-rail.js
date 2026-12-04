/* Ported from the prototype (Code/frontend/assets/js/main.js). Runs on import; does nothing if its markup is absent. */

export function initRail() {
	/** Pinned rail ([data-rail]): on desktop the section pins and scrolling down slides the panels sideways; on phones it is a swipe carousel. */
	document.querySelectorAll( '[data-rail]' ).forEach( ( root ) => {
		const viewport = root.querySelector( '[data-rail-viewport]' );
		const track = root.querySelector( '[data-rail-track]' );
		const panels = [ ...root.querySelectorAll( '[data-rail-panel]' ) ];
		const current = root.querySelector( '[data-rail-current]' );
		const bar = root.querySelector( '[data-rail-bar]' );
		const prev = root.querySelector( '[data-rail-prev]' );
		const next = root.querySelector( '[data-rail-next]' );
		if ( ! track || ! panels.length ) return;
		const reduce = window.matchMedia( '(prefers-reduced-motion: reduce)' );
		const wide = window.matchMedia( '(min-width: 64rem)' );
		const pad = ( n ) => String( n ).padStart( 2, '0' );
		let pinned = false;
		let distance = 0;
		let index = 0;
		const mark = ( i, progress ) => {
			index = i;
			if ( current ) current.textContent = pad( i + 1 );
			if ( bar ) bar.style.setProperty( '--p', Math.max( 1 / panels.length, progress ).toFixed( 3 ) );
			panels.forEach( ( p, k ) => p.classList.toggle( 'is-active', k === i ) );
			if ( prev ) prev.disabled = i === 0;
			if ( next ) next.disabled = i === panels.length - 1;
		};
		const parallax = () => {
			const mid = window.innerWidth / 2;
			panels.forEach( ( p ) => {
				const r = p.getBoundingClientRect();
				const shift = Math.max( -1, Math.min( 1, ( r.left + r.width / 2 - mid ) / window.innerWidth ) );
				p.style.setProperty( '--shift', shift.toFixed( 3 ) );
			} );
		};
		const layout = () => {
			pinned = wide.matches && ! reduce.matches;
			root.classList.toggle( 'is-pinned', pinned );
			track.style.transform = '';
			root.style.height = '';
			if ( pinned ) {
				distance = Math.max( 0, track.scrollWidth - viewport.clientWidth + parseFloat( getComputedStyle( viewport ).paddingLeft ) * 2 );
				root.style.height = `${ distance + window.innerHeight }px`;
			}
			update();
		};
		let queued = false;
		const update = () => {
			queued = false;
			if ( pinned ) {
				const top = root.getBoundingClientRect().top;
				const progress = Math.min( 1, Math.max( 0, -top / ( distance || 1 ) ) );
				track.style.transform = `translate3d(${ ( -progress * distance ).toFixed( 1 ) }px, 0, 0)`;
				mark( Math.round( progress * ( panels.length - 1 ) ), progress );
			} else {
				const max = viewport.scrollWidth - viewport.clientWidth;
				const progress = max > 0 ? viewport.scrollLeft / max : 0;
				mark( Math.round( progress * ( panels.length - 1 ) ), progress );
			}
			if ( ! reduce.matches ) parallax();
		};
		const queue = () => { if ( ! queued ) { queued = true; requestAnimationFrame( update ); } };
		const go = ( dir ) => {
			const target = Math.max( 0, Math.min( panels.length - 1, index + dir ) );
			const behavior = reduce.matches ? 'auto' : 'smooth';
			if ( pinned ) {
				const rootTop = root.getBoundingClientRect().top + window.scrollY;
				window.scrollTo( { top: rootTop + ( target / ( panels.length - 1 ) ) * distance, behavior } );
			} else {
				viewport.scrollTo( { left: panels[ target ].offsetLeft - panels[ 0 ].offsetLeft, behavior } );
			}
		};
		prev?.addEventListener( 'click', () => go( -1 ) );
		next?.addEventListener( 'click', () => go( 1 ) );
		window.addEventListener( 'scroll', queue, { passive: true } );
		viewport.addEventListener( 'scroll', queue, { passive: true } );
		window.addEventListener( 'resize', layout );
		wide.addEventListener?.( 'change', layout );
		window.addEventListener( 'load', layout );
		layout();
	} );
}

initRail();
