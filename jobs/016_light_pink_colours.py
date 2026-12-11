"""Light pink for four designs, with styled front photos (asked for on 11 December 2026).

  7722084925574   No Balls in Women's Stalls Unisex T-Shirt            Bella+Canvas 3001: add its light pink
  7231854182534   Assume My Gender (Pink) Unisex T-Shirt               Bella+Canvas 3001: add its light pink
  6722074509446   Female Symbol (Pink Logo) Baseball Cap               Classic Dad Hat: add its light pink
  15504386490502  No Balls in Women's Stalls Unisex Long Sleeve Shirt  Bella+Canvas 3501 comes in no pink, so (as asked)
                  the pink colour is printed on another long-sleeve blank that has a light pink. The blank is chosen by
                  fixed rules below and every candidate is written to results/016/long_sleeve_candidates.json.
  6890460250246   REBEL Logo Unisex Hoodie                             Light Pink is already on; its photo gets a
                  background (the same thing open PR #21 does; skipped here if that has already run).

The light pink is the first of these the blank has in every size the product sells, in stock in the US or Canada and
light enough to be called light (luminance >= 170): Light Pink, then Pink, then Soft Pink. Shopify shows Printful's
name for it.

For each of the first four:
  1. add the pink variants in Shopify, one per size the product already sells, at that size's existing price;
  2. wait for Printful to import them and link each to the pink blank, printing the same file, placement, position and
     embroidery settings as the product's lightest existing colour (the art version made for light garments);
  3. make a flat front mock-up of the pink colour, place it on a background from bg/, and point the pink variants at it.
Only a front photo is added. Existing colours, prices, the lead photo and every other product are left alone.
At the end, every photo on the five products is listed; any photo Printful attached during this run that no colour
uses (a back view, for example) is taken off the product, so each listing shows front views only. Nothing older is
removed.
"""
import io, json, os, re, time, requests
from PIL import Image
import shop, flatstyle, styled

T0 = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
OUT = 'results/016'; os.makedirs(OUT, exist_ok=True)
PREF = ['Light Pink', 'Pink', 'Soft Pink']
SAME_BLANK = ['7722084925574', '7231854182534', '6722074509446']
LS, HOODIE = '15504386490502', '6890460250246'
REPORT = {}
gid = lambda pid: f'gid://shopify/Product/{pid}'


def opt(v, names): return next((x['value'] for x in v['selectedOptions'] if x['name'].lower() in names), None)
def join_words(xs): return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]
def lum(code):
    h = (code or '#000000').lstrip('#')[:6]
    try: r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError: return 0
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
def in_stock(cv):
    st = [s for s in cv.get('availability_status') or [] if s.get('region') in ('US', 'CA')]
    if st: return any(s.get('status') == 'in_stock' for s in st)
    return cv.get('in_stock') is not False


_cat = {}
def catalog(prod):
    if prod not in _cat:
        c, j = shop.pf(f'/products/{prod}')
        if c != 200: raise RuntimeError(f'Printful catalog product {prod}: HTTP {c}')
        _cat[prod] = j['result']
    return _cat[prod]


def pick_pink(cat, need, say=True):
    """(colour name, {catalog size: catalog variant}, colour code) for the blank's light pink, or Nones."""
    by = {}
    for v in cat['variants']: by.setdefault(v['color'], {})[v['size']] = v
    if say: print('   pinks on this blank:', {c: (next(iter(by[c].values())).get('color_code'), sorted(by[c])) for c in by if 'pink' in c.lower()}, flush=True)
    for name in PREF:
        if name not in by: continue
        code = next(iter(by[name].values())).get('color_code')
        miss = [s for s in need if s not in by[name] or not in_stock(by[name][s])]
        if miss:
            if say: print('  ', name, 'missing or out of stock in', miss, flush=True)
            continue
        if lum(code) < 170:
            if say: print('  ', name, 'is not light:', code, flush=True)
            continue
        return name, by[name], code
    return None, None, None


