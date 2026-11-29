"""Build ASS overlay (word-pop captions + neon top callouts) in the reference style."""
import json, re, sys
from PIL import ImageFont

W, H = 1080, 1920
END = float(sys.argv[3]) if len(sys.argv) > 3 else 186.4
words = json.load(open(sys.argv[1]))  # [{"w","s","e"}]
OUT = sys.argv[2]

F_BIG = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
F_CAP = F_BIG
F_PILL = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"

def tw(text, path, size, spacing=0):
    f = ImageFont.truetype(path, size)
    return f.getlength(text) + spacing * max(len(text) - 1, 0)

def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

# colours (ASS = &HAABBGGRR)
CYAN = "&H00FFE52E&"      # #2EE5FF neon cyan
CYAN_SOFT = "&H00FFD9A8&" # pale cyan for mono label
WHITE = "&H00FFFFFF&"
GREY = "&H00B4B4B4&"

hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,84,&H00FFFFFF,&H00FFFFFF,&H64000000,&H8C000000,0,0,0,0,100,100,0,0,1,3,5,5,60,60,0,1
Style: Label,JetBrains Mono SemiBold,34,&H00FFD9A8,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,4,0,1,0,2,5,0,0,0,1
Style: Big,Inter Display Black,136,&H00FFFFFF,&H00FFFFFF,&H50000000,&H78000000,0,0,0,0,100,100,0,0,1,0,6,5,0,0,0,1
Style: Glow,Inter Display Black,136,&H00FFE52E,&H00FFFFFF,&H00FFE52E,&H00000000,0,0,0,0,100,100,0,0,1,6,0,5,0,0,0,1
Style: Pill,Inter Display ExtraBold,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,5,0,0,0,1
Style: Box,Inter Display Black,10,&H00FFFFFF,&H00FFFFFF,&H00FFE52E,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
def add(layer, a, b, style, text):
    ev.append(f"Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{text}")

