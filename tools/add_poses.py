#!/usr/bin/env python3
"""Put a companion's new drawn poses into the game, all at one scale.

    python3 tools/add_poses.py ID idle.png wind.png atk.png [fol.png] [--px 360] [--preview out.png]

The pictures are transparent PNGs cut from one sheet, so they are already at the same scale as each other
(a crouch is shorter than standing, an outstretched arm is wider). They are all resized by the one factor
that makes the standing picture --px pixels tall, so the game draws every pose at the standing picture's
scale. Each pose gets its own foot anchor (ax) so the feet stay put when the picture changes.

Writes ID, ID_wind, ID_atk and ID_fol into src/parts/b4_sprites.js, keeping ID's height on the yard (h).
"""
import argparse, pathlib, sys
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from add_frames import SPRITES, load_entries, to_b64, feet_ax, decode

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('id'); ap.add_argument('files', nargs='+')
    ap.add_argument('--px', type=int, default=360)
    ap.add_argument('--h', type=float, help='new height on the yard, in the old picture\'s units (default: keep)')
    ap.add_argument('--preview')
    o = ap.parse_args()
    text = SPRITES.read_text(encoding='utf-8')
    E = load_entries(text)
    if o.id not in E: sys.exit(f'no companion called {o.id}')
    ims = [Image.open(f).convert('RGBA') for f in o.files]
    k = o.px / ims[0].height
    ims = [im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS) for im in ims]
    h = o.h if o.h else E[o.id]['h']
    keys = {1: [o.id], 2: [o.id, o.id + '_atk'], 3: [o.id, o.id + '_wind', o.id + '_atk']}.get(len(ims), [o.id, o.id + '_wind', o.id + '_atk', o.id + '_fol'])
    for stale in [o.id + s for s in ('_wind', '_atk', '_fol')]:
        E = load_entries(text)
        if stale not in keys and stale in E:
            a, b = E[stale]['span']; text = text[:a].rstrip('\n') + text[b:]
    for key, im in zip(keys, ims):
        ax = round(feet_ax(im), 3)
        line = f"  {key}: {{ h: {h}, ax: {ax}, src: 'data:image/webp;base64,{to_b64(im)}' }},"
        E = load_entries(text)
        if key in E:
            a, b = E[key]['span']; text = text[:a] + line + text[b:]
        else:
            last = max((v['span'][1] for kk, v in E.items() if kk == o.id or kk.startswith(o.id + '_')), default=None)
            text = text[:last] + '\n' + line + text[last:]
        print(f'{key}: {im.width}x{im.height} ax {ax}')
    SPRITES.write_text(text, encoding='utf-8')
    if o.preview:
        H = 240; s = H / ims[0].height
        tiles = [im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS) for im in ims]
        W = sum(t.width + 20 for t in tiles) + 20
        c = Image.new('RGBA', (W, H + 30), (200, 168, 117, 255)); x = 20
        for t in tiles: c.alpha_composite(t, (x, H + 15 - t.height)); x += t.width + 20
        c.convert('RGB').save(o.preview); print('preview', o.preview)

if __name__ == '__main__':
    main()
