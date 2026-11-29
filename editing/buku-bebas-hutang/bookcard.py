from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
import sys
im=Image.open(sys.argv[1]).convert('RGB')
Wb,Hb=460,640
card=im.transform((Wb,Hb),Image.QUAD,(8,90, 20,648, 492,640, 432,28),Image.BICUBIC)
card=card.crop((4,0,int(Wb*0.905),Hb-6))
card=ImageEnhance.Sharpness(card).enhance(1.8); card=ImageEnhance.Contrast(card).enhance(1.08); card=ImageEnhance.Color(card).enhance(1.1)
card=card.resize((int(card.width*0.9),int(card.height*0.9)),Image.LANCZOS)
w,h=card.size; pad=40
out=Image.new('RGBA',(w+2*pad,h+2*pad),(0,0,0,0))
glow=Image.new('RGBA',out.size,(0,0,0,0)); d=ImageDraw.Draw(glow)
d.rounded_rectangle((pad-10,pad-10,pad+w+10,pad+h+10),radius=26,fill=(255,214,10,255))
out=Image.alpha_composite(out,glow.filter(ImageFilter.GaussianBlur(16)))
d=ImageDraw.Draw(out); d.rounded_rectangle((pad-7,pad-7,pad+w+7,pad+h+7),radius=22,fill=(255,214,10,255))
mask=Image.new('L',card.size,0); ImageDraw.Draw(mask).rounded_rectangle((0,0,w,h),radius=16,fill=255)
out.paste(card,(pad,pad),mask)
out.save(sys.argv[2]); print(out.size)
