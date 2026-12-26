"""Product order on collection pages.

Three patterns, all computed from live store data so the job can be re-run as a refresh:
- campaign pages: up to four strong sellers (10+ sold in a year or 5+ in 90 days), then the tee of every design, then hoodies, sweatshirts, long sleeves,
  women's tees, mugs, hats, stickers. Designs with sales come first, then the newest.
- product-type pages: eight proven sellers, then new launches rotated across campaigns with a proven seller after
  every three, then everything else in its previous (best-selling) order.
- New: products published in the last N days, one type at a time, rotated across campaigns.
Nothing is deleted. The previous order of every page is saved so it can be put back."""
import re, json, time, datetime
TYPE_RANK = {'Unisex T-Shirt': 0, 'Unisex Hoodie': 1, 'Unisex Sweatshirt': 2, 'Long Sleeve T-Shirt': 3, "Women's T-Shirt": 4, 'Mug': 5, 'Hat': 6, 'Sticker': 7}
SUF = [r"\s*[-–]?\s*Unisex (Crewneck |Heavy Blend )?(T-Shirt|Tee|Hoodie|Sweatshirt|Long Sleeve (T-)?Shirt)( \(Australia\))?$", r"\s*Women'?s (Relaxed |Racerback )?(T-Shirt|Tank|Tee)$",
       r"\s*Men'?s Tank Top$", r"\s*(Black |White |Ceramic |Coffee )?Mug$", r"\s*[-–]?\s*(Vintage |Distressed |Camo |Denim )?(Trucker Cap|Baseball Cap|Dad Hat|Cuffed Beanie|Beanie|Hat|Toque|Cap)$",
       r"\s*(Bumper )?Sticker$", r"\s*[-–]?\s*Poster$", r"\s*(Ceramic )?Ornament$", r"\s*Flag$", r"\s*Headband$", r"\s*T-Shirt$"]
def design(title):
    d = title
    for s in SUF:
        n = re.sub(s, '', d, flags=re.I)
        if n != d and n.strip(): d = n; break
    return re.sub(r'[\s\-–:]+$', '', d).strip().lower()
