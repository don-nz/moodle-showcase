#!/usr/bin/env bash
# Apply the showcase brand (docs/brand/style-guide.md) to Moodle's Boost theme.
#
# Run on the Moodle server:   sudo bash moodle-theme.sh
# It is safe to run again: it saves the current values to /root/moodle-theme-backup-<time>.txt
# first, then sets the brand colour, the Boost SCSS and the font link, and purges caches.
#
# The logos and favicon are uploaded by hand (Site administration > Appearance > Logos);
# see docs/server-setup.md.
set -euo pipefail

MOODLE=/var/www/moodle
CFG="sudo -u www-data php $MOODLE/admin/cli/cfg.php"

[ "$(id -u)" -eq 0 ] || { echo "Run with sudo."; exit 1; }
[ -f "$MOODLE/config.php" ] || { echo "Moodle not found in $MOODLE."; exit 1; }
cd /tmp   # www-data can't chdir into the caller's home

backup=/root/moodle-theme-backup-$(date +%Y%m%d-%H%M%S).txt
{
  for name in brandcolor scsspre scss; do
    echo "===== theme_boost/$name"; $CFG --component=theme_boost --name=$name || true
  done
  echo "===== core/additionalhtmlhead"; $CFG --name=additionalhtmlhead || true
} > "$backup"
echo "Saved current settings to $backup"

# ---- Raw initial SCSS: Bootstrap variables, set before Boost builds its CSS
read -r -d '' SCSSPRE <<'EOF' || true
// Showcase brand: colours and fonts (docs/brand/style-guide.md)
$primary: #0443a8;
$info: #0a7ea4;
$success: #15803d;
$danger: #dc2626;

$body-bg: #f6f9fc;
$body-color: #1e293b;
$link-color: #0443a8;
$card-border-color: #d8e3ef;

$font-family-sans-serif: 'Atkinson Hyperlegible Next', 'Atkinson Hyperlegible', Arial, sans-serif;
$font-size-base: 0.984rem;   // Atkinson runs small: Boost's 0.9375rem x 1.05
$headings-font-family: 'Raleway', 'Segoe UI', Arial, sans-serif;
$headings-font-weight: 700;
$headings-color: #0a2a5c;

$border-radius: 0.5rem;
$border-radius-sm: 0.375rem;
$border-radius-lg: 0.875rem;
EOF

# ---- Raw SCSS: rules added after Boost's own
read -r -d '' SCSS <<'EOF' || true
// Showcase brand: rules (docs/brand/style-guide.md)

// Raleway draws old-style numbers by default; headings need full-height ones
h1, h2, h3, h4, h5, h6, .h1, .h2, .h3, .h4, .h5, .h6 { font-variant-numeric: lining-nums; }

// ---- Top bar: the dark brand gradient, as in the quiz header
$aht-bar-text: #e2e8f0;
.navbar.fixed-top {
  background: linear-gradient(135deg, #071326 0%, #0a2a5c 45%, #0443a8 100%) !important;
  border-bottom: 0;
  --bs-body-color: #{$aht-bar-text};
  --bs-navbar-color: #{$aht-bar-text};
  --bs-navbar-hover-color: #fff;
  --bs-navbar-active-color: #fff;
  --bs-navbar-brand-color: #fff;
  --bs-navbar-brand-hover-color: #fff;
  --bs-nav-link-color: #{$aht-bar-text};
  --bs-nav-link-hover-color: #fff;
  color: $aht-bar-text;

  // !important: Boost colours these with more specific rules of its own
  .navbar-brand, .site-name, .nav-link, .icon, .btn, label, .form-check-label,
  .usermenu .login, .usermenu .login a, .editmode-switch-form label {
    color: $aht-bar-text !important;
  }
  .nav-link:hover, .nav-link:focus, .btn:hover .icon { color: #fff !important; }
  .primary-navigation .navigation .nav-link.active,
  .primary-navigation .navigation .nav-link[aria-current="true"] {
    background: rgba(10, 185, 226, 0.18) !important;
    color: #fff !important;
    border-bottom-color: #0ab9e2 !important;
  }
  .divider { border-left-color: rgba(255, 255, 255, 0.25); }

  // menus that open from the bar stay light, with normal text
  .dropdown-menu, .popover-region-container {
    --bs-body-color: #1e293b;
    color: #1e293b;
    .icon, a, label, .nav-link, .form-check-label { color: inherit !important; }
  }
}

// ---- Buttons and progress
.btn { border-radius: 999px; }
.btn-group > .btn, .input-group > .btn { border-radius: $border-radius; }
.progress-bar { background: linear-gradient(90deg, #0443a8, #0ab9e2); }

// ---- Login page: obsidian background, white card
#page-login-index {
  background: linear-gradient(135deg, #040b17 0%, #071326 55%, #0443a8 100%) fixed;
  #page, #page-wrapper, #topofscroll { background: transparent; }
  .login-container {
    background: #fff !important;
    color: #1e293b;
    padding: 2rem 2.5rem;
    border-radius: $border-radius-lg;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.45);
  }
  .login-container .form-control { background-color: #fff; color: #1e293b; }
}
EOF

HEAD='<!-- showcase brand fonts -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Raleway:wght@600;700;800&family=Atkinson+Hyperlegible+Next:wght@400;500;700&family=Share+Tech+Mono&display=swap" rel="stylesheet">'

$CFG --component=theme_boost --name=brandcolor --set='#0443a8'
$CFG --component=theme_boost --name=scsspre --set="$SCSSPRE"
$CFG --component=theme_boost --name=scss --set="$SCSS"
$CFG --name=additionalhtmlhead --set="$HEAD"
sudo -u www-data php $MOODLE/admin/cli/purge_caches.php

echo "Done. Reload Moodle (Ctrl+Shift+R). To undo, copy the values back from $backup."
