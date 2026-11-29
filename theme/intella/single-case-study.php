<?php
/**
 * A single case study. Like pages, the whole layout comes from the section blocks in the editor
 * (hero, results, story, testimonial, next case study, get in touch), so this file only outputs them.
 *
 * @package Intella
 */

defined( 'ABSPATH' ) || exit;

get_header();

while ( have_posts() ) :
	the_post();
	?>
	<article <?php post_class( 'page-content' ); ?>>
		<?php the_content(); ?>
	</article>
	<?php
endwhile;

get_footer();
