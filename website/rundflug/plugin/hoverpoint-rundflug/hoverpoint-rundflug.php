<?php
/**
 * Plugin Name: Hoverpoint Rundflug
 * Description: Zeigt unter /rundflug/ den Rundflug in 3D (eigene Seite ohne Theme, ohne Statistik, ohne fremde Server). Quelle: Repo hoverpoint-social, Ordner website/rundflug.
 * Version: 0.1.0
 * Author: Hoverpoint
 */
if (!defined('ABSPATH')) exit;
/* Vorschau: Die Seite ist nirgends verlinkt und für Suchmaschinen gesperrt. Zum Start auf false setzen. */
const HPRF_VORSCHAU = true;
add_action('template_redirect', function () {
    $basis = rtrim((string) wp_parse_url(home_url('/'), PHP_URL_PATH), '/');
    $pfad = (string) wp_parse_url($_SERVER['REQUEST_URI'] ?? '', PHP_URL_PATH);
    if (rtrim($pfad, '/') !== $basis . '/rundflug') return;
    $f = __DIR__ . '/seite.html';
    if (!is_readable($f)) return;
    if (!defined('DONOTCACHEPAGE')) define('DONOTCACHEPAGE', true);
    status_header(200);
    header('Content-Type: text/html; charset=UTF-8');
    if (HPRF_VORSCHAU) {
        nocache_headers();
        header('X-Robots-Tag: noindex, nofollow');
    } else {
        header('Cache-Control: public, max-age=600');
    }
    readfile($f);
    exit;
}, 0);
