<?php
/**
 * Plugin Name: Drohnies Welt
 * Description: Zeigt auf der Seite /drohnie/ Drohnies eigene Webseite (ohne Theme, ohne Statistik). Quelle: Repo hoverpoint-social, Ordner website/drohnies-welt.
 * Version: 1.0.0
 * Author: Hoverpoint
 */
if (!defined('ABSPATH')) exit;
add_action('template_redirect', function () {
    if (!is_page('drohnie') || is_admin()) return;
    $f = __DIR__ . '/seite.html';
    if (!is_readable($f)) return;
    if (!defined('DONOTCACHEPAGE')) define('DONOTCACHEPAGE', true);
    status_header(200);
    header('Content-Type: text/html; charset=UTF-8');
    header('Cache-Control: public, max-age=600');
    readfile($f);
    exit;
}, 0);