# Units sold: (last 90 days, last 365 days), Shopify analytics (net items sold by product title), Dec 1 2026. Every product with 4 or more sold in 365 days.
# Refresh this table when re-running. Titles of draft or archived products are harmless: only products live on the storefront are ordered.
SALES = {"I Identify as a Conspiracy Theorist Unisex T-Shirt": (28, 95), "Make Tim Hortons Canadian Again Unisex T-Shirt": (0, 64), "This Is My Pride Flag Unisex T-Shirt": (19, 58), "REBEL Logo Unisex T-Shirt": (13, 43),
 "Rebel Box Logo Sticker": (13, 40), "I Identify as a Conspiracy Theorist Mug": (11, 38), "Rebel News Bullhorn Sticker": (8, 36), "Rebel News Typography Logo Unisex T-Shirt": (5, 36),
 "Get Up for Your PM Unisex T-Shirt": (2, 29), "Ban Idiots Not Guns Unisex T-Shirt": (15, 29), "REBEL Logo Unisex Hoodie": (3, 28), "Built NOT Stolen Unisex T-Shirt": (8, 28),
 "Freedom Isn't Free Canada Unisex T-Shirt": (17, 27), "UNGOVERNABLE Unisex T-Shirt": (9, 23), "Freedom Isn't Free Unisex T-Shirt (Australia)": (10, 23), "UNGOVERNABLE Unisex Hoodie": (11, 19),
 "Proud Aussie Unisex T-Shirt": (0, 19), "F*ck Hamas Sticker": (5, 18), "REBEL Logo Cuffed Beanie": (4, 17), "John 8:32 Unisex Hoodie": (2, 17),
 "REBEL Trucker Cap": (4, 17), "Proud Member of the Small Fringe Minority Unisex T-Shirt": (3, 16), "F*ck Hamas II Unisex T-Shirt": (4, 16), "My Rights Don't End Where Your Feelings Begin Unisex T-Shirt": (5, 15),
 "No Human Balls! Sticker": (6, 14), "REBEL Logo Baseball Cap": (4, 14), "True Story Nativity Unisex Hoodie": (12, 13), "Ostrich Poster Unisex T-Shirt": (3, 13),
 "God Keep Our Land Unisex T-Shirt": (2, 13), "True Story Nativity Unisex Long Sleeve Shirt": (12, 13), "Rebel Typography Logo Unisex Hoodie": (6, 13), "All I Want for Christmas Is a New Prime Minister Mug": (2, 13),
 "Rebel News Stacked Logo Baseball Cap": (3, 12), "Still NO Proof Unisex T-Shirt": (2, 12), "Make Canada Great Again Baseball Cap": (2, 11), "This Is My Pride Flag (Canada) Unisex T-Shirt": (1, 11),
 "Alberta First Unisex T-Shirt": (2, 11), "Keep Your Head Out of the Sand Ostrich Unisex T-Shirt": (1, 11), "Australian Pronouns Unisex T-Shirt": (7, 11), "Happy Australia Day Unisex T-Shirt": (3, 10),
 "Freedom Isn't Free Canada Unisex Hoodie": (2, 10), "Rebel News Logo Mug": (3, 10), "F*ck Hamas Unisex T-Shirt": (1, 9), "Two Genders Unisex T-Shirt": (2, 9),
 "My Boycott Coffee Mug": (2, 8), "Make Canada Great Again Camo Trucker Cap": (0, 8), "REBEL Logo Unisex Crewneck Sweatshirt": (0, 8), "Freedom Never Dies Unisex T-Shirt": (0, 8),
 "Rebel News Logo Horn Background Unisex T-Shirt": (2, 8), "Rebel at Heart Unisex Crewneck Sweatshirt": (4, 7), "Stand Tall Unisex T-Shirt": (1, 7), "Dig Deeper Unisex T-Shirt": (4, 7),
 "UNGOVERNABLE Unisex Crewneck Sweatshirt": (0, 7), "Proud Member of the Small Fringe Minority Unisex Hoodie": (3, 7), "Due to Inflation I Am Your Christmas Gift Mug": (4, 7), "Rebel Bullhorn Logo Unisex T-Shirt": (0, 7),
 "Cluck the System Unisex T-Shirt": (2, 7), "Definition of a Woman Unisex T-Shirt": (1, 6), "Defund the Politicians Unisex T-Shirt": (1, 6), "You Can’t Handle The Truth Unisex T-Shirt": (2, 6),
 "True North Strong and Free Unisex T-Shirt": (1, 6), "Carney Stole Christmas Unisex T-Shirt": (6, 6), "True Story Nativity Unisex T-Shirt": (1, 6), "Make Canada Great Again Unisex T-Shirt": (0, 6),
 "This Land Is My Land Unisex T-Shirt": (3, 6), "Australia Stands With Israel Unisex T-Shirt": (1, 6), "Ostrich Avengers Unisex T-Shirt": (0, 6), "It's Merry Christmas Unisex T-Shirt": (5, 5),
 "God, Guns & Freedom Canada Unisex T-Shirt": (0, 5), "True Story Nativity Mug": (1, 5), "I Stand With David Unisex T-Shirt": (1, 5), "F*ck Hamas Unisex Hoodie": (1, 5),
 "Stop the Carbon Tax Sticker": (0, 5), "Freedom Isn't Free Flag Unisex T-Shirt (Australia)": (1, 5), "Cluck Carney Unisex T-Shirt": (0, 5), "Respect My Property Rights Unisex T-Shirt": (4, 5),
 "I Stand With Trump Mug": (0, 5), "UNGOVERNABLE Cuffed Beanie": (4, 5), "All Lives Matter Unisex T-Shirt": (1, 5), "Tim Hortons Always Foreign Unisex T-Shirt": (0, 5),
 "Dominion Day Unisex T-Shirt": (0, 5), "Galatians 5:13 Unisex Hoodie": (4, 5), "Rebel Bullhorn Logo Men's Tank Top": (0, 4), "Girls Just Wanna Have Guns Unisex Hoodie": (1, 4),
 "MCGA Baseball Cap": (0, 4), "All I Want for Christmas Is a New Prime Minister Unisex T-Shirt": (1, 4), "My Rights Don't End Where Your Feelings Begin Unisex Hoodie": (2, 4), "Uncensorable Unisex T-Shirt": (2, 4),
 "All I Want for Christmas Is a New Prime Minister Unisex Crewneck Sweatshirt": (3, 4), "UNGOVERNABLE Baseball Cap": (1, 4), "Alberta First Sticker": (4, 4), "Brilliant Cross Distressed Baseball Cap": (0, 4),
 "I Love Meat Unisex T-Shirt": (4, 4), "UNGOVERNABLE Sticker": (4, 4), "UNGOVERNABLE Trucker Cap": (0, 4), "Proud Member of the Small Fringe Minority Vintage Baseball Cap": (2, 4),
 "Canadian Jobs Are Worth More Than Cheap Coffee Unisex T-Shirt": (1, 4), "It's One Nation or No Nation Unisex T-Shirt": (4, 4), "Free Tommy Robinson Unisex T-Shirt": (2, 4), "Make Ireland Great Again Trucker Cap": (0, 4),
 "UNGOVERNABLE Alberta Edition Cuffed Beanie": (0, 4), "This Land Is God's Land Unisex T-Shirt": (4, 4), "All I Want for Christmas Is (Still) a New Prime Minister Black Mug": (4, 4), "No Balls in Women's Stalls Unisex T-Shirt": (4, 4),
 "Buried Truth Unisex T-Shirt": (1, 4), "Rebel News With Horn Mug": (0, 4)}
