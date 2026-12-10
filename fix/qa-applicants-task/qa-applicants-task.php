<?php
/**
 * Plugin Name:       QA Applicants Test
 * Plugin URI:        https://premium.wpmudev.org
 * Description:       Testing QA
 * Version:           1.0.1
 * Author:            Ivan ivanic
 * Author URI:        https://wpmudev.com/
 * License:           GPL-2.0+
 * License URI:       http://www.gnu.org/licenses/gpl-2.0.txt
 * Text Domain:       qa-test
 * Domain Path:       /languages
 *
 * @package           Qa_Test
 */

// If this file is called directly, abort.
if ( ! defined( 'WPINC' ) ) {
	die;
}

if ( ! defined( 'QTSLUG' ) ) {
	define( 'QTSLUG', 'qa_test' );
}


/*
 * 1.0.1 – fixes for the QA task findings.
 * Rules assumed where the original was silent (confirm with the product owner):
 * - Required: Full Name, Nickname, Email (the fields marked *). Address, date of birth and website are optional.
 * - A rejected value never overwrites the last saved valid value.
 * - Year range 1900-2017 exactly as the original error message states. The fixed upper bound
 *   (2017) is kept on purpose and raised as a question: should it be a minimum age instead?
 */

add_action( 'admin_menu', 'qa_test_plugin_admin_add_page' );
add_action( 'admin_init', 'qa_test_plugin_admin_init' );

/**
 * Default values for every stored key, so no key is ever missing.
 *
 * @return array
 */
function qa_test_defaults() {
	return array(
		'qa_test_fullname' => '',
		'qa_test_nickname' => '',
		'qa_test_address'  => '',
		'qa_test_dob_d'    => '',
		'qa_test_dob_m'    => '',
		'qa_test_dob_y'    => '',
		'qa_test_email'    => '',
		'qa_test_web'      => '',
	);
}

/**
 * Saved options merged with defaults.
 *
 * @return array
 */
function qa_test_get_options() {
	$saved = get_option( 'qa_test_options', array() );
	return wp_parse_args( is_array( $saved ) ? $saved : array(), qa_test_defaults() );
}

/**
 * Month list (all twelve).
 *
 * @return array
 */
function qa_test_months() {
	global $wp_locale;
	$months = array();
	for ( $m = 1; $m <= 12; $m++ ) {
		$months[ (string) $m ] = $wp_locale ? $wp_locale->get_month( $m ) : gmdate( 'F', mktime( 0, 0, 0, $m, 1 ) );
	}
	return $months;
}

// phpcs:ignore Squiz.Commenting.FunctionComment.Missing
function qa_test_plugin_admin_add_page() {
	add_options_page( __( 'QA Test Page', 'qa-test' ), __( 'QA Test', 'qa-test' ), 'manage_options', 'qa-test-settings', 'qa_test_plugin_options_page' );
}

// phpcs:ignore Squiz.Commenting.FunctionComment.Missing
function qa_test_plugin_options_page() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	?>
	<div class="wrap">
		<h1><?php esc_html_e( 'QA Test', 'qa-test' ); ?></h1>
		<div class="card">
			<h2 class="title"><?php esc_html_e( 'How to do test', 'qa-test' ); ?></h2>
			<p><?php esc_html_e( 'You can enter various options here. Do any tests you need to ensure all fields are working properly.', 'qa-test' ); ?></p>
			<p><?php esc_html_e( 'In test results submit a description of all the tests you have done and results as pass or fail. You can provide multiple tests for single field.', 'qa-test' ); ?></p>
		</div>
		<form action="options.php" method="post">
			<?php
			settings_fields( 'qa_test_options' );
			do_settings_sections( 'qa-test-settings' );
			?>
			<p><span class="qatrequired" aria-hidden="true" style="color:#d63638">*</span> <?php esc_html_e( 'required fields', 'qa-test' ); ?></p>
			<?php submit_button(); ?>
		</form>
	</div>
	<?php
}

// phpcs:ignore Squiz.Commenting.FunctionComment.Missing
function qa_test_plugin_admin_init() {
	$req    = ' <span class="qatrequired" aria-hidden="true" style="color:#d63638">*</span>';
	$fields = array(
		array( 'fullname', __( 'Full Name', 'qa-test' ) . $req ),
		array( 'nickname', __( 'Nickname', 'qa-test' ) . $req ),
		array( 'address', __( 'Address', 'qa-test' ) ),
		array( 'dob_d', __( 'Date of Birth Day', 'qa-test' ) ),
		array( 'dob_m', __( 'Date of Birth Month', 'qa-test' ) ),
		array( 'dob_y', __( 'Date of Birth Year', 'qa-test' ) ),
		array( 'email', __( 'Email Address', 'qa-test' ) . $req ),
		array( 'web', __( 'Website', 'qa-test' ) ),
	);

	register_setting(
		'qa_test_options',
		'qa_test_options',
		array(
			'type'              => 'array',
			'sanitize_callback' => 'plugin_options_validate',
			'default'           => qa_test_defaults(),
		)
	);
	add_settings_section( 'plugin_main', __( 'Settings', 'qa-test' ), '__return_false', 'qa-test-settings' );
	foreach ( $fields as $field ) {
		$id = QTSLUG . '_' . $field[0];
		add_settings_field( $id, $field[1], QTSLUG . '_' . $field[0] . '_field', 'qa-test-settings', 'plugin_main', array( 'label_for' => $id ) );
	}
}

