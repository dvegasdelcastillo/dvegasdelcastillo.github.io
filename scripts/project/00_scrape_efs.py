# AI-assisted: Claude (Anthropic), 2026-12-25
"""Scrapes the councils that received Exceptional Financial Support (EFS) from GOV.UK web pages.
There is no downloadable file: the decisions are published only as HTML tables, one page per financial year.
Source: https://www.gov.uk/government/collections/exceptional-financial-support-for-local-authorities (Open Government Licence v3.0)
Steps: (1) read the collection page and find the link of every year, so new years are picked up without changing the code;
       (2) read every table of every page, including tables without a header row; (3) tidy: one row per authority and page;
       (4) compare with the list stored in the repository.
Output: data/raw/t1/efs_all.csv. If a page cannot be read, nothing is overwritten."""
import os, re, sys, time, datetime
from urllib.parse import urljoin
import pandas as pd, requests
from bs4 import BeautifulSoup
BASE = os.environ.get('EFS_BASE', 'https://www.gov.uk')
START = '/government/collections/exceptional-financial-support-for-local-authorities'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/raw/t1/efs_all.csv')
AGENT = {'User-Agent': 'PP434 student project (github.com/dvegasdelcastillo/dvegasdelcastillo.github.io)'}
PAGE = re.compile(r'/guidance/exceptional-financial-support-for-local-authorities-for-(\d{4}-\d{2})$')

def get(path):
    for attempt in range(1, 4):
        try:
            r = requests.get(urljoin(BASE, path), headers=AGENT, timeout=30); r.raise_for_status(); time.sleep(1); return BeautifulSoup(r.content, 'html.parser')
        except requests.RequestException as e:
            print(f'  attempt {attempt} failed: {e}'); time.sleep(5 if BASE.startswith('https') else 0)
    sys.exit(f'STOPPED: could not read {path}. The stored list was not changed.')

def key(name):
    s = re.sub(r'\b(ua|mbc|bc|dc|cc|city of|city|royal borough of|london borough of|council|county|borough|upon)\b', '', str(name).lower().replace('&', 'and'))
    return re.sub('[^a-z]', '', s)

def decision_year(page_year, text):
    """Year of the decision. Most are taken just before the year of the page; a few are added to the page of a past year later on
    ("support agreed in February 2026" on the 2024-25 page). January to March decisions belong to the budget round of the year that follows."""
    m = re.search(r'support agreed in (January|February|March) (\d{4})', text.split('\n')[0])
    if m and int(m[2]) > int(page_year[:4]): return f'{m[2]}-{int(m[2]) % 100 + 1:02d}'
    return page_year

def read_page(path, year):
    rows, odd = [], []; soup = get(path)
    for t in soup.find_all('table'):
        h = t.find_previous(['h2', 'h3']); section = h.get_text(' ', strip=True) if h else ''
        for tr in t.find_all('tr'):
            c = [re.sub(r'[ \xa0]+', ' ', x.get_text('\n', strip=True)) for x in tr.find_all(['th', 'td'])]
            if len(c) < 2 or c[0].lower().startswith('local authority'): continue
            if re.fullmatch(r'\d{4}-\d{2}', c[0]): continue            # profile of one council by year (Birmingham), already listed
            if '£' not in c[1] and 'withdrew' not in c[1]: odd.append(c); continue
            m = re.search(r'£([\d.,]+)m', c[1])
            rows.append(dict(fy=decision_year(year, c[1]), la=c[0].replace('\n', ' '), txt=c[1].replace('\n', ' | '), m=float(m[1].replace(',', '')) if m else None,
                             k=key(c[0]), section=section, page_year=year, url='https://www.gov.uk' + path, scraped_on=datetime.date.today().isoformat()))
    if odd: print('  rows not understood, check by hand:', odd)
    if not rows: sys.exit(f'STOPPED: no table found in {path}. The page may have changed. The stored list was not changed.')
    return rows

def main():
    links = sorted({m[0]: m[1] for a in get(START).find_all('a', href=True) for m in [PAGE.search(a['href'])] if m}.items(), key=lambda x: x[1])
    print(f'{len(links)} yearly pages found: {", ".join(y for _, y in links)}')
    if len(links) < 7: sys.exit('STOPPED: fewer pages than expected (7). The stored list was not changed.')
    rows = []
    for path, year in links:
        r = read_page(path, year); rows += r; print(f'{year}: {len(r)} authorities')
    new = pd.DataFrame(rows).drop_duplicates(['fy', 'k', 'page_year'])
    if os.path.exists(OUT):
        old = pd.read_csv(OUT); a, b = {(x.fy, x.k) for x in old.itertuples()}, {(x.fy, x.k) for x in new.itertuples()}
        print(f'\nStored list: {len(a)} rows. Scraped now: {len(b)} rows.')
        print('Added:', sorted(b - a) or 'none'); print('Removed:', sorted(a - b) or 'none')
        w = lambda d: {(x.fy, x.k) for x in d.itertuples() if 'withdrew' in str(x.txt)}
        print('Change in withdrawn requests:', sorted(w(old) ^ w(new)) or 'none')
        print('RESULT: same list' if a == b and w(old) == w(new) else 'RESULT: the list changed. Run run_all.sh to update the figures.')
    new.to_csv(OUT, index=False); print('Saved', os.path.normpath(OUT)); return new

if __name__ == '__main__':
    main()