def sold(p): return SALES.get(p['title'], (0, 0))
def score(p):
    """Twelve-month units plus double weight on the last 90 days, so one recent bulk order does not outrank a steady seller."""
    a, b = sold(p); return b + 2 * a
def strong(p):
    a, b = sold(p); return b >= 10 or a >= 5
def age_days(p, today): return (today - datetime.date.fromisoformat(p['published'][:10])).days
def campaign_order(ps, lead=4):
    """ps: the page's products in their current order."""
    top = sorted((p for p in ps if strong(p)), key=score, reverse=True)[:lead]
    ids = {p['id'] for p in top}; rest = [p for p in ps if p['id'] not in ids]
    info = {}
    for i, p in enumerate(ps):
        d = design(p['title']); s = score(p); e = info.setdefault(d, [s, p['published'][:10], i])
        if s > e[0]: e[0] = s
        if p['published'][:10] > e[1]: e[1] = p['published'][:10]
    def dkey(d):
        s, pub, first = info[d]
        return (-s, -datetime.date.fromisoformat(pub).toordinal(), first)
    dorder = {d: k for k, d in enumerate(sorted(info, key=dkey))}
    rest.sort(key=lambda p: (TYPE_RANK.get(p['type'], 8), dorder[design(p['title'])]))
    return top + rest
def rotate(groups):
    """Round-robin over lists: one from each in turn until all are empty."""
    out, groups = [], [list(g) for g in groups if g]
    while groups:
        for g in groups: out.append(g.pop(0))
        groups = [g for g in groups if g]
    return out
def by_campaign(ps, camp_of, camp_seq):
    g = {}
    for p in ps: g.setdefault(camp_of.get(p['id'], 'other'), []).append(p)
    return rotate([g[c] for c in list(camp_seq) + ['other'] if c in g])
def type_order(ps, camp_of, camp_seq, today, lead=8, new_days=30):
    proven = sorted((p for p in ps if sold(p)[1] > 0), key=score, reverse=True)
    pid = {p['id'] for p in proven}
    new = by_campaign([p for p in ps if p['id'] not in pid and age_days(p, today) <= new_days], camp_of, camp_seq)
    nid = {p['id'] for p in new}; old = [p for p in ps if p['id'] not in pid and p['id'] not in nid]
    out, more = proven[:lead], proven[lead:]
    while new or more:
        out += new[:3]; new = new[3:]
        if more: out.append(more.pop(0))
    return out + old
def new_order(ps, camp_of, camp_seq):
    out = []
    for r in sorted({TYPE_RANK.get(p['type'], 8) for p in ps}):
        out += by_campaign([p for p in ps if TYPE_RANK.get(p['type'], 8) == r], camp_of, camp_seq)
    return out
