#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

W, H = 1080, 1350
OUT = 'output'
os.makedirs(OUT, exist_ok=True)

_fc = {}
def fnt(key, size):
    k = (key, size)
    if k not in _fc:
        paths = {
            'serif': 'fonts/Italiana-Regular.ttf',
            'sans':  'fonts/InstrumentSans-Regular.ttf',
            'italic':'fonts/InstrumentSans-Italic.ttf',
        }
        _fc[k] = ImageFont.truetype(paths[key], size)
    return _fc[k]

def tbbox(draw, text, f):
    b = draw.textbbox((0,0), text, font=f)
    return b[2]-b[0], b[3]-b[1]

def ctext(draw, text, f, y, color):
    tw, _ = tbbox(draw, text, f)
    draw.text(((W-tw)//2, y), text, font=f, fill=color)

def spaced(text, n=3):
    return (' '*n).join(text.upper())

def lighter(c, t=0.35):
    return tuple(min(255, int(c[i]+(255-c[i])*t)) for i in range(3))

def swatches(draw, colors, cx, y, r=9, gap=11):
    n = len(colors)
    total = n*2*r + (n-1)*gap
    sx = cx - total//2
    for c in colors:
        draw.ellipse([sx, y, sx+2*r, y+2*r], fill=c)
        sx += 2*r + gap

def make_bg(s):
    img = Image.new('RGB', (W,H), s['bg'])
    ovl = Image.new('RGBA', (W,H), (0,0,0,0))
    d = ImageDraw.Draw(ovl)
    tc = s['tint']
    for i in range(30):
        a = int(20*(1-i/30)); r = 620-i*17
        d.ellipse([W+100-r,-100-r,W+100+r,-100+r], fill=(*tc,a))
    for i in range(20):
        a = int(10*(1-i/20)); r = 380-i*13
        d.ellipse([-80-r,H+60-r,-80+r,H+60+r], fill=(*tc,a))
    blurred = ovl.filter(ImageFilter.GaussianBlur(55))
    return Image.alpha_composite(img.convert('RGBA'), blurred).convert('RGB')

# ── Card styles ──────────────────────────────────────────────────────────

def card_pill(draw, s, p, x, y, w, h):
    draw.rounded_rectangle([x,y,x+w,y+h], radius=32,
                            fill=(255,255,255), outline=s['border'], width=1)
    draw.rounded_rectangle([x+16,y+20,x+20,y+h-20], radius=2, fill=s['accent2'])
    cf, ct = fnt('sans',10), spaced(p['cat'],4)
    draw.text((x+34,y+24), ct, font=cf, fill=s['accent'])
    cw,ch = tbbox(draw,ct,cf)
    draw.line([x+34,y+24+ch+5, x+34+62,y+24+ch+5], fill=s['border'], width=1)
    draw.text((x+34,y+52), p['brand'], font=fnt('serif',24), fill=s['text'])
    draw.text((x+34,y+89), p['shade'], font=fnt('italic',13), fill=lighter(s['text'],0.4))
    swatches(draw, p['swatches'], x+w-105, y+h//2+20)
    draw.ellipse([x+w-42,y+16,x+w-16,y+42], outline=s['accent2'], width=1)
    draw.ellipse([x+w-34,y+24,x+w-24,y+34], fill=s['accent2'])

def card_diagonal(draw, s, p, x, y, w, h):
    draw.rectangle([x,y,x+w,y+h], fill=(255,255,255), outline=s['border'], width=1)
    draw.line([x,y+80, x+118,y], fill=s['accent2'], width=2)
    cf, ct = fnt('sans',9), spaced(p['cat'],4)
    cw,ch = tbbox(draw,ct,cf)
    tx,ty = x+30,y-15
    draw.rounded_rectangle([tx-8,ty-4,tx+cw+8,ty+ch+4], radius=9, fill=s['accent'])
    draw.text((tx,ty), ct, font=cf, fill=(255,255,255))
    draw.text((x+28,y+24), p['brand'], font=fnt('serif',24), fill=s['text'])
    draw.text((x+28,y+60), p['shade'], font=fnt('italic',13), fill=lighter(s['text'],0.4))
    swatches(draw, p['swatches'], x+w-105, y+h//2+20)
    draw.line([x+w-48,y+h-14,x+w-10,y+h-14], fill=s['border'], width=1)
    draw.line([x+w-10,y+h-14,x+w-10,y+h-42], fill=s['border'], width=1)

def card_offset(draw, s, p, x, y, w, h):
    cy2 = y+18
    draw.rounded_rectangle([x,cy2,x+w,y+h], radius=14,
                            fill=(255,255,255), outline=s['border'], width=1)
    cf, ct = fnt('sans',9), spaced(p['cat'],4)
    cw,ch = tbbox(draw,ct,cf)
    tx,ty = x+32,y
    draw.rounded_rectangle([tx,ty,tx+cw+18,ty+22], radius=11,
                            fill=(255,255,255), outline=s['accent'], width=1)
    draw.text((tx+9,ty+4), ct, font=cf, fill=s['accent'])
    draw.line([x+w-62,cy2+10, x+w-10,cy2+62], fill=s['accent2'], width=1)
    draw.text((x+28,cy2+22), p['brand'], font=fnt('serif',24), fill=s['text'])
    draw.text((x+28,cy2+58), p['shade'], font=fnt('italic',13), fill=lighter(s['text'],0.4))
    swatches(draw, p['swatches'], x+w-105, cy2+h//2+10)

def card_sharp(draw, s, p, x, y, w, h):
    draw.rectangle([x,y,x+w,y+h], fill=(255,255,255), outline=s['border'], width=1)
    for ax,ay,sx2,sy2 in [(x,y,1,1),(x+w,y+h,-1,-1)]:
        draw.line([ax,ay,ax+sx2*32,ay], fill=s['accent'], width=2)
        draw.line([ax,ay,ax,ay+sy2*32], fill=s['accent'], width=2)
    gf = fnt('sans',56); gt = p['cat']
    gw,gh = tbbox(draw,gt,gf)
    draw.text((x+w-gw-20,y+h//2-gh//2), gt, font=gf, fill=lighter(s['text'],0.90))
    cf,ct = fnt('sans',9), spaced(p['cat'],4)
    draw.text((x+20,y+18), ct, font=cf, fill=s['accent'])
    cw2,ch2 = tbbox(draw,ct,cf)
    draw.line([x+20,y+18+ch2+4,x+20+80,y+18+ch2+4], fill=s['border'], width=1)
    draw.text((x+20,y+44), p['brand'], font=fnt('serif',24), fill=s['text'])
    draw.text((x+20,y+80), p['shade'], font=fnt('italic',13), fill=lighter(s['text'],0.4))
    swatches(draw, p['swatches'], x+w//2, y+h-36)

DRAWERS = {'pill':card_pill,'diagonal':card_diagonal,'offset':card_offset,'sharp':card_sharp}

# ── Season data ──────────────────────────────────────────────────────────

SEASONS = [
    {
        'id':'spring_light','name':'Spring Light','sub':'Warm  ·  Delicate  ·  Luminous',
        'hashtag':'#springlight',
        'bg':(255,251,249),'tint':(249,215,210),'accent':(215,92,97),
        'accent2':(241,186,179),'text':(80,38,35),'border':(209,142,143),
        'card_style':'pill',
        'products':[
            {'cat':'EYE','brand':'rom&nd','shade':'Bare Water Palette',
             'swatches':[(250,228,218),(232,188,175),(205,150,135),(175,112,100)]},
            {'cat':'BLUSH','brand':'dasique','shade':'Coral Nude No. 5',
             'swatches':[(255,202,182),(245,172,150),(228,140,118)]},
            {'cat':'LIP','brand':'LANEIGE','shade':'Lip Glowy Balm Berry',
             'swatches':[(222,102,112),(196,76,88),(170,55,66)]},
        ],
    },
    {
        'id':'spring_bright','name':'Spring Bright','sub':'Warm  ·  Vivid  ·  Radiant',
        'hashtag':'#springbright',
        'bg':(255,250,248),'tint':(255,212,196),'accent':(215,92,97),
        'accent2':(255,162,132),'text':(90,40,30),'border':(220,122,102),
        'card_style':'pill',
        'products':[
            {'cat':'EYE','brand':'Etude House','shade':'Play Color Eyes Coral Holic',
             'swatches':[(255,182,152),(245,152,120),(225,112,85),(200,80,60)]},
            {'cat':'BLUSH','brand':'CLIO','shade':'Coral Fleur',
             'swatches':[(255,192,162),(250,158,128),(235,122,96)]},
            {'cat':'LIP','brand':'rom&nd','shade':'Juicy Lasting Tint Elf Red',
             'swatches':[(222,62,62),(200,42,42),(178,30,30)]},
        ],
    },
    {
        'id':'summer_light','name':'Summer Light','sub':'Cool  ·  Airy  ·  Ethereal',
        'hashtag':'#summerlight',
        'bg':(250,249,255),'tint':(218,210,242),'accent':(148,128,198),
        'accent2':(198,185,228),'text':(58,48,90),'border':(178,163,212),
        'card_style':'diagonal',
        'products':[
            {'cat':'EYE','brand':'dasique','shade':'Shadow Palette Lavender Fog',
             'swatches':[(222,212,242),(196,182,226),(166,150,208),(138,120,188)]},
            {'cat':'BLUSH','brand':'Peripera','shade':'Ink Mood Glowy Cheek Rosy Pink',
             'swatches':[(255,200,212),(245,172,186),(230,142,160)]},
            {'cat':'LIP','brand':'LANEIGE','shade':'Lip Sleeping Mask Vanilla',
             'swatches':[(255,238,225),(246,218,202),(232,198,180)]},
        ],
    },
    {
        'id':'summer_mute','name':'Summer Mute','sub':'Cool  ·  Hazy  ·  Refined',
        'hashtag':'#summermute',
        'bg':(252,250,252),'tint':(226,216,230),'accent':(158,118,152),
        'accent2':(208,186,206),'text':(68,48,68),'border':(184,154,178),
        'card_style':'diagonal',
        'products':[
            {'cat':'EYE','brand':'rom&nd','shade':'Better Than Palette Dusty Rose',
             'swatches':[(220,192,196),(200,166,172),(175,140,146),(150,114,122)]},
            {'cat':'BLUSH','brand':'CLIO','shade':'Mauve Fog',
             'swatches':[(215,192,206),(196,166,184),(176,142,162)]},
            {'cat':'LIP','brand':'Peripera','shade':'Ink the Velvet Rosy Nude',
             'swatches':[(196,158,160),(175,132,135),(155,108,112)]},
        ],
    },
    {
        'id':'autumn_mute','name':'Autumn Mute','sub':'Warm  ·  Earthy  ·  Understated',
        'hashtag':'#autumnmute',
        'bg':(253,250,246),'tint':(236,216,196),'accent':(174,98,58),
        'accent2':(214,172,140),'text':(74,44,24),'border':(194,144,108),
        'card_style':'offset',
        'products':[
            {'cat':'EYE','brand':'dasique','shade':'Shadow Palette Brown Crinkle',
             'swatches':[(210,182,156),(185,150,120),(158,120,86),(130,92,62)]},
            {'cat':'BLUSH','brand':'rom&nd','shade':'Sauvage Blush Dry Terracotta',
             'swatches':[(216,156,122),(195,132,96),(175,108,73)]},
            {'cat':'LIP','brand':'CLIO','shade':'Tinted Tattoo Lip Burnt Fig',
             'swatches':[(155,76,56),(134,58,40),(114,42,28)]},
        ],
    },
    {
        'id':'autumn_deep','name':'Autumn Deep','sub':'Warm  ·  Rich  ·  Opulent',
        'hashtag':'#autumndeep',
        'bg':(252,248,244),'tint':(226,196,166),'accent':(147,45,40),
        'accent2':(194,118,78),'text':(64,28,14),'border':(168,88,58),
        'card_style':'offset',
        'products':[
            {'cat':'EYE','brand':'Etude House','shade':'Play Color Eyes Choco Brewery',
             'swatches':[(160,100,66),(134,76,46),(110,56,30),(85,38,18)]},
            {'cat':'BLUSH','brand':'dasique','shade':'Blush No. 11 Brick Nude',
             'swatches':[(210,140,100),(190,116,78),(168,90,58)]},
            {'cat':'LIP','brand':'rom&nd','shade':'Juicy Lasting Tint Witch Red',
             'swatches':[(168,40,36),(148,24,22),(128,14,12)]},
        ],
    },
    {
        'id':'winter_bright','name':'Winter Bright','sub':'Cool  ·  Crisp  ·  Luminous',
        'hashtag':'#winterbright',
        'bg':(248,249,255),'tint':(206,216,242),'accent':(78,98,198),
        'accent2':(168,184,228),'text':(28,38,90),'border':(138,156,212),
        'card_style':'sharp',
        'products':[
            {'cat':'EYE','brand':'CLIO','shade':'Pro Eye Palette Sharp Arctic',
             'swatches':[(216,226,246),(180,196,232),(140,160,212),(100,122,192)]},
            {'cat':'BLUSH','brand':'Peripera','shade':'Ink Mood Glowy Cheek Cherry Pop',
             'swatches':[(255,172,178),(240,142,150),(220,106,116)]},
            {'cat':'LIP','brand':'rom&nd','shade':'Juicy Lasting Tint Rose Blossom',
             'swatches':[(235,132,148),(215,106,124),(192,82,102)]},
        ],
    },
    {
        'id':'winter_dark','name':'Winter Dark','sub':'Cool  ·  Dramatic  ·  Intense',
        'hashtag':'#winterdark',
        'bg':(248,248,252),'tint':(192,192,218),'accent':(58,58,128),
        'accent2':(138,138,192),'text':(24,24,60),'border':(108,108,172),
        'card_style':'sharp',
        'products':[
            {'cat':'EYE','brand':'rom&nd','shade':'Better Than Palette Deep Ocean',
             'swatches':[(100,122,166),(74,96,146),(50,72,122),(30,48,96)]},
            {'cat':'BLUSH','brand':'CLIO','shade':'Mauve Berry',
             'swatches':[(170,122,156),(148,96,132),(125,72,110)]},
            {'cat':'LIP','brand':'Peripera','shade':'Ink the Velvet Dark Berry',
             'swatches':[(110,46,76),(88,28,58),(68,14,42)]},
        ],
    },
]

# ── Renderer ─────────────────────────────────────────────────────────────

def render(s):
    img = make_bg(s)
    draw = ImageDraw.Draw(img)
    M = 62
    accent = s['accent']; accent2 = s['accent2']
    text  = s['text'];    border  = s['border']

    # Brand name — top left
    draw.text((M, 52), spaced('VEU ALCHEMIST', 3), font=fnt('sans',10), fill=text)
    draw.line([W-M-38, 58, W-M, 58], fill=border, width=1)

    # Top rule
    draw.line([M, 86, W-M, 86], fill=accent2, width=1)

    # Season name — large Italiana
    name_f = fnt('serif', 108)
    nw, nh = tbbox(draw, s['name'], name_f)
    draw.text(((W-nw)//2, 105), s['name'], font=name_f, fill=text)

    # Subtitle
    sub_y = 105 + nh + 16
    sub_f = fnt('italic', 14)
    ctext(draw, s['sub'], sub_f, sub_y, lighter(text, 0.4))
    sw, _ = tbbox(draw, s['sub'], sub_f)
    cy_dot = sub_y + 9
    for dx in [-(sw//2+20), sw//2+20]:
        draw.ellipse([W//2+dx-4, cy_dot-4, W//2+dx+4, cy_dot+4], fill=accent2)

    # Mid rule
    rule_y = sub_y + 36
    draw.line([M+80, rule_y, W-M-80, rule_y], fill=border, width=1)

    # Cards
    card_y0 = rule_y + 32
    cw = W - 2*M - 24   # ~932px wide
    ch = 255
    gap = 30
    drawer = DRAWERS[s['card_style']]

    for i, prod in enumerate(s['products']):
        indent = 12 if i == 1 else 0
        cy = card_y0 + i*(ch+gap)
        drawer(draw, s, prod, M+12+indent, cy, cw-indent, ch)

    # Footer
    footer_y = card_y0 + 3*ch + 2*gap + 18
    draw.line([M, footer_y, W-M, footer_y], fill=accent2, width=1)

    ht_y = footer_y + 20
    ctext(draw, f"{s['hashtag']}  ·  #sgcolouranalysis", fnt('sans',11), ht_y, accent)
    ctext(draw, "find your season.  link in bio", fnt('italic',14), ht_y+32, lighter(text,0.32))

    # Ornament row
    orn_y = ht_y + 72
    for dx, sz in [(-24,1),(-12,2),(0,3),(12,2),(24,1)]:
        draw.ellipse([W//2+dx-sz, orn_y-sz, W//2+dx+sz, orn_y+sz], fill=border)

    # Bottom rule
    draw.line([M, H-52, W-M, H-52], fill=accent2, width=1)
    draw.text(((W - tbbox(draw, spaced('VEU ALCHEMIST',3), fnt('sans',9))[0])//2,
               H-42), spaced('VEU ALCHEMIST',3), font=fnt('sans',9), fill=lighter(text,0.55))

    path = f"{OUT}/{s['id']}.png"
    img.save(path, 'PNG')
    print(f"  {s['id']}.png")

if __name__ == '__main__':
    print("Generating 8 posts...")
    for s in SEASONS:
        render(s)
    print(f"\nDone → {OUT}/")
