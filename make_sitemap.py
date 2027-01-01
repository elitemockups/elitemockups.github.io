#!/usr/bin/env python3
"""Writes sitemap.xml for www.elitemockups.com from the public store: the home, 14 pages and every published product, canonical
addresses only. lastmod is the "Updated" date that each product page shows; without one it is left out. No account needed.
  python3 make_sitemap.py OUT.xml"""
import json, re, sys, time, datetime, urllib.request
W = "https://www.elitemockups.com"; UA = {"User-Agent": "Mozilla/5.0 (compatible; sitemap builder)"}
PAGES = "about affiliate-program advertising-mockups apparel-mockups beauty-mockups before-and-after branding-mockups construction-infrastructure-mockups device-mockups editorial-mockups entertainment-event-mockups fashion-mockups free-mockups healthcare-wellness-mockups help hospitality-food-mockups licensing merchandise-mockups mockup-bundles mockup-finder mockups-by-industry motion-templates packaging-mockups poster-frame-mockups professional-services-mockups retail-mockups signage-mockups sports-fitness-mockups stock-photography".split()


def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode()
        except Exception:
            if i == 3: raise
            time.sleep(10 * (i + 1))


def main(out):
    urls, o = [], 0
    while True:
        got = json.loads(get("%s/landing/products?offset=%d&limit=100" % (W, o)))["products"]; urls += [p["url"].split("?")[0] for p in got]
        if len(got) < 100: break
        o += 100
    if len(urls) < 200: sys.exit("STOPPED: the product list looks incomplete")
    rows = [(W + "/", "")] + [(W + "/" + p, "") for p in PAGES]
    for u in urls:
        s = get(u); time.sleep(.5)
        if 'rel="canonical" href="%s"' % u not in s.replace("&amp;", "&") and u not in "".join(re.findall(r"<link[^>]*canonical[^>]*>", s)): print("skipped, other canonical:", u); continue
        if "gumroad-landing-frame" in s: s += get(u + "/landing/embed"); time.sleep(.5)
        m = re.search(r"Updated ([A-Z][a-z]{2} \d{1,2}, \d{4})", s)
        rows.append((u, datetime.datetime.strptime(m[1], "%b %d, %Y").strftime("%Y-%m-%d") if m else ""))
    with open(out, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u, d in rows: f.write("<url><loc>%s</loc>%s</url>\n" % (u, "<lastmod>%s</lastmod>" % d if d else ""))
        f.write("</urlset>\n")
    print(len(rows), "addresses")


if __name__ == "__main__": main(sys.argv[1])
