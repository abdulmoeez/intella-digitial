"""Case studies: prototype pages (Code/frontend/pages/case-study-*.html) → WordPress content and theme files.

Run from bin/import:   python3 extract_case_studies.py

What it writes:
  mu-plugins/intella-core/case-studies/<slug>.json   One case study: title, slug, excerpt, SEO, blocks.
  mu-plugins/intella-core/case-studies/manifest.json Order and a content hash. intella-core installs or updates
                                                     the posts when the hash changes (no WP-CLI needed on deploy).
  theme/intella/assets/css/custom/case-study.css      The case study styles (prototype CSS + a few shared rules).
  theme/intella/assets/js/modules/case-study.js       Reveal, count-up and video controls.
  theme/intella/assets/images/case-studies/            Screenshots, videos and photos.

Each <section> of a page becomes a Custom section block (one-off HTML, styles in custom/case-study.css), except the
closing proposal form, which becomes the shared Get in touch block. Images point at the theme with {{theme}}.
"""
import hashlib, json, re, shutil
from lib import FRONTEND, THEME, read, text, top_sections, url

ROOT = THEME.parents[1]
OUT = ROOT / 'mu-plugins' / 'intella-core' / 'case-studies'

# Prototype file → WordPress slug under /case-studies/, in display order. The first two keep their live URLs.
CASES = {
    'case-study-cupello.html': 'cupello-modernizing-football-coaching-technology',
    'case-study-the-other-glasses.html': 'the-other-glasses-luxury-eyewear-e-commerce-experience-intella-digital',
    'case-study-incupoint.html': 'incupoint',
    'case-study-webqa.html': 'webqa',
    'case-study-bizticle.html': 'bizticle',
    'case-study-compliancequest.html': 'compliancequest',
    'case-study-orca-towing.html': 'orca-towing',
    'case-study-la-belle-baguette.html': 'la-belle-baguette',
    'case-study-easycoach.html': 'easycoach',
    'case-study-helcim.html': 'helcim',
}
# The client named in each case study's quote, if it has one (a Testimonial post with this title).
QUOTES = {
    'case-study-cupello.html': ['David Clarke', 'Andra-Simina Mocanu'],
    'case-study-the-other-glasses.html': ['Andra-Simina Mocanu', 'David Clarke'],
}
DEFAULT_PEOPLE = ['David Clarke', 'Andra-Simina Mocanu']

# Extra shared rules the case study markup uses that the theme doesn't have yet (copied from the prototype CSS).
SHARED_CSS = '''
/* ---- Shared prototype rules used by the case studies (from Code/frontend/assets/css) ---- */
.csx-hero .breadcrumb { margin-block-end: var(--space-lg); font-size: var(--text-sm); contain: inline-size; }
.csx-hero .breadcrumb ol { display: flex; flex-wrap: nowrap; align-items: baseline; min-width: 0; margin: 0; padding: 0; list-style: none; white-space: nowrap; }
.csx-hero .breadcrumb li { flex: 0 0 auto; min-width: 0; }
.csx-hero .breadcrumb li + li::before { content: "/"; margin-inline: 0.4rem; color: rgb(255 255 255 / 0.4); }
.csx-hero .breadcrumb li:last-child { flex: 0 1 auto; overflow: hidden; text-overflow: ellipsis; }

.post-tags { display: flex; flex-wrap: wrap; gap: 0.35rem; margin: 0 0 var(--space-sm); padding: 0; list-style: none; }
.post-tags li { padding: 0.2rem 0.65rem; border-radius: var(--radius-pill); background: var(--color-lavender); color: var(--color-btn-top); font-size: var(--text-xs); font-weight: var(--weight-medium); }
.post-tags--light li { background: rgb(255 255 255 / 0.12); color: var(--color-on-dark); }

.next-case { display: grid; gap: var(--space-sm); padding: 2rem; border: 1px solid var(--color-cream-deep); border-radius: var(--radius-xl); background: var(--color-paper); text-decoration: none; transition: transform 250ms ease, box-shadow var(--transition); }
.next-case:hover { transform: translateY(-3px); box-shadow: var(--shadow-card); }
.next-case__title { color: var(--color-ink); font-family: var(--font-heading); font-size: clamp(1.5rem, 1.2rem + 1vw, 2.1rem); font-weight: var(--weight-bold); letter-spacing: -0.02em; line-height: 1.15; }
.next-case__more { display: inline-flex; align-items: center; gap: 0.4rem; color: var(--color-ink); font-weight: var(--weight-semibold); }
.next-case__more svg { width: 1rem; height: 1rem; color: var(--color-accent); }

/* ---- Case studies listing (archive-case-study.php) ---- */
.csx-hero--list { padding-block: var(--space-2xl) var(--space-section); }
.csx-hero--list .container { position: relative; }
.csx-list { display: grid; gap: var(--space-xl); margin: 0; padding: 0; list-style: none; }
.csx-list__link { display: grid; height: 100%; overflow: hidden; border: 1px solid var(--color-cream-deep); border-radius: var(--radius-xl); background: var(--color-paper); color: inherit; text-decoration: none; transition: transform 250ms ease, box-shadow var(--transition); }
.csx-list__link:hover { transform: translateY(-4px); box-shadow: var(--shadow-card); }
.csx-list__image { display: block; aspect-ratio: 16 / 10; overflow: hidden; background: var(--color-lavender); }
.csx-list__image img { display: block; width: 100%; height: 100%; object-fit: cover; object-position: top; transition: transform 600ms ease; }
.csx-list__link:hover .csx-list__image img { transform: scale(1.04); }
.csx-list__mark { display: grid; place-items: center; height: 100%; padding: var(--space-xl); background: var(--gradient-plum); color: var(--color-on-dark); font-family: var(--font-heading); font-size: var(--text-2xl); font-weight: var(--weight-bold); text-align: center; }
.csx-list__body { display: grid; gap: var(--space-sm); align-content: start; padding: var(--space-xl); }
.csx-list__client { color: var(--color-accent); font-size: var(--text-xs); font-weight: var(--weight-semibold); letter-spacing: 0.14em; text-transform: uppercase; }
.csx-list__title { color: var(--color-ink); font-family: var(--font-heading); font-size: var(--text-xl); font-weight: var(--weight-bold); line-height: 1.2; }
.csx-list__text { color: var(--color-text); }
@media (min-width: 48rem) { .csx-list { grid-template-columns: repeat(2, 1fr); } }
@media (prefers-reduced-motion: reduce) { .csx-list__link, .csx-list__image img { transition: none; } }
'''