# ---------------- top callouts ----------------
# (start, end, label, white part, cyan part, pill)
CALL = [
    (0.0, 12.1, "HARI INI SAYA DI:", "TEPI ", "PANTAI", "MUHASABAH USIA EMAS"),
    (12.1, 25.0, "BETAPA CEPATNYA:", "MASA ", "BERLALU", "DAHULU KITA PUN BEGITU"),
    (25.0, 48.1, "BILA SEMAKIN DEWASA:", "HAR", "TA", "PANGKAT • WANG • KERJAYA"),
    (48.1, 71.2, "BILA MASUK KE:", "USIA ", "EMAS", "KEUTAMAAN HIDUP BERUBAH"),
    (71.2, 93.4, "HARTA TAK DAPAT BELI:", "SIHAT", "", "TUBUH SIHAT • TIDUR LENA"),
    (93.4, 119.4, "JANGAN SESEKALI LUPA:", "DIRI ", "KITA", "HIDUP INI IBARAT RODA"),
    (119.4, 150.0, "SAHABAT-SAHABAT,", "HARGAI ", "MASA", "PASANGAN • ANAK • CUCU"),
    (150.0, 166.6, "YANG KITA TINGGALKAN:", "KASIH ", "SAYANG", "KENANGAN & NILAI HIDUP"),
    (166.6, END, "KEKAYAAN SEBENAR:", "HATI ", "TENANG", "SEMOGA ALLAH BERKATI"),
]
Y_LABEL, Y_BIG, Y_PILL = 200, 300, 405
CFG = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
if 'calls' in CFG: CALL = [tuple(c) for c in CFG['calls']]
CAP_ALT = CFG.get('cap_alt', [])  # [[start,end,y]]
prevc = None
for (a, b, label, wpart, cpart, pill) in CALL:
    same = prevc is not None and prevc[0] == label and prevc[1] == pill; prevc = (label, pill)
    b = min(b, END)
    pop = r"{\fscx70\fscy70\alpha&HFF&\t(0,140,\fscx106\fscy106\alpha&H00&)\t(140,240,\fscx100\fscy100)}"
    add(5, a, b, "Label", rf"{{\pos({W//2},{Y_LABEL})" + ("" if same else r"\fad(120,0)") + rf"}}{label}")
    # big line: white + cyan, cyan glow behind
    full = wpart + cpart
    wW = tw(wpart, F_BIG, 136); cW = tw(cpart, F_BIG, 136)
    total = wW + cW
    x0 = W / 2 - total / 2
    FS = int(136 * min(1.0, 930 / max(total, 1)))
    if cpart:
        cx = x0 + wW + cW / 2
        add(3, a, b, "Glow", rf"{{\pos({W//2},{Y_BIG})\fs{FS}\blur14\fscx70\fscy70\t(0,140,\fscx106\fscy106)\t(140,240,\fscx100\fscy100)}}{{\alpha&HFF&}}{wpart}{{\alpha&H40&}}{cpart}")
    big = rf"{{\pos({W//2},{Y_BIG})\fs{FS}}}" + pop + wpart + (rf"{{\c{CYAN}}}{cpart}" if cpart else "")
    add(5, a, b, "Big", big)
    # pill
    pw = tw(pill, F_PILL, 30, 1) + 56; ph = 52; r = ph / 2
    px, py = W / 2 - pw / 2, Y_PILL - ph / 2
    def rr(w, h, r):
        k = 0.5523 * r
        return (f"m {r} 0 l {w-r} 0 b {w-r+k} 0 {w} {r-k} {w} {r} b {w} {r+k} {w-r+k} {h} {w-r} {h} "
                f"l {r} {h} b {r-k} {h} 0 {r+k} 0 {r} b 0 {r-k} {r-k} 0 {r} 0")
    shape = rr(pw, ph, r)
    pfad = "" if same else r"{\fad(180,0)}"
    pd = 0 if same else 0.12
    add(4, a + pd, b, "Box", rf"{{\pos({px:.0f},{py:.0f})\p1\bord4\blur6\1a&HFF&\3c{CYAN}\3a&H30&}}{pfad}{shape}")
    add(4, a + pd, b, "Box", rf"{{\pos({px:.0f},{py:.0f})\p1\bord2.5\1c&H1A0E05&\1a&H50&\3c{CYAN}}}{pfad}{shape}")
    add(5, a + pd, b, "Pill", rf"{{\pos({W//2},{Y_PILL+1})}}{pfad}{pill}")

# ---------------- word-pop captions ----------------
Y_CAP = 1395
MAXW = 3
MAXPX = 900
chunks, cur = [], []
for i, w in enumerate(words):
    if w["s"] >= END:
        break
    brk = False
    if cur:
        gap = w["s"] - cur[-1]["e"]
        txt = " ".join(x["w"] for x in cur + [w]).upper()
        if len(cur) >= MAXW or gap > 0.35 or tw(txt, F_CAP, 84) > MAXPX or cur[-1].get("brk"):
            brk = True
    if brk:
        chunks.append(cur); cur = []
    cur.append(w)
if cur:
    chunks.append(cur)

for ci, ch in enumerate(chunks):
    nxt = chunks[ci + 1][0]["s"] if ci + 1 < len(chunks) else END
    chunk_end = min(max(ch[-1]["e"] + 0.25, ch[-1]["e"]), nxt, END)
    for j, w in enumerate(ch):
        a = w["s"] if j else w["s"]
        b = ch[j + 1]["s"] if j + 1 < len(ch) else chunk_end
        if b - a < 0.04:
            continue
        parts = []
        for k, x in enumerate(ch[: j + 1]):
            t = x["w"].upper()
            if k == j:
                parts.append(rf"{{\c{GREY}\t(0,110,\c{WHITE})}}{t}")
            else:
                parts.append(rf"{{\c{WHITE}}}{t}")
        body = " ".join(parts)
        anim = r"\fscx92\fscy92\t(0,90,\fscx100\fscy100)" if j == 0 else ""
        yy = next((c[2] for c in CAP_ALT if c[0] <= a < c[1]), Y_CAP)
        add(2, a, b, "Cap", rf"{{\pos({W//2},{yy}){anim}}}{body}")

open(OUT, "w").write(hdr + "\n".join(ev) + "\n")
print("events", len(ev), "chunks", len(chunks))
