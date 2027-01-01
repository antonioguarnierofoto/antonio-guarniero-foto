from pathlib import Path
from urllib.parse import quote
import shutil, json, html, re

root = Path(__file__).resolve().parent
out = root / 'dist'

if out.exists():
    shutil.rmtree(out)

out.mkdir()

for name in ['assets', 'admin']:
    shutil.copytree(root / name, out / name)

shutil.copy2(root / 'calendario.html', out / 'calendario.html')

e = html.escape
cards = []

for f in sorted((root / 'gallerie').glob('*.json'), reverse=True):
    g = json.loads(f.read_text(encoding='utf-8'))
    title = e(g['title'])
    loc = e(g['location'])
    date = e(g['date'])
    cover = e(g['cover'])
    slug = f.stem

    immagini = list(g.get('photos') or [])
    cartella = (g.get('photo_folder') or '').strip()

    if cartella:
        folder = (root / cartella.lstrip('/')).resolve()
        assets = (root / 'assets').resolve()

        if folder.is_dir() and assets in folder.parents:
            presenti = {x['image'] for x in immagini}

            for img in sorted(folder.rglob('*')):
                if img.is_file() and img.suffix.lower() in (
                    '.jpg', '.jpeg', '.png', '.webp', '.avif'
                ):
                    url = '/' + quote(img.relative_to(root).as_posix(), safe='/')

                    if url not in presenti:
                        immagini.append({'image': url, 'caption': ''})
                        presenti.add(url)
        else:
            print(f'Cartella non valida: {cartella}')

    cards.append(
        f'<a class="shot" href="evento-{slug}.html">'
        f'<img loading="lazy" src="{cover}" alt="{title}">'
        f'<span>{date} · {loc}<br>{title}</span></a>'
    )

    photos = ''.join(
        f'<figure><a href="{e(x["image"])}">'
        f'<img loading="lazy" src="{e(x["image"])}" '
        f'alt="{e(x.get("caption") or g["title"])}"></a>'
        f'<figcaption>{e(x.get("caption") or "")}</figcaption></figure>'
        for x in immagini
    )

    (out / f'evento-{slug}.html').write_text(f'''
<!doctype html>
<html lang="it">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
body{{background:#101113;color:white;font:16px system-ui;margin:5%}}
a{{color:white}}
h1{{font-size:clamp(32px,6vw,72px)}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:16px}}
figure{{margin:0}}
img{{width:100%;height:auto}}
header img{{width:180px}}
figcaption{{padding:8px}}
</style>
<header>
<a href="index.html#events"><img src="assets/logo.webp" alt="Antonio Guarniero Foto"></a>
<p><a href="index.html#events">← Gallerie / Galleries</a></p>
</header>
<h1>{title}</h1>
<p>{date} · {loc}</p>
<p>{e(g.get('description') or '')}</p>
<p>{e(g.get('description_en') or '')}</p>
<main>{photos}</main>
</html>
''', encoding='utf-8')

s = (root / 'index.html').read_text(encoding='utf-8')

if cards:
    s = re.sub(
        r'<!--EVENTS_START-->.*?<!--EVENTS_END-->',
        lambda m: '<div class="grid">' + ''.join(cards) + '</div>',
        s,
        flags=re.S
    )

(out / 'index.html').write_text(s, encoding='utf-8')

# GOOGLE ANALYTICS - COOKIE CONSENT

