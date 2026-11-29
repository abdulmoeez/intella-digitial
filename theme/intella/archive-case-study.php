<?php
/**
 * Case studies listing (/case-studies/): every published case study as a card, in the order set in
 * wp-admin (Order field), newest first when no order is set.
 *
 * @package Intella
 */

defined( 'ABSPATH' ) || exit;

$intella_css = 'assets/css/custom/case-study.css';
wp_enqueue_style( 'intella-custom-case-study', INTELLA_URI . '/' . $intella_css, array( 'intella-utilities' ), intella_asset_version( $intella_css ) );

$intella_cases = new WP_Query(
	array(
		'post_type'      => 'case-study',
		'post_status'    => 'publish',
		'posts_per_page' => -1,
		'orderby'        => array(
			'menu_order' => 'ASC',
			'date'       => 'DESC',
		),
	)
);

get_header();
?>
<section class="csx-hero csx-hero--list" aria-labelledby="page-title">
	<div class="csx-hero__glow" aria-hidden="true"></div>
	<div class="container">
		<nav class="breadcrumb" aria-label="<?php esc_attr_e( 'Breadcrumb', 'intella' ); ?>"><ol><li><a href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php esc_html_e( 'Home', 'intella' ); ?></a></li><li aria-current="page"><?php esc_html_e( 'Case studies', 'intella' ); ?></li></ol></nav>
		<h1 class="csx-hero__title" id="page-title"><?php echo wp_kses( __( 'Work we’re <span class="accent accent--light">proud of</span>', 'intella' ), array( 'span' => array( 'class' => true ) ) ); ?></h1>
		<p class="csx-hero__lead"><?php esc_html_e( 'Websites, web apps and platforms we’ve designed and built, with the real screens, the numbers and the people behind them.', 'intella' ); ?></p>
	</div>
</section>

<section class="section section--cream" aria-label="<?php esc_attr_e( 'Case studies', 'intella' ); ?>">
	<div class="container">
		<ul class="csx-list" role="list">
			<?php
			while ( $intella_cases->have_posts() ) :
				$intella_cases->the_post();
				$intella_card   = (string) get_post_meta( get_the_ID(), '_intella_card_image', true );
				$intella_client = (string) get_post_meta( get_the_ID(), '_intella_client', true );
				?>
				<li class="csx-list__item">
					<a class="csx-list__link" href="<?php the_permalink(); ?>">
						<span class="csx-list__image">
							<?php if ( has_post_thumbnail() ) : ?>
								<?php the_post_thumbnail( 'large', array( 'alt' => '' ) ); ?>
							<?php elseif ( $intella_card ) : ?>
								<img src="<?php echo esc_url( INTELLA_URI . '/' . $intella_card ); ?>" alt="" loading="lazy">
							<?php else : ?>
								<span class="csx-list__mark" aria-hidden="true"><?php echo esc_html( $intella_client ? $intella_client : get_the_title() ); ?></span>
							<?php endif; ?>
						</span>
						<span class="csx-list__body">
							<?php if ( $intella_client ) : ?>
								<span class="csx-list__client"><?php echo esc_html( $intella_client ); ?></span>
							<?php endif; ?>
							<span class="csx-list__title"><?php the_title(); ?></span>
							<span class="csx-list__text"><?php echo esc_html( get_the_excerpt() ); ?></span>
							<span class="next-case__more"><?php esc_html_e( 'Read the case study', 'intella' ); ?> <svg viewBox="0 0 24 24" aria-hidden="true"><use href="#i-arrow-right"/></svg></span>
						</span>
					</a>
				</li>
				<?php
			endwhile;
			wp_reset_postdata();
			?>
		</ul>
	</div>
</section>
<?php
get_footer();
