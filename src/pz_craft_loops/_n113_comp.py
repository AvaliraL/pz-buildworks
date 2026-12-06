import os, warnings
warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image, ImageDraw
import kbw_tilepatch as k, dylan_more_data as d
root=r"c:\Users\josep\Kiro\pz_craft_loops\_n113_tmp_after2"
os.makedirs(root+r"\42\media\texturepacks",exist_ok=True); os.makedirs(root+r"\common\media",exist_ok=True)
k.write_iceshell_assets(root+r"\42\media", root+r"\common\media", include_fridges=True)
def load(tag):
    dm=r"c:\Users\josep\Kiro\pz_craft_loops\_n113_tmp_%s\common\media\depthmaps"%tag
    return Image.open(dm+r"\DEPTH_KBWCommunityIceShell.png").convert("RGBA"), Image.open(dm+r"\DEPTH_KBWCommunityIceShellB.png").convert("RGBA")
def cell(maps,slot):
    A,B=maps; im,s=(A,slot) if slot<d.SPLIT else (B,slot-d.SPLIT)
    cols=im.size[0]//128
    return np.array(im.crop(((s%cols)*128,(s//cols)*256,(s%cols)*128+128,(s//cols)*256+256)))
whole=np.array(Image.open(k._VANILLA_DEPTH_WHOLE).convert("RGBA"))
mb,ma=load("before"),load("after2")
slot=lambda sh,s:d.BASE+d._POS[(sh,s)]
raw=lambda s:np.array(Image.open("_cache_dylan/DylansRandomFurniture04_%d.png"%s).convert("RGBA"))
final=lambda s:np.array(k.DYLAN_FINAL[d.copy_name(d.R4,s)])
def panel(art_list, depth_list):
    # background: diagonal stripes; a pixel with depth>0 hides the stripes (grey), then art over it
    bg=np.zeros((256,128,4),np.uint8); bg[:,:,3]=255
    yy,xx=np.mgrid[0:256,0:128]; st=((xx+yy)//6)%2==0
    bg[st]=(200,60,60,255); bg[~st]=(240,240,240,255)
    out=bg.copy()
    for dep in depth_list:
        out[dep]=(70,70,90,255)        # cut-out: stripes hidden under depth
    im=Image.fromarray(out,"RGBA")
    for a in art_list: im.alpha_composite(Image.fromarray(a,"RGBA"))
    return im.crop((14,120,114,200)).resize((300,240),Image.NEAREST)
rack_b=cell(mb,slot(d.R4,25))[:,:,0]>0; ovl_b=whole[:,:,0]>0
rack_a=cell(ma,slot(d.R4,25))[:,:,0]>0; ovl_a=cell(ma,slot(d.R4,24))[:,:,0]>0
rack_art=final(25); ovl_art_b=raw(24); ovl_art_a=final(24)
P=[panel([rack_art],[rack_b]), panel([rack_art,ovl_art_b],[rack_b,ovl_b]), panel([rack_art],[rack_a]), panel([rack_art,ovl_art_a],[rack_a,ovl_a])]
W=Image.new("RGBA",(1200,280),(255,255,255,255)); dr=ImageDraw.Draw(W)
for i,p in enumerate(P):
    W.alpha_composite(p,(i*300,40))
for i,t in enumerate(["before: empty rack","before: rack + papers","after: empty rack","after: rack + papers"]): dr.text((i*300+4,4),t,fill=(0,0,0,255))
dr.text((4,24),"stripes = a farther object behind; dark = stripes hidden by depth written under transparent art",fill=(0,0,0,255))
W.save(r"c:\Users\josep\Kiro\zomboid\communitytilepack\dylan\_desk_rack_overlay_fix.png")
print("hidden-over-empty px before/after: rack", int((rack_b&(rack_art[:,:,3]==0)).sum()), int((rack_a&(rack_art[:,:,3]==0)).sum()),
      "overlay", int((ovl_b&(ovl_art_b[:,:,3]==0)).sum()), int((ovl_a&(ovl_art_a[:,:,3]==0)).sum()))
# new pieces sanity: mirrored field radio tiles have art + depth
for s in (1012,1013,1014,1015):
    nm=d.copy_name(d.R3,s); sl=slot(d.R3,s); a=np.array(k.DYLAN_FINAL[nm])[:,:,3]; c=cell(ma,sl)[:,:,0]>0
    print(nm,"art",int((a>0).sum()),"depth",int(c.sum()),"depth over empty",int((c&(a==0)).sum()),"art no depth",int(((a>0)&~c).sum()), "shift",k.DYLAN_SHIFT.get(nm))
for s in (12,13,14,15):
    nm=d.copy_name(d.R3,s); print(nm,"shift",k.DYLAN_SHIFT.get(nm))