analytics_js = r"""
(function () {
    const id = 'G-735FGPV5VW';
    const key = 'ag_analytics_consent';
    let consent = null;
    let started = false;

    try {
        consent = localStorage.getItem(key);
    } catch (e) {}

    window['ga-disable-' + id] = consent !== 'yes';

    function startAnalytics() {
        if (started) return;
        started = true;
        window['ga-disable-' + id] = false;
        window.dataLayer = window.dataLayer || [];

        function gtag() {
            window.dataLayer.push(arguments);
        }

        window.gtag = gtag;
        gtag('consent', 'default', {
            analytics_storage: 'denied',
            ad_storage: 'denied',
            ad_user_data: 'denied',
            ad_personalization: 'denied'
        });

        gtag('consent', 'update', {
            analytics_storage: 'granted'
        });

        gtag('js', new Date());
        gtag('config', id, {
            allow_google_signals: false,
            allow_ad_personalization_signals: false,
            cookie_expires: 15552000,
            cookie_update: false
        });

        const script = document.createElement('script');
        script.async = true;
        script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
        document.head.appendChild(script);
    }

    const banner = document.createElement('div');
    banner.style.cssText = 'position:fixed;bottom:15px;left:15px;right:15px;max-width:680px;margin:auto;background:#181818;color:white;padding:22px;border:1px solid #777;border-radius:12px;z-index:99999;font:16px Arial;box-shadow:0 6px 30px #0008';

    banner.innerHTML = `
        <button id="ag-close" aria-label="Rifiuta e chiudi"
        style="float:right;padding:8px">X</button>
        <strong>Privacy e cookie</strong>
        <p>Con il tuo consenso utilizziamo Google Analytics
        per conoscere le visite al sito. Puoi rifiutare
        e continuare a navigare normalmente.</p>
        <p>With your permission, we use Google Analytics
        to measure website visits.</p>
        <p><a style="color:white;text-decoration:underline"
        href="/privacy.html">Privacy e informazioni sui cookie</a></p>
        <button id="ag-yes"
        style="padding:12px;background:white;color:black;border:0">
        Accetta / Accept</button>
        <button id="ag-no"
        style="padding:12px;background:white;color:black;border:0">
        Rifiuta / Reject</button>
    `;

    document.body.appendChild(banner);

    const settings = document.createElement('button');
    settings.textContent = 'Preferenze cookie';
    settings.style.cssText = 'display:block;margin:20px auto;padding:10px;background:#222;color:white;border:1px solid #777;cursor:pointer';

    document.body.appendChild(settings);
    settings.onclick = () => {
        banner.style.display = 'block';
    };

    function choose(value) {
        consent = value;

        try {
            localStorage.setItem(key, value);
        } catch (e) {}

        banner.style.display = 'none';

        if (value === 'yes') {
            startAnalytics();
        } else {
            window['ga-disable-' + id] = true;

            document.cookie.split(';').forEach(item => {
                const name = item.split('=')[0].trim();

                if (name === '_ga' || name.startsWith('_ga_')) {
                    document.cookie = name + '=; Max-Age=0; path=/';
                    document.cookie = name + '=; Max-Age=0; path=/; domain=' + location.hostname;
                }
            });

            if (started) location.reload();
        }
    }

    document.getElementById('ag-yes').onclick = () => choose('yes');
    document.getElementById('ag-no').onclick = () => choose('no');
    document.getElementById('ag-close').onclick = () => choose('no');

    if (consent === 'yes') startAnalytics();
    if (consent === 'yes' || consent === 'no') {
        banner.style.display = 'none';
    }

    window.addEventListener('storage', event => {
        if (event.key === key) location.reload();
    });
})();
"""

(out / 'assets' / 'analytics.js').write_text(
    analytics_js, encoding='utf-8'
)

for page in out.glob('*.html'):
    content = page.read_text(encoding='utf-8')
    tag = '<script defer src="/assets/analytics.js"></script>'

    if tag not in content:
        if '</body>' in content:
            content = content.replace('</body>', tag + '</body>')
        elif '</html>' in content:
            content = content.replace('</html>', tag + '</html>')
        else:
            content += tag

        page.write_text(content, encoding='utf-8')

(out / 'privacy.html').write_text("""
<!doctype html>
<html lang="it">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Privacy e cookie</title>
<body style="background:#111;color:white;font:16px Arial;max-width:800px;margin:40px auto;padding:20px">
<h1>Privacy e cookie</h1>
<p>Titolare: Antonio Guarniero.</p>
<p>Contatti: antonioguarniero57@gmail.com</p>
<p>Google Analytics viene attivato soltanto con il consenso
del visitatore per misurare il traffico e le interazioni
con il sito.</p>
<p>I cookie Analytics possono durare fino a 180 giorni.
La preferenza viene memorizzata nel browser e puo essere
modificata tramite il pulsante Preferenze cookie.</p>
<p>Per informazioni sul trattamento dei dati da parte di Google:
<a style="color:white" href="https://policies.google.com/privacy?hl=it">
Privacy Google</a>.</p>
<p>Per richieste relative ai tuoi dati personali puoi
contattare il titolare via email.</p>
<a style="color:white" href="/">Torna alla homepage</a>
</body>
</html>
""", encoding='utf-8')

