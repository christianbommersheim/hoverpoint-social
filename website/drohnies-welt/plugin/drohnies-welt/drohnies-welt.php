<?php
/**
 * Plugin Name: Drohnies Welt
 * Description: Zeigt auf der Seite /drohnie/ Drohnies eigene Webseite (ohne Theme, ohne Statistik). Quelle: Repo hoverpoint-social, Ordner website/drohnies-welt.
 * Version: 1.1.0
 * Author: Hoverpoint
 */
if (!defined('ABSPATH')) exit;
/* Druckdateien: ab 01.01.2027, 00:00 Uhr deutscher Zeit für alle. Die ZIPs liegen nur auf dem Server, nicht im Repo. */
const DW_FREI_AB = 1798758000;
const DW_DATEIEN = [
    'schluesselanhaenger' => ['drohnie-schluesselanhaenger.zip', 'ebf3e38e0864275d22dac924f55a51b522c6a8b1fbb52f62807eb8b24e57409c'],
    'figur' => ['drohnie-mit-landeplatz.zip', 'c378484c7953073ac45c9501d948c472d6e3d8e665df449d4edf8ed52cfc22f6'],
];
function dw_pfad($id) {
    return wp_upload_dir(null, false)['basedir'] . '/drohnies-welt/' . wp_hash('druckdatei-' . $id) . '.zip';
}
/* Ablage: nimmt ausschließlich genau diese beiden Dateien an (Prüfsumme) und jede nur einmal. */
add_action('rest_api_init', function () {
    register_rest_route('drohnies-welt/v1', '/ablage/(?P<id>[a-z]+)', [
        'methods' => 'POST',
        'permission_callback' => '__return_true',
        'callback' => function ($r) {
            $id = $r['id'];
            if (!isset(DW_DATEIEN[$id])) return new WP_Error('unbekannt', 'Unbekannte Datei', ['status' => 404]);
            $p = dw_pfad($id);
            if (file_exists($p)) return ['da' => true];
            $b = $r->get_body();
            if (!hash_equals(DW_DATEIEN[$id][1], hash('sha256', $b))) return new WP_Error('falsch', 'Prüfsumme stimmt nicht', ['status' => 400]);
            wp_mkdir_p(dirname($p));
            file_put_contents(dirname($p) . '/.htaccess', "Require all denied\n");
            file_put_contents(dirname($p) . '/index.html', '');
            return ['neu' => file_put_contents($p, $b) === strlen($b)];
        },
    ]);
});
add_action('template_redirect', function () {
    if (!is_page('drohnie') || is_admin()) return;
    $id = isset($_GET['datei']) ? sanitize_key($_GET['datei']) : '';
    if ($id !== '' && isset(DW_DATEIEN[$id])) {
        nocache_headers();
        $p = dw_pfad($id);
        if ((time() < DW_FREI_AB && !current_user_can('manage_options')) || !is_readable($p)) {
            wp_safe_redirect(home_url('/drohnie/#mitnehmen'));
            exit;
        }
        while (ob_get_level()) ob_end_clean();
        header('Content-Type: application/zip');
        header('Content-Length: ' . filesize($p));
        header('Content-Disposition: attachment; filename="' . DW_DATEIEN[$id][0] . '"');
        readfile($p);
        exit;
    }
    $f = __DIR__ . '/seite.html';
    if (!is_readable($f)) return;
    if (!defined('DONOTCACHEPAGE')) define('DONOTCACHEPAGE', true);
    status_header(200);
    header('Content-Type: text/html; charset=UTF-8');
    header('Cache-Control: public, max-age=600');
    readfile($f);
    exit;
}, 0);
