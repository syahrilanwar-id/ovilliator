from PIL import Image, ImageDraw, ImageFont
import sys
S='konten/2026-12-26/ig-squishy-lucu/sumber/'
OUT='konten/2026-12-26/ig-squishy-lucu/'
F='.claude/skills/konten-kreator-ovi/assets/font/'
BOLD=F+'Poppins-Bold.ttf'; REG=F+'Nunito-wght.ttf'
PINK="#FF8FB1"; PD="#D8437D"; TEAL="#26A69A"; TD="#00796B"; CARD="#FFF7F3"; INK="#1E3C46"
W,H=1080,1350; M=70
def f(p,s,w=400):
    x=ImageFont.truetype(p,s)
    if p==REG: x.set_variation_by_axes([w])
    return x
L=[Image.open(S+f'lama-{i}.jpg').convert('RGB') for i in range(1,6)]
crop=lambda i,b: L[i-1].crop(b)
ghost=crop(1,(72,490,478,1078)); egg=crop(1,(608,490,1007,1078))
eggbig=crop(2,(1152-1080+0,195,2088-1080,745)) if False else crop(2,(72,197,1007,745))
box=crop(4,(72,377,1007,936)); ovi=crop(5,(72,277,1007,956))
def rr(im,size,r=36):
    im=im.copy(); 
    iw,ih=im.size; tw,th=size; sc=max(tw/iw,th/ih)
    im=im.resize((int(iw*sc)+1,int(ih*sc)+1),Image.LANCZOS)
    x=(im.width-tw)//2; y=(im.height-th)//2; im=im.crop((x,y,x+tw,y+th))
    m=Image.new('L',(tw*3,th*3),0); ImageDraw.Draw(m).rounded_rectangle((0,0,tw*3-1,th*3-1),r*3,fill=255)
    return im,m.resize((tw,th),Image.LANCZOS)
def base(bg=CARD,circ="#FFE0EA"):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    d.ellipse((620,-380,1380,300),fill=circ)
    d.text((M,H-78),"@ovilliator",font=f(BOLD,28),fill=TD)
    t="#affiliate"; ft=f(BOLD,28); d.text((W-M-d.textlength(t,font=ft),H-78),t,font=ft,fill=TD)
    return im,d
def title(d,y,parts,size=78):
    ft=f(BOLD,size)
    for line in parts:
        x=M
        for txt,col in line:
            d.text((x,y),txt,font=ft,fill=col); x+=d.textlength(txt,font=ft)
        y+=int(size*1.18)
    return y
def pill(d,y,t,col):
    ft=f(BOLD,30); w=d.textlength(t,font=ft)
    d.rounded_rectangle((M,y,M+w+44,y+56),28,fill=col); d.text((M+22,y+9),t,font=ft,fill="white")
def textbox(im,d,y,h,lines):
    d.rounded_rectangle((M,y,W-M,y+h),30,fill="white")
    yy=y+38
    for txt,ft,col in lines:
        for ln in wrapt(d,txt,ft,W-2*M-80):
            d.text((M+40,yy),ln,font=ft,fill=col); yy+=int(ft.size*1.4)
        yy+=10
def wrapt(d,t,ft,w):
    out=[];l=""
    for x in t.split():
        s=(l+" "+x).strip()
        if d.textlength(s,font=ft)<=w: l=s
        else: out.append(l); l=x
    out.append(l); return out
# 1
im,d=base(); pill(d,80,"Squishy Pilihan Ovi",TD)
y=title(d,170,[[("Dua squishy gemas,",INK)],[("sama-sama ",INK),("Rp150 ribu",PD)]])
for i,src in enumerate([ghost,egg]):
    p,mk=rr(src,(455,590)); im.paste(p,(M+i*(455+30),y+30),mk)
av,mk=rr(ovi,(110,110),55); yy=y+30+590+40
im.paste(av,(M,yy),mk)
d.text((M+135,yy+12),"Ghost Jumbo & Eggplant Slow Rising",font=f(BOLD,34),fill=INK)
d.text((M+135,yy+60),"Ovi, teman virtualmu",font=f(REG,30,500),fill=INK)
im.save(OUT+'1.jpg',quality=92)
# 2
im,d=base(); y=title(d,90,[[("Si hantu putih ",PD),("👻",PD)]][:0] or [[("Si hantu putih",PD)]])
p,mk=rr(ghost,(560,680)); im.paste(p,((W-560)//2,y+20),mk)
textbox(im,d,y+20+680+30,230,[("Ghost Jumbo berpita ungu",f(BOLD,40),TD),("Ukurannya 14 × 12 cm, dan langsung balik ke bentuk semula setelah diremas.",f(REG,38,500),INK)])
im.save(OUT+'2.jpg',quality=92)
# 3
im,d=base("#E8F5F3","#CDEBE6"); y=title(d,90,[[("Si terong ungu",PD)]])
p,mk=rr(eggbig,(W-2*M,680)); im.paste(p,(M,y+20),mk)
textbox(im,d,y+20+680+30,230,[("Eggplant Slow Rising",f(BOLD,40),TD),("Dipencet, lalu mengembang lagi pelan-pelan. Seru dilihat sambil santai.",f(REG,38,500),INK)])
im.save(OUT+'3.jpg',quality=92)
# 4
im,d=base(); pill(d,80,"Ide Kado",PD); y=title(d,170,[[("Lucu buat ",INK),("kado kecil",PD)]])
p,mk=rr(box,(W-2*M,640)); im.paste(p,(M,y+20),mk)
textbox(im,d,y+20+640+30,290,[("Terong datang dalam boks bening, jadi enak langsung dijadikan kado.",f(REG,38,500),INK),("Buat si kecil, ikuti batas usia di kemasan ya.",f(BOLD,36),TD)])
im.save(OUT+'4.jpg',quality=92)
# 5
im,d=base(); y=title(d,90,[[("Kamu pilih hantu",PD)],[("atau terong?",PD)]])
p,mk=rr(ovi,(W-2*M,620)); im.paste(p,(M,y+20),mk)
textbox(im,d,y+20+620+30,220,[("Link affiliate ada di Threads @ovilliator",f(BOLD,36),TD),("Harga dicek 22 Des 2026 dan bisa berubah. Belanja lewat link bisa memberi Ovi komisi.",f(REG,32,500),INK)])
im.save(OUT+'5.jpg',quality=92)
ims=[Image.open(OUT+f'{i}.jpg').resize((432,540)) for i in range(1,6)]
c=Image.new('RGB',(2160,540)); [c.paste(x,(432*i,0)) for i,x in enumerate(ims)]; c.save(OUT+'pratinjau.jpg',quality=88)
