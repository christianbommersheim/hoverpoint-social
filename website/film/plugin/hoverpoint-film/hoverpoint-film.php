<?php
/**
 * Plugin Name: Hoverpoint Film
 * Description: Kinoband mit dem Hoverpoint-Film auf der deutschen Startseite, zwischen den Kennzahlen und „Der Unterschied“. Videos liegen auf dem eigenen Server, keine Cookies. Quelle: Repo hoverpoint-social, Ordner website/film.
 * Version: 1.0.1
 * Author: Hoverpoint
 */
if (!defined('ABSPATH')) exit;
const HPFILM_V = '1.0.1';
const HPFILM_SEITE = 18; /* deutsche Startseite; der Film hat deutsche Schrift */
add_action('wp_enqueue_scripts', function () {
    if (!is_page(HPFILM_SEITE)) return;
    wp_enqueue_style('hpfilm', plugins_url('film.css', __FILE__), [], HPFILM_V);
    wp_enqueue_script('hpfilm', plugins_url('film.js', __FILE__), [], HPFILM_V, ['in_footer' => true, 'strategy' => 'defer']);
});
add_filter('the_content', function ($c) {
    if (!is_page(HPFILM_SEITE) || !in_the_loop() || strpos($c, 'id="film"') !== false) return $c;
    $pos = strpos($c, '<section id="vergleich"');
    if ($pos === false) return $c; /* Aufbau geändert: lieber nichts zeigen als an falscher Stelle */
    $a = esc_url(plugins_url('a/', __FILE__));
    $ld = wp_json_encode([
        '@context' => 'https://schema.org', '@type' => 'VideoObject', 'name' => 'Hoverpoint – Alles für deinen Flug',
        'description' => 'Der Film zu Hoverpoint: Darf ich hier fliegen, wie ist der Wind da oben, und was gilt im Urlaub?',
        'thumbnailUrl' => [$a . 'hoverpoint-film-vorschau.jpg'], 'uploadDate' => '2027-01-02T00:00:00+01:00',
        'duration' => 'PT1M34S', 'contentUrl' => $a . 'hoverpoint-film-1080.mp4', 'inLanguage' => 'de',
    ], JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG);
    ob_start(); ?>
<section id="film" class="hpfilm" aria-labelledby="hpfilm-t" data-a="<?php echo $a; ?>">
<div class="hpfilm-bild" aria-hidden="true"><img src="<?php echo $a; ?>hoverpoint-film-poster.webp" alt="" width="1920" height="804" loading="lazy" decoding="async"><video muted loop playsinline preload="none" tabindex="-1"></video></div>
<div class="hpfilm-text"><div class="wrap">
<span class="lbl">Der Film</span>
<h2 id="hpfilm-t">Vom Schreibtisch mitten in den Flug.</h2>
<p>Darf ich hier fliegen? Wie ist der Wind da oben? Und im Urlaub? Drei Fragen, drei Flüge, 94 Sekunden.</p>
<button type="button" class="hpfilm-los"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="currentColor"/></svg><span>Film ansehen</span><small>1:34 · mit Ton</small></button>
</div></div>
<button type="button" class="hpfilm-pause" aria-pressed="false" aria-label="Hintergrundvideo anhalten" hidden><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path class="p" d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z" fill="currentColor"/><path class="s" d="M8 5v14l11-7z" fill="currentColor"/></svg></button>
<p class="hpfilm-note">In 3D gebaut, mit echtem Gelände. © swisstopo · © OpenStreetMap · BAZL · BFE</p>
<dialog class="hpfilm-kino" aria-label="Hoverpoint-Film"><video controls playsinline preload="none" poster="<?php echo $a; ?>hoverpoint-film-vorschau.jpg"></video><button type="button" class="hpfilm-zu" aria-label="Film schließen">×</button></dialog>
<script type="application/ld+json"><?php echo $ld; ?></script>
</section>
<?php
    return substr($c, 0, $pos) . preg_replace('/\n+/', "\n", ob_get_clean()) . substr($c, $pos);
}, 999);