def gifts_order(ps, xmas_ids):
    pri = {'Mug': 0, 'Ornament': 1, 'Sticker': 2, 'Hat': 3}
    x = sorted((p for p in ps if p['id'] in xmas_ids), key=lambda p: pri.get(p['type'], 4))
    return x + [p for p in ps if p['id'] not in xmas_ids]

# ---------- Shopify side ----------
PUB = 'gid://shopify/Publication/2929601'  # Online Store
QC = '''query($h:String!,$a:String){collectionByIdentifier(identifier:{handle:$h}){id title sortOrder products(first:250,after:$a){pageInfo{hasNextPage endCursor}
 nodes{id title productType status createdAt publishedAt publishedOnPublication(publicationId:"%s")}}}}''' % PUB
def fetch(shop, handle):
    after, out, meta = None, [], None
    while True:
        c = shop.gql(QC, {'h': handle, 'a': after})['collectionByIdentifier']
        if c is None: return None, []
        meta = {'id': c['id'], 'title': c['title'], 'sortOrder': c['sortOrder']}
        for n in c['products']['nodes']:
            out.append({'id': n['id'], 'title': n['title'], 'type': n['productType'] or '', 'published': (n.get('publishedAt') or n['createdAt']), 'live': n['status'] == 'ACTIVE' and bool(n['publishedOnPublication'])})
        if not c['products']['pageInfo']['hasNextPage']: break
        after = c['products']['pageInfo']['endCursor']
    return meta, out
def wait_job(shop, job):
    if not job or job.get('done'): return
    for _ in range(90):
        time.sleep(2)
        if shop.gql('query($id:ID!){job(id:$id){done}}', {'id': job['id']})['job']['done']: return
    raise RuntimeError('reorder job did not finish')
def apply(shop, handle, meta, current, target, log=print):
    """Make `target` (list of products) the first products on the page, in that order."""
    if [p['id'] for p in current[:len(target)]] == [p['id'] for p in target] and meta['sortOrder'] == 'MANUAL': log(handle, 'already in this order'); return 0
    if meta['sortOrder'] != 'MANUAL':
        d = shop.gql('mutation($c:CollectionUpdateInput!){collectionUpdate(collection:$c){collection{id sortOrder} userErrors{field message}}}', {'c': {'id': meta['id'], 'sortOrder': 'MANUAL'}})['collectionUpdate']
        if d['userErrors']: raise RuntimeError(str(d['userErrors'])[:200])
        time.sleep(6)
    moves = [{'id': p['id'], 'newPosition': str(i)} for i, p in enumerate(target)]
    for k in range(0, len(moves), 250):
        d = shop.gql('mutation($id:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$id,moves:$m){job{id done} userErrors{field message}}}', {'id': meta['id'], 'm': moves[k:k + 250]})['collectionReorderProducts']
        if d['userErrors']: raise RuntimeError(str(d['userErrors'])[:200])
        wait_job(shop, d['job'])
    time.sleep(2); _, after = fetch(shop, handle)
    ok = [p['id'] for p in after[:len(target)]] == [p['id'] for p in target]
    log(handle, 'reordered', len(target), 'products |', 'verified' if ok else 'NOT VERIFIED: order on Shopify differs', '| was', meta['sortOrder'], flush=True)
    return len(target) if ok else 0
def set_membership(shop, coll_id, add, remove, log=print):
    """Join/leave a manual collection, 20 products per request."""
    n = 0
    for ids, key in ((add, 'collectionsToJoin'), (remove, 'collectionsToLeave')):
        for k in range(0, len(ids), 20):
            chunk = ids[k:k + 20]
            q = 'mutation{' + ' '.join('m%d:productUpdate(product:{id:"%s",%s:["%s"]}){userErrors{message}}' % (i, pid, key, coll_id) for i, pid in enumerate(chunk)) + '}'
            d = shop.gql(q)
            errs = [v['userErrors'] for v in d.values() if v['userErrors']]
            if errs: log('membership userErrors', str(errs)[:200])
            n += len(chunk) - len(errs)
    return n
