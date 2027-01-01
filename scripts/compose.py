import argparse, json, os, random, secrets, sys
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageColor, ImageStat

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass  # Optional HEIC support.

ROOT = Path(__file__).resolve().parents[1]
LAYOUTS = json.loads((ROOT / "assets/layouts.json").read_text(encoding="utf-8"))

def generate_layout(count, seed=None, fixed=False):
    """Return normalized rectangles. Supporting-photo order is never shuffled."""
    if count not in (5, 6, 7):
        raise ValueError("Expected 5, 6, or 7 photos including hero")
    base = LAYOUTS[str(count)]
    if fixed:
        return {"hero": list(base["hero"]), "tiles": [list(r) for r in base["tiles"]],
                "seed": None, "fixed": True, "fallback": False}

    if seed is None:
        seed = secrets.randbits(64)
    rng = random.Random(seed)
    mirror = rng.random() < 0.5
    base_tiles = [[1-c,b,1-a,d] if mirror else [a,b,c,d] for a,b,c,d in base["tiles"]]
    hero = [0, 0, 1, base["hero"][3] + rng.uniform(-.025, .02)]

    def valid(tiles):
        for i, (a,b,c,d) in enumerate(tiles):
            if not (.017 <= a < c <= .983 and .55 <= b < d <= .993):
                return False
            for e,f,g,h in tiles[i+1:]:
                # A positive separation on at least one axis means no overlap.
                if max(e-c, a-g, f-d, b-h) < .010:
                    return False
        return any(b < hero[3]-.03 and d > hero[3]+.04 for a,b,c,d in tiles)

    for _ in range(100):
        tiles = []
        for a,b,c,d in base_tiles:
            x = (a+c)/2 + rng.uniform(-.018, .018)
            y = (b+d)/2 + rng.uniform(-.027, .027)
            w = (c-a) * rng.uniform(.92, 1.04)
            h = (d-b) * rng.uniform(.92, 1.04)
            tiles.append([x-w/2, y-h/2, x+w/2, y+h/2])
        if valid(tiles):
            return {"hero": hero, "tiles": tiles, "seed": seed,
                    "fixed": False, "fallback": False}
    # A known safe original template is preferable to a forced invalid layout.
    return {"hero": list(base["hero"]), "tiles": [list(r) for r in base["tiles"]],
            "seed": seed, "fixed": False, "fallback": True}


def coords(r,n): return tuple(round(x*n) for x in r)
def box_size(r): return (r[2]-r[0],r[3]-r[1])
def load_photo(path):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert("RGB")
def fit(im,box,focus):
    return ImageOps.fit(im,box_size(box),method=Image.Resampling.LANCZOS,centering=tuple(focus))
