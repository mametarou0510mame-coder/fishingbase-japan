import thumb as T
from PIL import Image
K=dict(rot=4,w=960,at=(520,-14),jj=(590,56,462,3),jn='jig3')
V=dict(p1=T.A(),
p2=T.A2(**K),
p3=T.A2(tg="ジグ・ミノー・ダイペンを3Dで再現",lines=(("止めたジグは",92,T.WT,118),("横を向く",146,T.YL,222)),tgs=39,**K),
p4=T.A2(tg="竿を止めた、その時",lines=(("水中のルアーは",78,T.WT,122),("こう動く",150,T.YL,218)),tgs=50,**K))
for n,i in V.items(): i.convert("RGB").save(f"thumb/{n}.png")
S=Image.new("RGB",(1300,1130),"white")
for i,n in enumerate(V): im=Image.open(f"thumb/{n}.png"); S.paste(im.resize((640,360),3),(i%2*655,i//2*370)); S.paste(im.resize((200,112),3),(i*220+10,760))
S.save("f.jpg")