BRAND = {'Bella + Canvas': 0, 'Bella+Canvas': 0, 'Gildan': 1, 'Comfort Colors': 2, 'Next Level': 3}
NOT_TEE = re.compile(r"women|ladies|youth|kid|toddler|baby|hood|sweat|polo|button|rash|jersey|all-over|crop|zip|dress|performance|sport", re.I)
def choose_ls_blank(need, current):
    """The long-sleeve blank with a light pink, by fixed rules; every candidate is logged and saved."""
    c, j = shop.pf('/products')
    if c != 200: raise RuntimeError(f'Printful catalog list: HTTP {c}')
    rows = []
    for pr in j['result']:
        t = pr.get('title') or ''
        if pr.get('is_discontinued') or 'long sleeve' not in t.lower() or NOT_TEE.search(t) or pr['id'] == current: continue
        try: cat = catalog(pr['id'])
        except Exception as e: print('  ', t, 'catalog error', e, flush=True); continue
        name, sizes, code = pick_pink(cat, need, say=False)
        rows.append({'id': pr['id'], 'title': t, 'brand': pr.get('brand'), 'model': pr.get('model'), 'pick': name, 'code': code,
                     'techniques': [x.get('key') for x in pr.get('techniques') or []],
                     'pinks': sorted({v['color'] for v in cat['variants'] if 'pink' in v['color'].lower()})})
        time.sleep(0.4)
    json.dump(rows, open(f'{OUT}/long_sleeve_candidates.json', 'w'), indent=1)
    for r in rows: print('   candidate', r['id'], r['title'], '| pinks', r['pinks'], '| usable:', r['pick'], r['code'], flush=True)
    ok = sorted((r for r in rows if r['pick']), key=lambda r: (PREF.index(r['pick']), BRAND.get(r['brand'], 9), r['id']))
    for r in ok:
        c, pj = shop.pf(f'/mockup-generator/printfiles/{r["id"]}')
        if c != 200: continue
        pls = {p for v in pj['result']['variant_printfiles'] for p in v['placements']}
        if pls & {'front', 'front_large'}: print('  CHOSEN long-sleeve blank:', r['id'], r['title'], r['pick'], r['code'], flush=True); return r, pj['result']
        print('  ', r['title'], 'has no front placement; next', flush=True)
    return None, None


Q = '''query($id:ID!){product(id:$id){id title descriptionHtml featuredMedia{id} options{id name optionValues{name hasVariants}}
 variants(first:100){nodes{id price selectedOptions{name value} media(first:1){nodes{id}}}}}}'''
MC = '''mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkCreate(productId:$p,variants:$v){
 productVariants{id selectedOptions{name value}} userErrors{field message code}}}'''