def font(size,path=None):
    if path: return ImageFont.truetype(path,size)
    paths = [
        Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/"simkai.ttf",
        Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/"msyh.ttc",
        Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/"simsun.ttc",
        Path("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    ]
    for p in paths:
        if p.is_file(): return ImageFont.truetype(str(p),size)
    return ImageFont.load_default(size=size)
def palette(hero):
    # Representative low-field color from a bounded, downsampled strip.
    x,y=hero.size
    a=hero.crop((round(x*.12),round(y*.82),round(x*.88),round(y*.97))).resize((60,20))
    rgb=ImageStat.Stat(a).median
    # Slightly mute to unify the lower background, avoid extreme white/black.
    return tuple(max(22,min(223,round(v*.91+12))) for v in rgb)
def luminance(rgb):
    return sum(k*v for k,v in zip((.2126,.7152,.0722),rgb))
def render(images,title,n,output,focus=None,color=None,font_path=None,demo=False,title_color=None,
           seed=None,fixed_layout=False,layout_out=None):
    count=len(images)
    if count not in (5,6,7): raise ValueError("Expected 5, 6, or 7 photos including hero")
    if not 800<=n<=6000: raise ValueError("Size must be 800..6000")
    if focus is None: focus=[[.5,.5]]*count
    if len(focus)!=count or any(len(p)!=2 or any(not isinstance(v,(int,float)) or not 0<=v<=1 for v in p) for p in focus):
        raise ValueError("Focus requires one [x,y] pair within [0,1] per image")
    layout=generate_layout(count,seed,fixed_layout)
    hero_box=coords(layout["hero"],n)
    hero=fit(images[0],hero_box,focus[0])
    bg=ImageColor.getrgb(color) if color else palette(hero)
    canvas=Image.new("RGB",(n,n),bg)
    canvas.paste(hero,hero_box[:2])
    rects=[coords(r,n) for r in layout["tiles"]]
    for im,rect,f in zip(images[1:],rects,focus[1:]):
        canvas.paste(fit(im,rect,f),rect[:2])
    if title:
        draw=ImageDraw.Draw(canvas)
        label="— "+title+" —"
        title_font=font(max(18,round(n*.028)),font_path)
        topbox=(round(n*.2),round(n*.028),round(n*.8),round(n*.095))
        lum=luminance(ImageStat.Stat(canvas.crop(topbox)).mean)
        ink=ImageColor.getrgb(title_color) if title_color else ((248,248,244) if lum<137 else tuple(max(20,round(c*.53)) for c in bg))
        # Fit title in width; retain intentional top negative space.
        fs=max(18,round(n*.028))
        while draw.textlength(label,font=title_font)>n*.87 and fs>18:
            fs-=2;title_font=font(fs,font_path)
        draw.text((n*.5,n*.055),label,font=title_font,fill=ink,anchor="mm")
    out=Path(output)
    if demo:
        # Clearly labeled geometry storyboard, not fabricated real trip photos.
        draw=ImageDraw.Draw(canvas)
        for i,r in enumerate(rects,2):
            draw.rectangle(r,outline=(250,250,247),width=max(1,n//500))
            draw.text(((r[0]+r[2])/2,(r[1]+r[3])/2),f"{i:02d}",font=font(max(16,n//45),font_path),fill=(252,250,247),anchor="mm")
        draw.text((n*.5,n*.37),"01 HERO / LANDSCAPE",font=font(max(20,n//33),font_path),fill=(248,248,242),anchor="mm")
    if out.suffix.lower() not in (".jpg",".jpeg",".png"):
        raise ValueError("Output extension must be .png or .jpg")
    plan = Path(layout_out) if layout_out else None
    if plan is not None:
        if plan.resolve() == out.resolve() or plan.exists():
            raise FileExistsError("Layout output must be a new, separate file")
        plan.parent.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True,exist_ok=True)
    # Never overwrite an input or existing export.
    with out.open("xb") as f:
        if out.suffix.lower() in (".jpg",".jpeg"): canvas.save(f,format="JPEG",quality=95,subsampling=0)
        elif out.suffix.lower()==".png": canvas.save(f,format="PNG")
    if plan is not None:
        with plan.open("x", encoding="utf-8") as f:
            json.dump(layout,f,indent=2)
    return out

def demo_images(count):
    colors=[(75,110,130),(112,125,112),(130,143,155),(89,113,145),(150,113,103),(105,127,129),(116,117,150)]
    return [Image.new("RGB",(1200,900) if i==0 else (500,650),colors[i]) for i in range(count)]

def main():
    p=argparse.ArgumentParser(description="Travel collage; 5/6/7 images, first hero")
    p.add_argument("photos",nargs="*")
    p.add_argument("--title",default="")
    p.add_argument("--output",required=True)
    p.add_argument("--size",type=int,default=2400)
    p.add_argument("--focus")
    p.add_argument("--font")
    p.add_argument("--color")
    p.add_argument("--title-color")
    p.add_argument("--demo",type=int,choices=[5,6,7])
    layout_mode=p.add_mutually_exclusive_group()
    layout_mode.add_argument("--seed",type=int,help="Reproduce a randomized layout")
    layout_mode.add_argument("--fixed-layout",action="store_true",help="Use the legacy template")
    p.add_argument("--layout-out",help="Save seed and rectangles as a new JSON file (no photo paths)")
    a=p.parse_args()
    if a.demo and a.photos: p.error("Demo does not accept photos")
    if Path(a.output).suffix.lower() not in (".png",".jpg",".jpeg"): p.error("Use .png or .jpg")
    if Path(a.output).resolve() in [Path(x).resolve() for x in a.photos]: p.error("Cannot overwrite inputs")
    if a.layout_out:
        plan=Path(a.layout_out).resolve()
        if plan == Path(a.output).resolve() or plan in [Path(x).resolve() for x in a.photos]:
            p.error("Layout output must be separate from inputs and image output")
    images=demo_images(a.demo) if a.demo else [load_photo(x) for x in a.photos]
    focus=json.loads(Path(a.focus).read_text(encoding="utf-8")) if a.focus else None
    seed=None if a.fixed_layout else (a.seed if a.seed is not None else secrets.randbits(64))
    print(render(images,a.title,a.size,a.output,focus,a.color,a.font,bool(a.demo),a.title_color,
                 seed,a.fixed_layout,a.layout_out))
    if seed is not None:
        print(f"Layout seed: {seed}",file=sys.stderr)
if __name__=="__main__": main()