def theme_html(html):
    """Prototype HTML → stored block HTML: theme files via {{theme}}, page links → WordPress paths."""
    html = re.sub(r'(src|poster|href)="(?:\.\./)+(assets/[^"?#]+)[^"]*"', r'\1="{{theme}}/\2"', html)
    html = re.sub(r'href="([^"#:]+\.html)((?:#[^"]*)?)"', lambda m: f'href="{link(m.group(1))}{m.group(2)}"', html)
    return html.strip()


def link(href):
    name = href.split('/')[-1]
    if name in CASES:
        return f'/case-studies/{CASES[name]}/'
    return url(href)


def meta(page, name):
    m = re.search(r'<meta name="' + name + r'" content="([^"]*)"', page)
    return text(m.group(1)) if m else ''


def build(file):
    page = read(file)
    title = text(re.search(r'<title>(.*?)</title>', page).group(1)).split(' | ')[0]
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S)
    client = text(re.search(r'aria-current="page">(.*?)</li>', page).group(1))
    blocks = []
    for marker, html in top_sections(page):
        if 'cta-panel' in html:  # The closing proposal form → the shared Get in touch block.
            blocks.append({'name': 'intella/get-in-touch', 'attrs': {
                'title': 'Let’s build something <em>like this for you</em>',
                'lead': 'Tell us about your project. We’ll reply with ideas and a proposal.',
                'people': [f'post:testimonial:{n}' for n in QUOTES.get(file, DEFAULT_PEOPLE)],
                'messageHint': 'What would you like to build or improve? *',
                'service': 'case-study-' + CASES[file],  # Shows which case study a lead came from.
            }})
            continue
        uses_js = bool(re.search(r'data-csx-|csx-results|csx-frames', html))
        blocks.append({'name': 'intella/custom-section', 'attrs': {
            'label': marker or text(re.search(r'<h[12][^>]*>(.*?)</h[12]>', html, re.S).group(1))[:60],
            'html': theme_html(html),
            'css': 'case-study',
            'modules': ['@intella/case-study'] if uses_js else [],
        }})
    hero = blocks[0]['attrs'].get('html', '') if blocks else ''
    card = re.search(r'(?:poster|src)="\{\{theme\}\}/([^"]+\.(?:jpg|png|webp))"', hero)
    return {
        'title': title,
        'card': card.group(1) if card else '',
        'h1': text(h1.group(1)) if h1 else title,
        'client': client,
        'slug': CASES[file],
        'excerpt': meta(page, 'description'),
        'seo': {'title': text(re.search(r'<title>(.*?)</title>', page).group(1)), 'description': meta(page, 'description')},
        'blocks': blocks,
    }


def copy_assets():
    css = (FRONTEND / 'assets' / 'css' / 'case-study.css').read_text(encoding='utf-8')
    (THEME / 'assets' / 'css' / 'custom' / 'case-study.css').write_text(css + SHARED_CSS, encoding='utf-8')
    js = (FRONTEND / 'assets' / 'js' / 'case-study.js').read_text(encoding='utf-8')
    (THEME / 'assets' / 'js' / 'modules' / 'case-study.js').write_text(js, encoding='utf-8')
    src, dst = FRONTEND / 'assets' / 'images' / 'case-studies', THEME / 'assets' / 'images' / 'case-studies'
    shutil.copytree(src, dst, dirs_exist_ok=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    copy_assets()
    order, digest = [], hashlib.md5()
    for file, slug in CASES.items():
        data = build(file)
        body = json.dumps(data, indent=1, ensure_ascii=False)
        (OUT / f'{slug}.json').write_text(body, encoding='utf-8')
        digest.update(body.encode())
        order.append(slug)
        print(f'{file} → /case-studies/{slug}/ ({len(data["blocks"])} blocks)')
    (OUT / 'manifest.json').write_text(json.dumps({'version': digest.hexdigest(), 'order': order}, indent=1), encoding='utf-8')
    print('manifest', digest.hexdigest())


if __name__ == '__main__':
    main()
