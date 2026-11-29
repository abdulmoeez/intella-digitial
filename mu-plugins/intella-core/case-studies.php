<?php
/**
 * Case studies shipped with the code (case-studies/*.json, made by bin/import/extract_case_studies.py).
 *
 * After a deploy (git pull), the first request that loads WordPress installs or updates them as case-study
 * posts, so no WP-CLI step is needed on the server. It runs again only when manifest.json changes.
 *
 * A case study edited in wp-admin is never overwritten: each install stores a fingerprint of the content it
 * wrote, and a post whose content no longer matches it is left alone. Delete that post (or clear its
 * "_intella_seed_hash" field) to get the shipped version back.
 *
 * @package Intella_Core
 */

defined( 'ABSPATH' ) || exit;

add_action( 'init', 'intella_install_case_studies', 99 ); // After the case-study post type is registered.

/**
 * Install or update the shipped case studies when their manifest changes.
 */
function intella_install_case_studies(): void {
	$dir      = INTELLA_CORE_DIR . '/case-studies';
	$manifest = is_readable( "{$dir}/manifest.json" ) ? json_decode( (string) file_get_contents( "{$dir}/manifest.json" ), true ) : null;
	if ( ! is_array( $manifest ) || empty( $manifest['version'] ) || get_option( 'intella_case_studies_version' ) === $manifest['version'] ) {
		return;
	}
	// One installer at a time. add_option() is a single INSERT on a unique key, so only one request can win;
	// a lock older than five minutes is treated as left over from a crashed request.
	$lock = (int) get_option( 'intella_case_studies_lock', 0 );
	if ( $lock && time() - $lock > 5 * MINUTE_IN_SECONDS ) {
		delete_option( 'intella_case_studies_lock' );
	}
	if ( ! add_option( 'intella_case_studies_lock', time(), '', false ) ) {
		return; // Another request is installing them right now.
	}

	// The block HTML is trusted (it comes from the repository), so save it without the HTML filters that
	// apply to visitors and logged-out requests.
	kses_remove_filters();
	foreach ( (array) $manifest['order'] as $position => $slug ) {
		$file = "{$dir}/" . sanitize_file_name( $slug ) . '.json';
		$data = is_readable( $file ) ? json_decode( (string) file_get_contents( $file ), true ) : null;
		if ( is_array( $data ) ) {
			intella_install_case_study( $data, (int) $position );
		}
	}
	kses_init_filters();

	update_option( 'intella_case_studies_version', $manifest['version'], false );
	delete_option( 'intella_case_studies_lock' );
}

/**
 * Create or update one case study post from its data.
 *
 * @param array $data     Title, slug, excerpt, seo, client, card, blocks.
 * @param int   $position Order on the listing page.
 */
function intella_install_case_study( array $data, int $position ): void {
	$same = get_posts(
		array(
			'post_type'   => 'case-study',
			'post_status' => 'any',
			'name'        => (string) $data['slug'],
			'orderby'     => 'ID',
			'order'       => 'ASC',
			'numberposts' => -1,
		)
	);
	$existing = $same ? array_shift( $same ) : null;
	foreach ( $same as $extra ) { // Extra copies with the same address: remove the ones this installer made.
		if ( '' !== (string) get_post_meta( $extra->ID, '_intella_seed_hash', true ) ) {
			wp_delete_post( $extra->ID, true );
		}
	}
	if ( $existing ) {
		$hash = (string) get_post_meta( $existing->ID, '_intella_seed_hash', true );
		if ( '' !== $hash && md5( $existing->post_content ) !== $hash ) {
			return; // Edited in wp-admin since it was installed: keep the edits.
		}
	}

	$content = implode(
		"\n\n",
		array_map(
			static fn( array $block ): string => serialize_block(
				array(
					'blockName'    => $block['name'],
					'attrs'        => intella_case_study_attrs( $block['attrs'] ),
					'innerBlocks'  => array(),
					'innerHTML'    => '',
					'innerContent' => array(),
				)
			),
			(array) $data['blocks']
		)
	);

	$id = wp_insert_post(
		array(
			'ID'           => $existing ? $existing->ID : 0,
			'post_type'    => 'case-study',
			'post_status'  => 'publish',
			'post_title'   => (string) $data['title'],
			'post_name'    => (string) $data['slug'],
			'post_excerpt' => (string) ( $data['excerpt'] ?? '' ),
			'post_content' => wp_slash( $content ),
			'menu_order'   => $position,
		),
		true
	);
	if ( is_wp_error( $id ) ) {
		return;
	}

	update_post_meta( $id, '_intella_seed_hash', md5( (string) get_post_field( 'post_content', $id, 'raw' ) ) );
	update_post_meta( $id, '_intella_client', (string) ( $data['client'] ?? '' ) );
	update_post_meta( $id, '_intella_card_image', (string) ( $data['card'] ?? '' ) );
	if ( ! empty( $data['seo']['title'] ) ) {
		update_post_meta( $id, 'rank_math_title', (string) $data['seo']['title'] );
	}
	if ( ! empty( $data['seo']['description'] ) ) {
		update_post_meta( $id, 'rank_math_description', (string) $data['seo']['description'] );
	}
}

/**
 * Resolve "post:<type>:<title>" references (e.g. the testimonials in the Get in touch block) to post IDs.
 * References to posts that don't exist are dropped.
 *
 * @param mixed $value Attribute value.
 * @return mixed
 */
function intella_case_study_attrs( $value ) {
	if ( is_array( $value ) ) {
		$out = array();
		foreach ( $value as $key => $item ) {
			$resolved = intella_case_study_attrs( $item );
			if ( null !== $resolved ) {
				$out[ $key ] = $resolved;
			}
		}
		return array_is_list( $value ) ? array_values( $out ) : $out;
	}
	if ( is_string( $value ) && str_starts_with( $value, 'post:' ) ) {
		list( , $type, $title ) = array_pad( explode( ':', $value, 3 ), 3, '' );
		$found                  = get_posts(
			array(
				'post_type'   => sanitize_key( $type ),
				'post_status' => 'publish',
				'title'       => $title,
				'fields'      => 'ids',
				'numberposts' => 1,
			)
		);
		return $found ? (int) $found[0] : null;
	}
	return $value;
}