def add_pink(pid, ls=False):
    rec = REPORT.setdefault(pid, {})
    p = shop.gql(Q, {'id': gid(pid)})['product']; rec['title'] = p['title']; print('\n==', p['title'], pid, flush=True)
    copt = next(o for o in p['options'] if o['name'].lower() in ('color', 'colour'))
    sopt = next((o for o in p['options'] if o['name'].lower() == 'size'), None)
    svmap = {v['id'].split('/')[-1]: v for v in p['variants']['nodes']}
    c, j = shop.pf(f'/sync/products/@{pid}')
    if c != 200: rec['status'] = f'not in Printful (HTTP {c})'; print(rec['status']); return None
    synced = [sv for sv in j['result']['sync_variants'] if sv.get('synced') and str(sv.get('external_id')) in svmap]
    if not synced: rec['status'] = 'no synced Printful variants'; print(rec['status']); return None
    orig = synced[0]['product']['product_id']; cat = catalog(orig); by_id = {v['id']: v for v in cat['variants']}
    print('  blank:', orig, cat['product'].get('title'), flush=True)
    smap = {}
    for sv in synced:
        cv = by_id.get(sv['variant_id'])
        if cv: smap[opt(svmap[str(sv['external_id'])], ('size',))] = cv['size']
    sizes = [x['name'] for x in sopt['optionValues'] if x.get('hasVariants', True)] if sopt else [None]
    if any(s not in smap for s in sizes): rec['status'] = f'sizes not all mapped to the blank: {sizes} {smap}'; print(rec['status']); return None
    need = [smap[s] for s in sizes]
    ref = max(synced, key=lambda sv: lum((by_id.get(sv['variant_id']) or {}).get('color_code')))
    ref_col = opt(svmap[str(ref['external_id'])], ('color', 'colour')); rec['art_from'] = ref_col
    ref_files = [f for f in ref['files'] if f['type'] != 'preview']
    print('  art copied from', ref_col, [(f['type'], f['id'], f.get('filename')) for f in ref_files], '| variant options', ref.get('options'), flush=True)

    blank, areas, vplace = orig, None, None
    if ls:
        r, pf = choose_ls_blank(need, orig)
        if not r: rec['status'] = 'no long-sleeve blank with a light pink in S to 2XL'; print(rec['status']); return None
        blank = r['id']; name, pv, code = pick_pink(catalog(blank), need)
        areas = {x['printfile_id']: x for x in pf['printfiles']}; vplace = {x['variant_id']: x['placements'] for x in pf['variant_printfiles']}
        rec['blank'] = r['title']
    else:
        name, pv, code = pick_pink(cat, need)
        if not name: rec['status'] = 'this blank has no light pink in every size'; print(rec['status']); return None
    rec.update(colour=name, colour_code=code)
    print('  pink colour:', name, code, flush=True)

    have = [v for v in p['variants']['nodes'] if opt(v, ('color', 'colour')) == name]
    if have: print('  Shopify already has', len(have), name, 'variants; not adding', flush=True)
    else:
        price = {}
        for v in p['variants']['nodes']: price.setdefault(opt(v, ('size',)), v['price'])
        vs = [{'optionValues': [{'optionName': copt['name'], 'name': name}] + ([{'optionName': sopt['name'], 'name': s}] if sopt else []),
               'price': price[s], 'inventoryPolicy': 'CONTINUE', 'taxable': True, 'inventoryItem': {'tracked': False, 'requiresShipping': True}} for s in sizes]
        d = shop.gql(MC, {'p': gid(pid), 'v': vs})['productVariantsBulkCreate']
        if d['userErrors']: rec['status'] = f'variants not created: {d["userErrors"][:3]}'; print(rec['status']); return None
        print('  created', len(d['productVariants']), name, 'variants at', sorted(set(price[s] for s in sizes)), flush=True)
    p = shop.gql(Q, {'id': gid(pid)})['product']
    mine = {v['id'].split('/')[-1]: opt(v, ('size',)) for v in p['variants']['nodes'] if opt(v, ('color', 'colour')) == name}

    svs, t = None, time.time()
    while time.time() - t < 600:
        c, j = shop.pf(f'/sync/products/@{pid}')
        if c == 200:
            got = {str(sv.get('external_id')): sv for sv in j['result']['sync_variants']}
            if all(k in got for k in mine): svs = [got[k] for k in mine]; break
        time.sleep(15)
    if svs is None: rec['status'] = f'{name} variants made in Shopify but Printful had not imported them after 10 minutes'; print(rec['status']); return None

    linked = 0
    for sv in svs:
        cv = pv[smap[mine[str(sv['external_id'])]]]
        if sv.get('synced') and sv.get('variant_id') == cv['id']: linked += 1; continue
        files = []
        for f in ref_files:
            e = {'type': f['type'], 'id': f['id']}
            if ls:
                pl = vplace.get(cv['id']) or {}
                if e['type'] not in pl: e['type'] = 'front_large' if 'front_large' in pl else 'front'
                a = areas.get(pl.get(e['type']))
                if a and f.get('width') and f.get('height'):
                    w = a['width']; h = round(f['height'] * w / f['width'])
                    if h > a['height']: h = a['height']; w = round(f['width'] * h / f['height'])
                    e['position'] = {'area_width': a['width'], 'area_height': a['height'], 'width': w, 'height': h, 'top': 0, 'left': (a['width'] - w) // 2}
            elif f.get('position'): e['position'] = f['position']
            if f.get('options'): e['options'] = f['options']
            files.append(e)
        body = {'variant_id': cv['id'], 'files': files}
        if ref.get('options'): body['options'] = ref['options']
        c2, r2 = shop.pf(f'/sync/variant/{sv["id"]}', 'PUT', json=body)
        if c2 != 200 and any('position' in e for e in files):
            for e in files: e.pop('position', None)
            c2, r2 = shop.pf(f'/sync/variant/{sv["id"]}', 'PUT', json=body)
        print('  link', sv.get('name'), '->', cv['id'], cv.get('name'), 'ok' if c2 == 200 else f'FAILED {c2} {str(r2)[:200]}', flush=True)
        linked += c2 == 200; time.sleep(1)
    rec['linked'] = f'{linked}/{len(mine)}'
    if linked < len(mine): rec['status'] = f'only {linked} of {len(mine)} {name} variants linked in Printful'; print(rec['status']); return None

    if ls:
        html = p['descriptionHtml'] or ''; m = re.search(r'<p>Available in ([^<]*)\.</p>', html)
        if m and name not in m.group(1):
            cols = [x['name'] for x in copt['optionValues'] if x['name'] != name] + [name]
            model = (rec['blank'].split('|')[-1]).strip()
            html = html.replace(m.group(0), f'<p>Available in {join_words(cols)}. The {name} shirt is a {model} long-sleeve tee.</p>')
            d = shop.gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id} userErrors{message}}}', {'p': {'id': gid(pid), 'descriptionHtml': html}})['productUpdate']
            print('  description colour line updated', d['userErrors'] or '', flush=True)
    return name


