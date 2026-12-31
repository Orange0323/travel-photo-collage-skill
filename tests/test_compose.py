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

class TestTravelCollage(unittest.TestCase):
    def test_slot_geometry(self):
        for n in (5, 6, 7):
            tiles = LAYOUTS[str(n)]["tiles"]
            self.assertEqual(len(tiles), n - 1)
            for i, (x1, y1, x2, y2) in enumerate(tiles):
                self.assertTrue(0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1)
                for a,b,c,d in tiles[i+1:]:
                    self.assertFalse(max(a,x1)<min(c,x2) and max(b,y1)<min(d,y2))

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
                cmd=[sys.executable,str(SCRIPT),"--size","1000","--output",str(out),*map(str,paths[:count])]
                subprocess.run(cmd,check=True,capture_output=True)
                with Image.open(out) as im:
                    self.assertEqual(im.size,(1000,1000))
                    for i,(a,b,c,d) in enumerate(LAYOUTS[str(count)]["tiles"],1):
                        self.assertEqual(im.getpixel((round((a+c)*500),round((b+d)*500))),colors[i])
                digest=hashlib.sha256(out.read_bytes()).hexdigest()
                self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
                self.assertEqual(hashlib.sha256(out.read_bytes()).hexdigest(),digest)
            self.assertEqual({p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},hashes)
            bad=root/"bad.png"
            failure=subprocess.run([sys.executable,str(SCRIPT),"--output",str(bad),*map(str,paths[:4])],capture_output=True)
            self.assertNotEqual(failure.returncode,0)
            self.assertFalse(bad.exists())

if __name__=="__main__": unittest.main()
