#!/usr/bin/env python3
"""Daily guide release. Usage: python3 drip.py <path-to-main-checkout>
Reads launch.json (launch_date, YYYY-MM-DD, null = do nothing), schedule.json and pages/*.html from this folder.
Releases every guide whose day <= days since launch, once. Idempotent."""
import json, os, re, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
launch = json.load(open(os.path.join(HERE, 'launch.json'))).get('launch_date')
if not launch:
    print('launch_date not set: nothing to release'); sys.exit(0)
ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
today = datetime.datetime.now(ist).date()
n = (today - datetime.date.fromisoformat(launch)).days
sched = json.load(open(os.path.join(HERE, 'schedule.json')))
SITE = sched['site']
robots = open(os.path.join(MAIN, 'robots.txt')).read()
noindex = 'Disallow: /' in robots
done = 0
for it in sched['items']:
    if it['day'] > n: continue
    dest = os.path.join(MAIN, 'guides', it['slug'], 'index.html')
    if os.path.exists(dest): continue
    html = open(os.path.join(HERE, 'pages', it['slug'] + '.html')).read()
    html = html.replace('<!--ROBOTS-->\n', '<meta name="robots" content="noindex,nofollow">\n' if noindex else '')
    sg = ''
    try: sg = json.load(open(os.path.join(MAIN, 'signup.json'))).get('action', '')
    except Exception: pass
    html = html.replace('@@SIGNUP@@', sg) if sg else re.sub(r'<!--SIGNUP-->.*?<!--/SIGNUP-->', '', html, flags=re.S)
    html = html.replace('@@DATE@@', today.isoformat()).replace('@@DATELONG@@', f'{today.day} {today.strftime("%B %Y")}')
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w').write(html)
    idx = os.path.join(MAIN, 'guides', 'index.html')
    s = open(idx).read()
    s = s.replace('<!--LIST-->', '<!--LIST-->' + it['item'], 1)
    open(idx, 'w').write(s)
    sm = os.path.join(MAIN, 'sitemap.xml')
    s = open(sm).read()
    s = s.replace('</urlset>', f'<url><loc>{SITE}/guides/{it["slug"]}/</loc></url>\n</urlset>')
    open(sm, 'w').write(s)
    done += 1
    print('released', it['slug'])
print(f'day {n}: {done} released')
