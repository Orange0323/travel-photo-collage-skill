import hashlib
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/compose.py"
LAYOUTS = json.loads((ROOT / "assets/layouts.json").read_text())
sys.path.insert(0, str(ROOT / "scripts"))
from compose import generate_layout


class TestTravelCollage(unittest.TestCase):
    def test_slot_geometry(self):
        for n in (5, 6, 7):
            tiles = LAYOUTS[str(n)]["tiles"]
            self.assertEqual(len(tiles), n - 1)
            for i, (x1, y1, x2, y2) in enumerate(tiles):
                self.assertTrue(0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1)
                for a,b,c,d in tiles[i+1:]:
                    self.assertFalse(max(a,x1)<min(c,x2) and max(b,y1)<min(d,y2))

    def test_seeded_geometry(self):
        for count in (5,6,7):
            observed=set()
            for seed in range(1000):
                layout=generate_layout(count,seed)
                self.assertEqual(layout,generate_layout(count,seed))
                self.assertFalse(layout["fallback"], (count,seed))
                self.assertEqual(len(layout["tiles"]),count-1)
                hero=layout["hero"][3]
                self.assertTrue(.65 <= hero <= .8)
                self.assertTrue(any(y1<hero-.03 and y2>hero+.04 for x1,y1,x2,y2 in layout["tiles"]))
                for i,(a,b,c,d) in enumerate(layout["tiles"]):
                    self.assertTrue(.017<=a<c<=.983 and .55<=b<d<=.993)
                    for e,f,g,h in layout["tiles"][i+1:]:
                        self.assertGreaterEqual(max(e-c,a-g,f-d,b-h),.010)
                observed.add(json.dumps(layout["tiles"]))
            self.assertEqual(len(observed),1000)
            legacy=generate_layout(count,fixed=True)
            self.assertEqual(legacy["tiles"],LAYOUTS[str(count)]["tiles"])
            self.assertEqual(legacy["hero"],LAYOUTS[str(count)]["hero"])

    def test_random_default_and_mixed_aspect_focus(self):
        # A striped synthetic landscape makes crop centering measurable.
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t)
            paths=[]
            for i, size in enumerate(((1600,900),(900,400),(400,900),(750,750),(1200,500))):
                p=root/f"mixed-{i}.png"
                im=Image.new("RGB",size,(20,40,60))
                im.paste((225,60,20),(0,0,size[0]//2,size[1]))
                im.save(p)
                paths.append(p)
            focus=root/"focus.json"
            focus.write_text(json.dumps([[.5,.5],[1,.5],[0,.5],[.5,.5],[1,.5]]))
            plans=[]
            for i in range(2):
                out=root/f"random-{i}.png"
                plan=root/f"random-{i}.json"
                subprocess.run([sys.executable,str(SCRIPT),"--size","800",
                                "--focus",str(focus),"--layout-out",str(plan),"--output",str(out),
                                *map(str,paths)],check=True,capture_output=True)
                layout=json.loads(plan.read_text())
                self.assertIsInstance(layout["seed"],int)
                self.assertEqual(layout,generate_layout(5,layout["seed"]))
                self.assertEqual(set(layout),{"hero","tiles","seed","fixed","fallback"})
                with Image.open(out) as rendered:
                    self.assertEqual(rendered.size,(800,800))
                plans.append(layout)
            self.assertNotEqual(plans[0]["seed"],plans[1]["seed"])

    def test_render_and_preserve_source(self):
        colors=[(50,90,120),(201,15,30),(25,161,55),(60,40,190),(190,87,12),(101,18,177),(12,198,201)]
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t)
            paths=[]
            for i,color in enumerate(colors):
                p=root/f"input-{i}.png"
                Image.new("RGB",(1000,750) if i==0 else (350+i*15,500),color).save(p)
                paths.append(p)
            hashes={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
            for count in (5,6,7):
                out=root/f"test-{count}.png"
                cmd=[sys.executable,str(SCRIPT),"--fixed-layout","--size","1000","--output",str(out),*map(str,paths[:count])]
                subprocess.run(cmd,check=True,capture_output=True)
                with Image.open(out) as im:
                    self.assertEqual(im.size,(1000,1000))
                    for i,(a,b,c,d) in enumerate(LAYOUTS[str(count)]["tiles"],1):
                        self.assertEqual(im.getpixel((round((a+c)*500),round((b+d)*500))),colors[i])
                digest=hashlib.sha256(out.read_bytes()).hexdigest()
                self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
                self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(),digest)
            for count in (5,6,7):
                outputs=[]
                plans=[]
                for i,seed in enumerate((123,123,987)):
                    out=root/f"seeded-{count}-{i}.png"
                    plan=root/f"plan-{count}-{i}.json"
                    cmd=[sys.executable,str(SCRIPT),"--size","1000","--seed",str(seed),
                         "--layout-out",str(plan),"--output",str(out),*map(str,paths[:count])]
                    result=subprocess.run(cmd,check=True,capture_output=True,text=True)
                    self.assertIn(f"Layout seed: {seed}",result.stderr)
                    layout=json.loads(plan.read_text())
                    self.assertEqual(layout,generate_layout(count,seed))
                    with Image.open(out) as im:
                        self.assertEqual(im.size,(1000,1000))
                        self.assertEqual(im.getpixel((500,200)),colors[0])
                        for k,(a,b,c,d) in enumerate(layout["tiles"],1):
                            self.assertEqual(im.getpixel((round((a+c)*500),round((b+d)*500))),colors[k])
                    outputs.append(hashlib.sha256(out.read_bytes()).hexdigest())
                    plans.append(layout)
                self.assertEqual(outputs[0],outputs[1])
                self.assertNotEqual(outputs[0],outputs[2])
                self.assertEqual(plans[0],plans[1])
                self.assertNotEqual(plans[0],plans[2])
            self.assertEqual({p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},hashes)
            bad_plan=root/"bad-plan.png"
            failure=subprocess.run([sys.executable,str(SCRIPT),"--output",str(bad_plan),
                                    "--layout-out",str(paths[0]),*map(str,paths[:5])],capture_output=True)
            self.assertNotEqual(failure.returncode,0)
            self.assertFalse(bad_plan.exists())
            self.assertEqual({p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},hashes)
            bad=root/"bad.png"
            failure=subprocess.run([sys.executable,str(SCRIPT),"--output",str(bad),*map(str,paths[:4])],capture_output=True)
            self.assertNotEqual(failure.returncode,0)
            self.assertFalse(bad.exists())

if __name__=="__main__": unittest.main()