def photo(pid, name, skip_done=False):
    """Styled front photo for one colour; falls back to Printful's own preview, cut out, when no mock-up comes back."""
    time.sleep(20)
    try: n = flatstyle.one(pid, {name}, True, skip_done); print('  photos swapped or added:', n, flush=True)
    except Exception as e: print('  photo ERROR', type(e).__name__, str(e)[:300], flush=True)
    p = shop.gql(Q, {'id': gid(pid)})['product']
    vs = [v for v in p['variants']['nodes'] if opt(v, ('color', 'colour')) == name]
    mids = {(v['media']['nodes'] or [{}])[0].get('id') for v in vs}
    if None in mids or not vs:
        c, j = shop.pf(f'/sync/products/@{pid}')
        ext = {v['id'].split('/')[-1] for v in vs}
        pre = next((f.get('preview_url') for sv in j['result']['sync_variants'] if str(sv.get('external_id')) in ext for f in sv['files'] if f['type'] == 'preview' and f.get('preview_url')), None)
        if not pre: print('  no photo for', name, 'and no Printful preview to fall back on', flush=True); return
        im = Image.open(io.BytesIO(requests.get(pre, timeout=120).content)); im.load()
        cut = flatstyle.loose(im, name)
        if cut is None:
            open(f'{OUT}/preview_{pid}.png', 'wb').write(requests.get(pre, timeout=120).content); print('  preview could not be cut out; saved for a look', flush=True); return
        cols = [x['handle'] for x in shop.gql('query($id:ID!){product(id:$id){productType title collections(first:40){nodes{handle}}}}', {'id': gid(pid)})['product']['collections']['nodes']]
        bg = styled.pick_bg(styled.garment_lab(cut), styled.theme_for(cols, '', p['title']), {})
        buf = io.BytesIO(); styled.compose(cut, bg).save(buf, 'JPEG', quality=88, optimize=True); src = flatstyle.staged(buf.getvalue())
        d = shop.gql('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!,$m:[CreateMediaInput!]){productVariantsBulkUpdate(productId:$p,variants:$v,media:$m){productVariants{id} userErrors{message}}}',
                     {'p': gid(pid), 'v': [{'id': v['id'], 'mediaSrc': [src]} for v in vs], 'm': [{'originalSource': src, 'alt': '', 'mediaContentType': 'IMAGE'}]})['productVariantsBulkUpdate']
        print('  photo from Printful preview on', bg, d['userErrors'] or 'ok', flush=True)
    time.sleep(10)
    p = shop.gql(Q, {'id': gid(pid)})['product']
    title = p['title']; mids = {(v['media']['nodes'] or [{}])[0].get('id') for v in p['variants']['nodes'] if opt(v, ('color', 'colour')) == name} - {None}
    if mids:
        d = shop.gql('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id} userErrors{message}}}', {'f': [{'id': m, 'alt': f'{title} in {name}, front'} for m in mids]})['fileUpdate']
        print('  alt text set', d['userErrors'] or 'ok', flush=True)


