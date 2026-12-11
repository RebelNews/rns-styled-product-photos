"""No Balls in Women's Stalls Unisex Long Sleeve Shirt: flat styled photo for Light Pink.

Job 016 added Light Pink (Gildan 2400) but threw away Printful's flat mock-up as blank: the design is a white door
panel, and white on light pink differs too little for flatstyle.has_art's colour test (it looks for pixels more than
150 RGB steps from the garment colour; white on #f7b4ce is about 122). The fallback then used Printful's own preview,
which is an on-model photo, and the store uses no model photos.

This asks Printful again for the flat front mock-up of Light Pink only, with the colour test loosened to 90 steps for
this one run, and swaps it in place for the photo the Light Pink variants already point at (media 47220578680966), so
variant links and gallery order stay the same. If the mock-up still comes back blank, nothing is changed. No other
colour or product is touched.
"""
import numpy as np, shop, flatstyle

PID, COL, MEDIA = '15504386490502', 'Light Pink', 'gid://shopify/MediaImage/47220578680966'


def has_art(rgba):
    a = np.asarray(rgba.resize((400, 400))); m = a[..., 3] > 200
    if m.sum() < 500: return False
    px = a[..., :3][m].astype(np.int32); q = px // 16; key = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    vals, cnt = np.unique(key, return_counts=True); base = px[key == vals[cnt.argmax()]].mean(0)
    share = float((np.abs(px - base).sum(1) > 90).mean()); print('  design share of the garment:', round(share, 3), flush=True)
    return share >= 0.02


flatstyle.has_art = has_art
n = flatstyle.one(PID, {COL}, False, False)
print('swapped', n, flush=True)
if n:
    title = shop.gql('query($id:ID!){product(id:$id){title}}', {'id': f'gid://shopify/Product/{PID}'})['product']['title']
    d = shop.gql('mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id} userErrors{message}}}', {'f': [{'id': MEDIA, 'alt': f'{title} in {COL}, front'}]})['fileUpdate']
    print('alt text', d['userErrors'] or 'ok', flush=True)
