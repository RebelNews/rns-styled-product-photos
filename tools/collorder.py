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
# Units sold: (last 90 days, last 365 days), Shopify analytics (net items sold by product title), Jan 1 2027. Every product with 4 or more sold in 365 days.
# Refresh this table when re-running. Titles of draft or archived products are harmless: only products live on the storefront are ordered.
SALES = {"Fak Albanezi Hebrew Serif Unisex T-Shirt": (238, 238), "Fak Albanezi Hebrew Unisex T-Shirt": (182, 182), "I Identify as a Conspiracy Theorist Unisex T-Shirt": (27, 94), "This Is My Pride Flag Unisex T-Shirt": (33, 72),
 "Make Tim Hortons Canadian Again Unisex T-Shirt": (0, 64), "REBEL Logo Unisex T-Shirt": (23, 51), "Fak Albanezi Hebrew Baseball Cap": (47, 47), "Fak Albanezi Hebrew Serif Women's Relaxed T-Shirt": (45, 45),
 "Rebel News Typography Logo Unisex T-Shirt": (9, 39), "Fak Albanezi Hebrew Women's Relaxed T-Shirt": (37, 37), "Rebel Box Logo Sticker": (15, 36), "I Identify as a Conspiracy Theorist Mug": (11, 36),
 "Rebel News Bullhorn Sticker": (10, 36), "Freedom Isn't Free Canada Unisex T-Shirt": (20, 31), "Get Up for Your PM Unisex T-Shirt": (4, 31), "Ban Idiots Not Guns Unisex T-Shirt": (19, 29),
 "Freedom Isn't Free Unisex T-Shirt (Australia)": (16, 29), "Built NOT Stolen Unisex T-Shirt": (0, 28), "REBEL Logo Unisex Hoodie": (8, 26), "UNGOVERNABLE Unisex T-Shirt": (13, 24),
 "Fak Albanezi Hebrew Serif White Mug": (22, 22), "Fak Albanezi Hebrew Trucker Cap": (21, 21), "UNGOVERNABLE Unisex Hoodie": (12, 21), "F*ck Hamas Sticker": (7, 21),
 "Fak Albanezi Hebrew Serif Black Mug": (20, 20), "True Story Nativity Unisex Hoodie": (20, 20), "True Story Nativity Unisex Long Sleeve Shirt": (15, 18), "Fak Albanezi Hebrew White Mug": (17, 17),
 "My Rights Don't End Where Your Feelings Begin Unisex T-Shirt": (4, 17), "REBEL Logo Cuffed Beanie": (4, 16), "John 8:32 Unisex Hoodie": (3, 16), "F*ck Hamas II Unisex T-Shirt": (7, 15),
 "F*ck Hamas Unisex T-Shirt": (7, 15), "Proud Member of the Small Fringe Minority Unisex T-Shirt": (4, 15), "Proud Aussie Unisex T-Shirt": (2, 15), "REBEL Trucker Cap": (2, 15),
 "It's Merry Christmas Unisex T-Shirt": (14, 14), "No Human Balls! Sticker": (5, 14), "REBEL Logo Baseball Cap": (5, 14), "Australian Pronouns Unisex T-Shirt": (9, 13),
 "Make Canada Great Again Baseball Cap": (4, 13), "Rebel Typography Logo Unisex Hoodie": (2, 13), "Rebel News Stacked Logo Baseball Cap": (2, 12), "Fak Albanezi Hebrew Serif Sticker": (11, 11),
 "Freedom Isn't Free Canada Unisex Hoodie": (4, 11), "God Keep Our Land Unisex T-Shirt": (1, 11), "Ostrich Poster Unisex T-Shirt": (1, 11), "This Is My Pride Flag (Canada) Unisex T-Shirt": (1, 11),
 "Still NO Proof Unisex T-Shirt": (0, 11), "Happy Australia Day Unisex T-Shirt": (3, 10), "Rebel News Logo Mug": (3, 10), "Keep Your Head Out of the Sand Ostrich Unisex T-Shirt": (1, 10),
 "Rebel News Logo Horn Background Unisex T-Shirt": (3, 9), "Alberta First Unisex T-Shirt": (2, 9), "Rebel Bullhorn Logo Unisex T-Shirt": (2, 9), "Carney Stole Christmas Unisex T-Shirt": (8, 8),
 "Fak Albanezi Hebrew Navy Sticker": (8, 8), "Fak Albanezi Hebrew Serif Unisex Long Sleeve Shirt": (8, 8), "Fak Albanezi Hebrew Sticker": (8, 8), "Fak Albanezi Hebrew Unisex Hoodie": (8, 8),
 "Honk Honk, Ho Ho Ho Unisex T-Shirt": (8, 8), "UNGOVERNABLE Sticker": (8, 8), "Proud Member of the Small Fringe Minority Unisex Hoodie": (6, 8), "Two Genders Unisex T-Shirt": (3, 8),
 "My Boycott Coffee Mug": (2, 8), "Cluck the System Unisex T-Shirt": (1, 8), "All I Want for Christmas Is (Still) a New Prime Minister Black Mug": (7, 7), "Fak Albanezi Hebrew Unisex Long Sleeve Shirt": (7, 7),
 "Rebel at Heart Unisex Crewneck Sweatshirt": (4, 7), "Make Canada Great Again Camo Trucker Cap": (3, 7), "Definition of a Woman Unisex T-Shirt": (2, 7), "Defund the Politicians Unisex T-Shirt": (2, 7),
 "REBEL Logo Unisex Crewneck Sweatshirt": (0, 7), "Defend Christmas Unisex T-Shirt": (6, 6), "Fak Albanezi Hebrew Black Mug": (6, 6), "Fak Albanezi Hebrew Serif Unisex Hoodie": (6, 6),
 "Jingle Bells, Carney Sells Unisex T-Shirt": (6, 6), "True North Strong and Free Unisex T-Shirt": (1, 6), "Dig Deeper Unisex T-Shirt": (0, 6), "Freedom Never Dies Unisex T-Shirt": (0, 6),
 "This Land Is My Land Unisex T-Shirt": (0, 6), "You Can’t Handle The Truth Unisex T-Shirt": (0, 6), "All I Want for Christmas Is (Still) a New Prime Minister Unisex T-Shirt": (5, 5), "Caution: Critical Thinker Mug": (5, 5),
 "Due to Inflation I Am Your Christmas Gift Mug": (5, 5), "Fa La La La La, Defund the CBC Unisex T-Shirt": (5, 5), "Fak Albanezi Hebrew Serif Navy Sticker": (5, 5), "Fak Albanezi Hebrew Serif Tote Bag": (5, 5),
 "It's One Nation or No Nation Unisex T-Shirt": (5, 5), "True Story Nativity Unisex T-Shirt": (4, 5), "Galatians 5:13 Unisex Hoodie": (3, 5), "My Rights Don't End Where Your Feelings Begin Unisex Hoodie": (3, 5),
 "No Balls in Women's Stalls Unisex T-Shirt": (3, 5), "Cluck Carney Unisex T-Shirt": (1, 5), "Stand Tall Unisex T-Shirt": (1, 5), "Dominion Day Unisex T-Shirt": (0, 5),
 "Freedom Isn't Free Flag Unisex T-Shirt (Australia)": (0, 5), "God, Guns & Freedom Canada Unisex T-Shirt": (0, 5), "I Stand With Trump Mug": (0, 5), "Make Canada Great Again Unisex T-Shirt": (0, 5),
 "Respect My Property Rights Unisex T-Shirt": (0, 5), "Tim Hortons Always Foreign Unisex T-Shirt": (0, 5), "UNGOVERNABLE Unisex Crewneck Sweatshirt": (0, 5), "Alberta First Sticker": (4, 4),
 "Fak Albanezi Hebrew Serif Unisex Crewneck Sweatshirt": (4, 4), "I Love Meat Unisex T-Shirt": (4, 4), "It's Merry Christmas Unisex Crewneck Sweatshirt": (4, 4), "Proud Aussie Sticker": (4, 4),
 "Proud Member of the Small Fringe Minority Sticker": (4, 4), "REBEL Ugly Christmas Sweater Unisex Crewneck Sweatshirt": (4, 4), "True Story Nativity Unisex Crewneck Sweatshirt": (4, 4), "UNGOVERNABLE Cuffed Beanie": (4, 4),
 "Free Tommy Robinson Unisex T-Shirt": (2, 4), "Proud Member of the Small Fringe Minority Vintage Baseball Cap": (2, 4), "Australia Stands With Israel Unisex T-Shirt": (1, 4), "Conspiracy Realist Unisex T-Shirt": (1, 4),
 "Girls Just Wanna Have Guns Unisex Hoodie": (1, 4), "I Stand With David Unisex T-Shirt": (1, 4), "Stand With Farmers Unisex T-Shirt": (1, 4), "UNGOVERNABLE Baseball Cap": (1, 4),
 "UNGOVERNABLE Trucker Cap": (1, 4), "Uncensorable Unisex T-Shirt": (1, 4), "Buried Truth Unisex T-Shirt": (0, 4), "Canadian Jobs Are Worth More Than Cheap Coffee Unisex T-Shirt": (0, 4),
 "Make Ireland Great Again Trucker Cap": (0, 4), "Ostrich Avengers Unisex T-Shirt": (0, 4), "Rebel Bullhorn Logo Men's Tank Top": (0, 4), "Stop the Carbon Tax Sticker": (0, 4),
 "This Land Is God's Land Unisex T-Shirt": (0, 4), "UNGOVERNABLE Alberta Edition Cuffed Beanie": (0, 4)}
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