for pid in SAME_BLANK + [LS]:
    try:
        name = add_pink(pid, ls=(pid == LS))
        if name: photo(pid, name); REPORT[pid].setdefault('status', 'done')
    except Exception as e:
        REPORT.setdefault(pid, {})['status'] = f'ERROR {type(e).__name__} {str(e)[:200]}'; print(pid, REPORT[pid]['status'], flush=True)

print('\n== REBEL Logo Unisex Hoodie: Light Pink photo', flush=True)
try: photo(HOODIE, 'Light Pink', skip_done=True); REPORT.setdefault(HOODIE, {'title': 'REBEL Logo Unisex Hoodie'})['status'] = 'done'
except Exception as e: REPORT.setdefault(HOODIE, {})['status'] = f'ERROR {type(e).__name__} {str(e)[:200]}'

# Front views only: list every photo; take off any photo attached during this run that no colour uses.
time.sleep(30)
QA = '''query($id:ID!){product(id:$id){title featuredMedia{id} media(first:100){nodes{id alt ... on MediaImage{createdAt image{width height}}}}
 variants(first:100){nodes{selectedOptions{name value} sku inventoryPolicy inventoryItem{tracked inventoryLevels(first:3){nodes{location{name}}}} media(first:1){nodes{id}}}}}}'''
for pid in SAME_BLANK + [LS, HOODIE]:
    try:
        p = shop.gql(QA, {'id': gid(pid)})['product']; feat = (p['featuredMedia'] or {}).get('id')
        used = {}
        for v in p['variants']['nodes']:
            m = (v['media']['nodes'] or [{}])[0].get('id')
            if m: used.setdefault(m, set()).add(opt(v, ('color', 'colour')))
        print('\n--', p['title'], flush=True)
        drop = []
        for m in p['media']['nodes']:
            sz = (m.get('image') or {}); cols = sorted(used.get(m['id'], []))
            print('  ', m['id'].split('/')[-1], f"{sz.get('width')}px", 'lead' if m['id'] == feat else '    ', cols or 'NO COLOUR', '|', m.get('alt'), flush=True)
            if not cols and m['id'] != feat and (m.get('createdAt') or '') >= T0: drop.append(m['id'])
        if drop:
            d = shop.gql('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id} userErrors{message}}}', {'f': [{'id': m, 'referencesToRemove': [gid(pid)]} for m in drop]})['fileUpdate']
            print('   took off', len(drop), 'photos Printful attached during this run that no colour uses', d['userErrors'] or '', flush=True)
        c = REPORT.get(pid, {}).get('colour')
        if c:
            nv = [v for v in p['variants']['nodes'] if opt(v, ('color', 'colour')) == c]
            print('  ', c, 'variants:', len(nv), '| sku', nv[0]['sku'] if nv else None, '| tracked', nv[0]['inventoryItem']['tracked'] if nv else None,
                  '| locations', [x['location']['name'] for x in nv[0]['inventoryItem']['inventoryLevels']['nodes']] if nv else None, flush=True)
    except Exception as e: print(pid, 'audit ERROR', type(e).__name__, str(e)[:200], flush=True)

json.dump(REPORT, open(f'{OUT}/report.json', 'w'), indent=1)
print('\nREPORT', json.dumps(REPORT, indent=1))
