<?php
// White-box unit tests for plugin_options_validate() with minimal WordPress stubs.
// Usage: php -n tests/validate_test.php /path/to/qa-applicants-task.php
error_reporting( E_ALL );
ini_set( 'display_errors', '0' );
$GLOBALS['php_warnings'] = array();
set_error_handler( function ( $no, $str, $file, $line ) {
	$GLOBALS['php_warnings'][] = basename( $file ) . ":$line $str";
	return true;
} );

define( 'WPINC', 'wp-includes' );
$GLOBALS['stored'] = false;
$GLOBALS['errors'] = array();
function add_action() {}
function get_option( $name ) { return $GLOBALS['stored']; }
function add_settings_error( $setting, $code, $message ) { $GLOBALS['errors'][] = $message; }
// is_email(): same shape rules as core (local@domain.tld, tld 2+ letters).
function is_email( $e ) { return preg_match( '/^[^@\s]+@[^@\s.]+(\.[^@\s.]+)*\.[a-z]{2,}$/i', $e ) ? $e : false; }

require $argv[1];

$valid = array(
	'qa_test_fullname' => 'John Smith', 'qa_test_nickname' => 'johnny', 'qa_test_address' => 'Rua A 1',
	'qa_test_dob_d' => '15', 'qa_test_dob_m' => '6', 'qa_test_dob_y' => '1990',
	'qa_test_email' => 'john@example.com', 'qa_test_web' => 'https://example.com',
);

function run( $input, $stored = false ) {
	$GLOBALS['stored'] = $stored;
	$GLOBALS['errors'] = array();
	$GLOBALS['php_warnings'] = array();
	$out = plugin_options_validate( $input );
	return array( $out, $GLOBALS['errors'], $GLOBALS['php_warnings'] );
}

$pass = 0; $fail = 0;
function check( $name, $ok, $detail = '' ) {
	global $pass, $fail;
	$ok ? $pass++ : $fail++;
	printf( "%s  %s%s\n", $ok ? 'PASS' : 'FAIL', $name, $detail !== '' ? "  -> $detail" : '' );
}

// U01 nickname persisted
list( $o ) = run( $valid );
check( 'U01 nickname is returned for saving', isset( $o['qa_test_nickname'] ), 'keys: ' . implode( ',', array_keys( $o ) ) );
// U02 website saved on a fresh install
check( 'U02 website saved on fresh install', ( $o['qa_test_web'] ?? null ) === 'https://example.com', var_export( $o['qa_test_web'] ?? null, true ) );
// U03 website can be changed later
list( $o ) = run( array_merge( $valid, array( 'qa_test_web' => 'https://new.org' ) ), array( 'qa_test_web' => 'https://old.org' ) );
check( 'U03 website can be changed', ( $o['qa_test_web'] ?? null ) === 'https://new.org', var_export( $o['qa_test_web'] ?? null, true ) );
// U04 second sanitize pass on first save (core calls the callback again on add_option)
list( $first ) = run( $valid );
list( $o2, $e2, $w2 ) = run( $first );
check( 'U04 re-validating its own output raises no error', ! $e2, implode( ' | ', $e2 ) );
// U05 valid input raises no PHP warnings on a fresh install
list( , , $w ) = run( $valid );
check( 'U05 no PHP warnings on fresh install', ! $w, implode( ' | ', $w ) );
// U06 invalid value kept out of storage
list( $o, $e ) = run( array_merge( $valid, array( 'qa_test_fullname' => 'John2' ) ), array( 'qa_test_fullname' => 'John Smith' ) );
check( 'U06 invalid full name not stored', $o['qa_test_fullname'] !== 'John2', 'stored ' . $o['qa_test_fullname'] . ' with error: ' . implode( ' | ', $e ) );
// U07 empty email rejected (field marked required)
list( , $e ) = run( array_merge( $valid, array( 'qa_test_email' => '' ) ) );
check( 'U07 empty required email rejected', (bool) $e );
// U08 empty nickname rejected (field marked required)
list( , $e ) = run( array_merge( $valid, array( 'qa_test_nickname' => '' ) ) );
check( 'U08 empty required nickname rejected', (bool) $e );
// U09 empty address accepted (field not marked required)
list( , $e ) = run( array_merge( $valid, array( 'qa_test_address' => '' ) ) );
check( 'U09 empty optional address accepted', ! $e, implode( ' | ', $e ) );
// U10-U13 year boundaries vs the message "between 1900 and 2017"
foreach ( array( '1900' => true, '1969' => true, '2017' => true, '2018' => false, '1899' => false ) as $y => $should_pass ) {
	list( , $e ) = run( array_merge( $valid, array( 'qa_test_dob_y' => (string) $y ) ) );
	check( "U10 year $y " . ( $should_pass ? 'accepted' : 'rejected' ), $should_pass ? ! $e : (bool) $e, implode( ' | ', $e ) );
}
// U14 non-numeric year rejected
list( , $e ) = run( array_merge( $valid, array( 'qa_test_dob_y' => '1990abc' ) ) );
check( 'U14 year "1990abc" rejected', (bool) $e );
// U15 empty optional year accepted
list( , $e ) = run( array_merge( $valid, array( 'qa_test_dob_y' => '' ) ) );
check( 'U15 empty optional year accepted', ! $e, implode( ' | ', $e ) );
// U16 day range
foreach ( array( '0', '32', '-5' ) as $d ) {
	list( , $e ) = run( array_merge( $valid, array( 'qa_test_dob_d' => $d ) ) );
	check( "U16 day $d rejected", (bool) $e );
}
// U17 impossible date
list( , $e ) = run( array_merge( $valid, array( 'qa_test_dob_d' => '31', 'qa_test_dob_m' => '2' ) ) );
check( 'U17 31 February rejected', (bool) $e );
// U18 month outside the list
list( , $e ) = run( array_merge( $valid, array( 'qa_test_dob_m' => '13' ) ) );
check( 'U18 month 13 rejected', (bool) $e );
// U19 one error per problem
list( , $e ) = run( array_merge( $valid, array( 'qa_test_fullname' => 'John_2' ) ) );
check( 'U19 "John_2" gives one error, not two', count( $e ) === 1, count( $e ) . ' errors' );
// U20 hyphenated name accepted
list( , $e ) = run( array_merge( $valid, array( 'qa_test_fullname' => 'Mary-Jane Watson' ) ) );
check( 'U20 "Mary-Jane Watson" accepted', ! $e, implode( ' | ', $e ) );
// U21 symbols rejected
list( , $e ) = run( array_merge( $valid, array( 'qa_test_fullname' => 'J@hn! #Smith' ) ) );
check( 'U21 "J@hn! #Smith" rejected', (bool) $e );
// U22 javascript: URL rejected
list( , $e ) = run( array_merge( $valid, array( 'qa_test_web' => 'javascript://%0Aalert(1)' ) ) );
check( 'U22 javascript: URL rejected', (bool) $e );
// U23 missing keys (e.g. a field removed from the form) do not raise warnings
list( , , $w ) = run( array( 'qa_test_fullname' => 'John Smith' ), array() );
check( 'U23 partial input raises no PHP warnings', ! $w, count( $w ) . ' warnings, e.g. ' . ( $w[0] ?? '' ) );
// U24 stored data is sanitised
list( $o ) = run( array_merge( $valid, array( 'qa_test_address' => '<script>x</script>Rua' ) ) );
check( 'U24 tags stripped before storage', strpos( $o['qa_test_address'], '<script>' ) === false, $o['qa_test_address'] );

printf( "\nPHP %s: %d passed, %d failed\n", PHP_VERSION, $pass, $fail );
