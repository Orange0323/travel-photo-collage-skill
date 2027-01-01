import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "select_photos.py"
# Import by explicit path so the script is tested directly.
from importlib.util import spec_from_file_location, module_from_spec
spec = spec_from_file_location("travel_selector", SCRIPT)
mod = module_from_spec(spec)
spec.loader.exec_module(mod)
select = mod.select


def candidate(ref, role="landscape", favorite=False, **kw):
    p = dict(asset_id=ref, width=1600, height=900, favorite=favorite, role=role,
             theme_match=True, quality=.85, contains_person=False, person_confirmed=False)
    p.update(kw)
    return p


def album(photos, **kw):
    m = dict(schema_version=1, source="album", topic="synthetic trip",
             authorization={"granted": True, "scope": "synthetic album"}, photos=photos)
    m.update(kw)
    return m


class TestSelector(unittest.TestCase):
    def test_album_variety_and_auth(self):
        photos = [
            candidate("demo-hero", "hero", False, story_group="scene"),
            candidate("demo-narrow", "hero", True, width=500, height=900),
            candidate("demo-p1", "portrait", True, contains_person=True,
                      person_confirmed=True, story_group="a", duplicate_group="same"),
            candidate("demo-repeat", "portrait", True, contains_person=True,
                      person_confirmed=True, story_group="a", duplicate_group="same", quality=.5),
            candidate("demo-p2", "activity", False, contains_person=True,
                      person_confirmed=True, story_group="b"),
            candidate("demo-fav", "detail", True, story_group="c", burst_group="b1"),
            candidate("demo-burst", "detail", True, story_group="c", burst_group="b1", quality=.5),
            candidate("demo-landmark", "landmark", False, story_group="d"),
            candidate("demo-other", "other", True, story_group="e"),
            candidate("demo-stranger", "portrait", True, contains_person=True),
            candidate("demo-incidental", "landscape", False, contains_person=True, person_is_subject=False),
            candidate("demo-foreign", "landscape", True, theme_match=False),
            candidate("demo-denied", "landscape", True, authorized=False),
            candidate("demo-weak", "landscape", True, quality=.1),
        ]
        for count in (5, 6, 7):
            data = album(photos, count=count)
            result = select(data)
            self.assertEqual(result["status"], "ready")
            ids = [p["asset_id"] for p in result["selected"]]
            self.assertEqual(ids[0], "demo-hero")
            self.assertEqual(len(ids), count)
            self.assertIn("demo-p1", ids)
            self.assertIn("demo-p2", ids)
            self.assertNotIn("demo-repeat", ids)
            self.assertNotIn("demo-burst", ids)
            self.assertFalse(set(ids) & {"demo-stranger","demo-foreign","demo-denied","demo-weak"})
            self.assertTrue(any(p["favorite"] for p in result["selected"]))
            self.assertEqual(sum(p["confirmed_person"] for p in result["selected"]), 2)
            self.assertEqual(result, select(data))
            self.assertEqual(result["excluded_counts"]["unconfirmed_person_subject"], 1)

    def test_core_theme_cover_wins_over_favorite_and_beauty(self):
        photos = [
            candidate("theme-snow", "landscape", quality=.65, theme_score=.96, story_relevant=True),
            candidate("beautiful-generic", "hero", True, quality=.99, theme_score=.20, story_relevant=True),
            candidate("unrelated-scenery", "hero", True, quality=1, theme_score=1, theme_match=False),
            candidate("incidental-object", "detail", True, quality=1, theme_score=.8, story_relevant=False),
            candidate("snow-other-angle", "landscape", theme_score=.8, story_relevant=True, story_group="snow"),
            candidate("road", "activity", story_relevant=True, theme_score=.5, story_group="road"),
            candidate("scenic-landmark", "landmark", True, story_relevant=True, theme_score=.6),
            candidate("selfie", "portrait", True, contains_person=True, person_confirmed=True,
                      theme_score=.5, story_relevant=True, story_group="person"),
        ]
        result = select(album(photos, count=6, topic="fictional snowy forest"))
        self.assertEqual(result["status"], "ready")
        ids = [x["asset_id"] for x in result["selected"]]
        self.assertEqual(ids[0], "theme-snow")
        self.assertIn("selfie", ids)
        self.assertIn("snow-other-angle", ids)
        self.assertIn("road", ids)
        self.assertNotIn("incidental-object", ids)
        self.assertNotIn("unrelated-scenery", ids)
        self.assertEqual(result["excluded_counts"]["no_story_value"], 1)

    def test_missing_theme_evidence_warns_and_uploads_not_discarded(self):
        photos = [candidate(f"synthetic-{i}") for i in range(5)]
        a = select(album(photos))
        self.assertTrue(any("provisional" in w for w in a["warnings"]))
        self.assertNotIn("Highest host-assessed", a["selected"][0]["reason"])
        photos[0]["theme_score"] = .8
        photos[0]["quality"] = .6
        photos[1]["favorite"] = True
        photos[1]["story_relevant"] = False
        r = select(dict(schema_version=1, source="uploads", photos=photos))
        self.assertEqual(r["selected"][0]["asset_id"], "synthetic-0")
        self.assertEqual(len(r["selected"]), 5)
        self.assertTrue(any("retain them" in w for w in r["warnings"]))
        self.assertTrue(any("no assessed theme score" in w for w in r["warnings"]))

    def test_specified_subject_requires_explicit_attestation(self):
        data = [
            candidate("hero", "landscape", theme_score=.9),
            candidate("known-target", "portrait", True, contains_person=True,
                      person_confirmed=True, subject_confirmed=True, story_group="a"),
            candidate("known-other", "portrait", True, contains_person=True,
                      person_confirmed=True, subject_confirmed=False, story_group="b"),
            candidate("unknown-lookalike", "activity", True, contains_person=True,
                      person_confirmed=True, story_group="c"),
            candidate("background-pedestrian", "landscape", True, contains_person=True,
                      person_is_subject=False, person_confirmed=False),
            candidate("road", "activity", True),
            candidate("tree", "detail", True),
            candidate("building", "landmark", True),
            candidate("lake", "landscape", False),
        ]
        result = select(album(data, subject_mode="specified", count=6))
        self.assertEqual(result["status"], "ready")
        ids = [p["asset_id"] for p in result["selected"]]
        self.assertIn("known-target", ids)
        self.assertNotIn("known-other", ids)
        self.assertNotIn("unknown-lookalike", ids)
        self.assertEqual(result["excluded_counts"]["specified_subject_unconfirmed"], 2)
        self.assertEqual(sum(p["confirmed_subject"] for p in result["selected"]),1)
        # Without target pictures, choose only scenery/background, not a stand-in.
        safe = [x for x in data if x["asset_id"] != "known-target"]
        r = select(album(safe, subject_mode="specified", count=6))
        self.assertEqual(r["status"], "needs_confirmation")
        refs = [p["asset_id"] for p in r["selected"]]
        self.assertIn("background-pedestrian",refs)
        self.assertFalse(any(p["confirmed_person"] for p in r["selected"]))
        self.assertTrue(any("No reliably confirmed specified subject" in w for w in r["warnings"]))
        self.assertEqual(select(album(safe, subject_mode="specified", landscape_only=True, count=6))["status"], "ready")

    def test_wide_environmental_hero_beats_detail(self):
        data = [
            candidate("specific-wide", "landscape", theme_score=.7, environmental_view=True),
            candidate("beautiful-detail", "detail", theme_score=1, environmental_view=False, favorite=True),
            candidate("landmark-closeup", "landmark", theme_score=.99, environmental_view=False),
            candidate("unknown-wide", "landscape", theme_score=.9),
            candidate("person", "portrait", contains_person=True, person_confirmed=True, subject_confirmed=True),
            candidate("detail2", "detail"),
        ]
        r=select(album(data, subject_mode="specified", count=5))
        self.assertEqual(r["status"],"ready")
        self.assertEqual(r["selected"][0]["asset_id"],"specific-wide")
        self.assertEqual(sum(p["confirmed_subject"] for p in r["selected"]),1)
        for photo in data: photo["environmental_view"] = False
        self.assertEqual(select(album(data, subject_mode="specified", count=5))["status"],"needs_confirmation")

    def test_specified_uploads_no_person_is_provisional(self):
        photos=[candidate(str(i)) for i in range(5)]
        m=dict(schema_version=1,source="uploads",photos=photos,subject_mode="specified")
        self.assertEqual(select(m)["status"],"needs_confirmation")
        m["landscape_only"]=True
        self.assertEqual(select(m)["status"],"ready")
        m["landscape_only"]="yes"
        with self.assertRaises(ValueError):
            select(m)

    def test_only_confirmed_single_person_when_requested(self):
        photos = [candidate(str(i)) for i in range(5)] + [
            candidate("solo", "portrait", contains_person=True, person_confirmed=True,
                      subject_confirmed=True, subject_is_single=True),
            candidate("group", "group", True, contains_person=True, person_confirmed=True,
                      subject_confirmed=True, subject_is_single=False),
            candidate("unreviewed-solo", "activity", True, contains_person=True,
                      person_confirmed=True, subject_confirmed=True),
            candidate("background", "landscape", contains_person=True, person_is_subject=False),
        ]
        m=album(photos, subject_mode="specified", single_subject_only=True, count=6)
        r=select(m)
        self.assertEqual(r["status"],"ready")
        ids={p["asset_id"] for p in r["selected"]}
        self.assertIn("solo",ids)
        self.assertFalse(ids & {"group","unreviewed-solo"})
        m["photos"]=[p for p in photos if p["asset_id"]!="solo"]
        self.assertEqual(select(m)["status"],"needs_confirmation")
        m["landscape_only"]=True
        self.assertEqual(select(m)["status"],"ready")
        m["subject_mode"]="general"
        with self.assertRaises(ValueError):select(m)

    def test_subject_restricted_uploads_ask_instead_of_dropping(self):
        photos = [candidate(str(i)) for i in range(4)]
        photos.append(candidate("user-supplied-person","portrait",contains_person=True,
                                person_confirmed=True))
        m=dict(schema_version=1,source="uploads",photos=photos)
        self.assertEqual(select(m)["status"],"ready")
        m["subject_mode"]="specified"
        self.assertEqual(select(m)["status"],"needs_confirmation")
        photos[-1]["subject_confirmed"]=True
        self.assertEqual(select(m)["status"],"ready")
        photos[-1]["person_confirmed"]=False
        with self.assertRaises(ValueError):
            select(m)

    def test_no_authorization_or_topic(self):
        photos = [candidate(str(i)) for i in range(7)]
        for kw in (dict(authorization=None), dict(authorization={"granted":False,"scope":"none"}),
                   dict(authorization={"granted": True}), dict(topic="")):
            with self.assertRaises(ValueError):
                select(album(photos, **kw))

    def test_no_people_and_insufficient(self):
        photos = [candidate(str(i), story_group=str(i)) for i in range(5)]
        result = select(album(photos))
        self.assertEqual(result["status"], "ready")
        self.assertEqual(len(result["selected"]), 5)
        self.assertTrue(any("No reliably" in w for w in result["warnings"]))
        self.assertEqual(select(album(photos, count=6))["status"], "insufficient_candidates")
        self.assertEqual(select(album(photos[:4]))["status"], "insufficient_candidates")
        repeats = [candidate(str(i), duplicate_group="same") for i in range(8)]
        self.assertEqual(select(album(repeats))["status"], "insufficient_candidates")

    def test_uploads_preserved_no_album(self):
        photos = [candidate(str(i), "detail", duplicate_group="repeat") for i in range(4)]
        photos.append(candidate("cover", "hero"))
        result = select(dict(schema_version=1, source="uploads", photos=photos))
        self.assertEqual(result["status"], "ready")
        self.assertEqual([p["asset_id"] for p in result["selected"]], ["cover","0","1","2","3"])
        self.assertTrue(any("repeats" in w for w in result["warnings"]))
        self.assertEqual(select(dict(schema_version=1, source="uploads", photos=photos[:4]))["status"],
                         "needs_confirmation")
        photos[0]["authorized"] = False
        with self.assertRaises(ValueError):
            select(dict(schema_version=1, source="uploads", photos=photos))

    def test_invalid_metadata(self):
        for kw in (dict(quality=1.1),dict(width=0),dict(favorite="yes"),
                   dict(person_confirmed=True),dict(role="nonsense"),dict(theme_score=1.2),dict(story_relevant="yes")):
            with self.assertRaises(ValueError):
                select(album([candidate("x", **kw)]))
        with self.assertRaises(ValueError):
            select(album([candidate("duplicate"),candidate("duplicate")]))

    def test_cli_new_output_only_no_paths(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            photos = [candidate(f"fake-{i}",path="placeholder/source.jpg") for i in range(6)]
            manifest, out = root / "manifest.json", root / "plan.json"
            manifest.write_text(json.dumps(album(photos)), encoding="utf-8")
            cmd = [sys.executable, str(SCRIPT), "--manifest",str(manifest),"--output",str(out)]
            subprocess.run(cmd,check=True,capture_output=True)
            self.assertTrue(out.is_file())
            text = out.read_text(encoding="utf-8")
            self.assertNotIn("placeholder/source.jpg",text)
            self.assertNotIn("synthetic album",text)
            self.assertEqual(json.loads(text)["status"],"ready")
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(text,out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