/**
 * Render one field.
 *
 * @param string $name  Option key.
 * @param string $type  Input type or 'select'.
 * @param array  $attrs Extra attributes (values for select under 'options', help text under 'tip').
 */
function qa_test_output_field( $name, $type, $attrs = array() ) {
	$options = qa_test_get_options();
	$value   = (string) $options[ $name ];
	$tip     = isset( $attrs['tip'] ) ? $attrs['tip'] : '';
	$extra   = '';
	foreach ( $attrs as $k => $v ) {
		if ( in_array( $k, array( 'tip', 'options' ), true ) ) {
			continue;
		}
		$extra .= true === $v ? ' ' . esc_attr( $k ) : sprintf( ' %s="%s"', esc_attr( $k ), esc_attr( $v ) );
	}
	if ( '' !== $tip ) {
		$extra .= sprintf( ' aria-describedby="%s-description"', esc_attr( $name ) );
	}

	if ( 'select' === $type ) {
		printf( '<select id="%1$s" name="qa_test_options[%1$s]"%2$s>', esc_attr( $name ), $extra ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- built from escaped parts.
		echo '<option value="">' . esc_html__( 'Choose...', 'qa-test' ) . '</option>';
		foreach ( $attrs['options'] as $val => $label ) {
			printf( '<option value="%s"%s>%s</option>', esc_attr( $val ), selected( $value, (string) $val, false ), esc_html( $label ) );
		}
		echo '</select>';
	} else {
		// Double-encode so a literal "&amp;" typed by the user is shown back exactly.
		printf(
			'<input id="%1$s" name="qa_test_options[%1$s]" type="%2$s" class="regular-text" value="%3$s"%4$s />',
			esc_attr( $name ),
			esc_attr( $type ),
			htmlspecialchars( $value, ENT_QUOTES, 'UTF-8', true ),
			$extra // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- built from escaped parts.
		);
	}
	if ( '' !== $tip ) {
		printf( '<p class="description" id="%s-description">%s</p>', esc_attr( $name ), esc_html( $tip ) );
	}
}

// phpcs:disable Squiz.Commenting.FunctionComment.Missing
function qa_test_fullname_field() {
	qa_test_output_field( 'qa_test_fullname', 'text', array( 'required' => true, 'aria-required' => 'true', 'autocomplete' => 'name', 'maxlength' => '100' ) );
}
function qa_test_nickname_field() {
	qa_test_output_field( 'qa_test_nickname', 'text', array( 'required' => true, 'aria-required' => 'true', 'autocomplete' => 'nickname', 'maxlength' => '50' ) );
}
function qa_test_address_field() {
	qa_test_output_field( 'qa_test_address', 'text', array( 'autocomplete' => 'street-address', 'maxlength' => '500' ) );
}
function qa_test_email_field() {
	qa_test_output_field( 'qa_test_email', 'email', array( 'required' => true, 'aria-required' => 'true', 'autocomplete' => 'email' ) );
}
function qa_test_web_field() {
	qa_test_output_field( 'qa_test_web', 'url', array( 'placeholder' => 'https://', 'tip' => __( 'Website address including protocol (http:// or https://)', 'qa-test' ) ) );
}
function qa_test_dob_d_field() {
	qa_test_output_field( 'qa_test_dob_d', 'number', array( 'min' => '1', 'max' => '31', 'step' => '1', 'autocomplete' => 'bday-day' ) );
}
function qa_test_dob_m_field() {
	qa_test_output_field( 'qa_test_dob_m', 'select', array( 'options' => qa_test_months(), 'autocomplete' => 'bday-month' ) );
}
function qa_test_dob_y_field() {
	qa_test_output_field( 'qa_test_dob_y', 'text', array( 'inputmode' => 'numeric', 'pattern' => '[0-9]{4}', 'maxlength' => '4', 'autocomplete' => 'bday-year' ) );
}
// phpcs:enable

/**
 * Trim normal and Unicode spaces (for example U+00A0).
 *
 * @param mixed $value Raw value.
 * @return string
 */
function qa_test_clean( $value ) {
	$value = is_scalar( $value ) ? (string) $value : '';
	return (string) preg_replace( '/^[\s\p{Z}]+|[\s\p{Z}]+$/u', '', $value );
}

/**
 * Validate and sanitize the settings. Invalid fields keep their last saved value.
 *
 * @param mixed $input Submitted values.
 * @return array
 */
function plugin_options_validate( $input ) {
	static $reported = array();

	$input  = is_array( $input ) ? $input : array();
	$old    = qa_test_get_options();
	$out    = $old;
	$errors = array();
	$get    = function ( $key ) use ( $input ) {
		return qa_test_clean( isset( $input[ $key ] ) ? wp_unslash( $input[ $key ] ) : '' );
	};

	// Full Name: required; letters in any script, spaces, dots, hyphens and apostrophes; at least one letter.
	$name = $get( 'qa_test_fullname' );
	if ( '' === $name ) {
		$errors['fullname'] = __( 'Full Name is a required field.', 'qa-test' );
	} elseif ( ! preg_match( "/^[\p{L}\p{M}][\p{L}\p{M} .'’-]*$/u", $name ) || ! preg_match( '/\p{L}/u', $name ) ) {
		$errors['fullname'] = __( 'Full Name may contain only letters, spaces, dots, hyphens and apostrophes.', 'qa-test' );
	} else {
		$out['qa_test_fullname'] = sanitize_text_field( $name );
	}

	// Nickname: required.
	$nick = $get( 'qa_test_nickname' );
	if ( '' === $nick ) {
		$errors['nickname'] = __( 'Nickname is a required field.', 'qa-test' );
	} else {
		$out['qa_test_nickname'] = sanitize_text_field( $nick );
	}

	// Address: optional.
	$out['qa_test_address'] = sanitize_text_field( $get( 'qa_test_address' ) );

	// Email: required and valid.
	$email = $get( 'qa_test_email' );
	if ( '' === $email ) {
		$errors['email'] = __( 'Email Address is a required field.', 'qa-test' );
	} elseif ( ! is_email( $email ) || false !== strpos( $email, '..' ) ) {
		$errors['email'] = __( 'Email Address is not valid.', 'qa-test' );
	} else {
		$out['qa_test_email'] = sanitize_email( $email );
	}

	// Website: optional; http or https only. Can be changed and cleared.
	$web = $get( 'qa_test_web' );
	if ( '' === $web ) {
		$out['qa_test_web'] = '';
	} elseif ( false === filter_var( $web, FILTER_VALIDATE_URL ) || ! in_array( strtolower( (string) wp_parse_url( $web, PHP_URL_SCHEME ) ), array( 'http', 'https' ), true ) ) {
		$errors['web'] = __( 'Website must be a full address starting with http:// or https://.', 'qa-test' );
	} else {
		$out['qa_test_web'] = esc_url_raw( $web, array( 'http', 'https' ) );
	}

	// Date of birth: each part optional; digits only; real calendar date when all parts are given.
	$d   = $get( 'qa_test_dob_d' );
	$m   = $get( 'qa_test_dob_m' );
	$y   = $get( 'qa_test_dob_y' );
	$max = 2017; // Stated in the original message; see the question in the header.
	$dob = true;
	if ( '' !== $d && ( ! ctype_digit( $d ) || (int) $d < 1 || (int) $d > 31 ) ) {
		$errors['dob_d'] = __( 'Date of Birth Day must be a number from 1 to 31.', 'qa-test' );
		$dob             = false;
	}
	if ( '' !== $m && ! array_key_exists( $m, qa_test_months() ) ) {
		$errors['dob_m'] = __( 'Date of Birth Month is not valid.', 'qa-test' );
		$dob             = false;
	}
	if ( '' !== $y && ( ! preg_match( '/^\d{4}$/', $y ) || (int) $y < 1900 || (int) $y > $max ) ) {
		/* translators: %d: latest allowed year. */
		$errors['dob_y'] = sprintf( __( 'Date of Birth Year must be between 1900 and %d.', 'qa-test' ), $max );
		$dob             = false;
	}
	if ( $dob && '' !== $d && '' !== $m && ! checkdate( (int) $m, (int) $d, '' !== $y ? (int) $y : 2000 ) ) {
		$errors['dob'] = __( 'Date of Birth is not a real date.', 'qa-test' );
		$dob           = false;
	}
	if ( $dob ) {
		$out['qa_test_dob_d'] = '' === $d ? '' : (string) (int) $d;
		$out['qa_test_dob_m'] = $m;
		$out['qa_test_dob_y'] = $y;
	}

	// One notice per problem, even though WordPress runs this callback twice on the first save.
	foreach ( $errors as $code => $message ) {
		if ( empty( $reported[ $code ] ) ) {
			add_settings_error( 'qa_test_options', 'qa_test_' . $code, $message, 'error' );
			$reported[ $code ] = true;
		}
	}

	return $out;
}

/**
 * Remove the stored option when the plugin is deleted.
 */
function qa_test_uninstall() {
	delete_option( 'qa_test_options' );
}
register_uninstall_hook( __FILE__, 'qa_test_uninstall' );
