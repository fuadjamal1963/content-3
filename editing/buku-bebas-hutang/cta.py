from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
out_cta, card_in, out_card = sys.argv[1:4]
# --- yellow "beg kuning" pill (reference CTA) ---
F=ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",58)
E=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
em=Image.new('RGBA',(136,128),(0,0,0,0)); ImageDraw.Draw(em).text((0,0),"\U0001F6CD",font=E,embedded_color=True)
em=em.crop(em.getbbox()).resize((62,62),Image.LANCZOS)
txt="beg kuning"; tw=F.getlength(txt)
pw,ph=int(tw+62+28+70),104
pad=30
im=Image.new('RGBA',(pw+2*pad,ph+2*pad),(0,0,0,0))
sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+8,pad+pw,pad+ph+8),radius=ph//2,fill=(0,0,0,150))
im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(10)))
gl=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(gl).rounded_rectangle((pad-4,pad-4,pad+pw+4,pad+ph+4),radius=ph//2,fill=(255,214,10,150))
im=Image.alpha_composite(im,gl.filter(ImageFilter.GaussianBlur(14)))
d=ImageDraw.Draw(im)
d.rounded_rectangle((pad,pad,pad+pw,pad+ph),radius=ph//2,fill=(255,214,10,255))
x=pad+35; im.alpha_composite(em,(x,pad+(ph-62)//2)); x+=62+18
d.text((x,pad+ph/2),txt,font=F,fill=(17,17,17,255),anchor='lm')
im.save(out_cta); print('cta',im.size)
# --- book card, tilted ---
c=Image.open(card_in).convert('RGBA')
c=c.resize((int(c.width*0.62),int(c.height*0.62)),Image.LANCZOS)
c=c.rotate(5,resample=Image.BICUBIC,expand=True)
c.save(out_card); print('card',c.size)
