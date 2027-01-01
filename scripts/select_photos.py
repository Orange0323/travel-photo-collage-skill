"""Select original-photo *references* from an explicitly supplied manifest.

This is a metadata ranking helper, not a gallery connector, face recognizer,
or authorization system. It never reads photographs or contacts a network.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

ROLES = {"hero", "landscape", "portrait", "detail", "activity",
         "landmark", "group", "action", "other"}
SCENIC = {"hero", "landscape", "landmark"}


def validate(manifest):
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("Expected manifest schema_version 1")
    source = manifest.get("source")
    if source not in {"uploads", "album"}:
        raise ValueError("Source must be uploads or album")
    if source == "album":
        permission = manifest.get("authorization")
        if (not isinstance(permission, dict) or permission.get("granted") is not True
                or not isinstance(permission.get("scope"), str)
                or not permission["scope"].strip()):
            raise ValueError("Album manifest requires host-confirmed authorized scope")
        if not isinstance(manifest.get("topic"), str) or not manifest["topic"].strip():
            raise ValueError("Album manifest requires a specified topic/location/event")
    photos = manifest.get("photos")
    if not isinstance(photos, list):
        raise ValueError("photos must be a list")
    if not photos:
        raise ValueError("No candidates: ask for uploads or an explicitly authorized album")
    seen = set()
    for p in photos:
        if not isinstance(p, dict):
            raise ValueError("Invalid photo")
        ref = p.get("asset_id")
        if not isinstance(ref, str) or not ref.strip() or ref in seen:
            raise ValueError("Missing or duplicate asset_id")
        seen.add(ref)
        if p.get("role") not in ROLES:
            raise ValueError("Unknown role; use other if unconfirmed")
        if not all(type(p.get(d)) is int and p[d] > 0 for d in ("width", "height")):
            raise ValueError("width and height must be positive integers")
        q = p.get("quality")
        if not isinstance(q, (int, float)) or isinstance(q, bool) or not 0 <= q <= 1:
            raise ValueError("Host-assessed quality must be in [0,1]")
        for key in ("favorite", "theme_match", "contains_person", "person_confirmed",
                    "person_is_subject", "authorized"):
            if key in p and type(p[key]) is not bool:
                raise ValueError(f"{key} must be boolean when present")
        if source == "album" and not all(key in p for key in ("contains_person", "person_confirmed")):
            raise ValueError("Album candidate requires explicit person metadata; inspect or omit unknown candidates")
        if p.get("person_confirmed") and not p.get("contains_person"):
            raise ValueError("Confirmed person requires contains_person")
        if p.get("person_is_subject") and not p.get("contains_person"):
            raise ValueError("Person as subject requires contains_person")
        for key in ("duplicate_group", "burst_group", "story_group", "content_sha256"):
            if key in p and (not isinstance(p[key], str) or not p[key].strip()):
                raise ValueError(f"{key} must be a nonempty string when present")
    count = manifest.get("count")
    if count is not None and (type(count) is not int or count not in (5, 6, 7)):
        raise ValueError("count must be 5, 6, or 7")
    min_quality = manifest.get("min_quality", 0.45)
    if (not isinstance(min_quality, (int, float)) or isinstance(min_quality, bool)
            or not 0 <= min_quality <= 1):
        raise ValueError("min_quality must be in [0,1]")
    return source, photos, count, min_quality


def repeated(p, chosen):
    for key in ("duplicate_group", "burst_group", "content_sha256"):
        if key in p and any(p[key] == c.get(key) for c in chosen):
            return True
    return False


def portrait(p):
    # A host/user-confirmed person as the subject, not an inferred identity.
    return (p.get("contains_person") is True and p.get("person_confirmed") is True
            and p.get("person_is_subject", True) is True)


def landscape(p):
    return p["role"] in SCENIC and not p.get("person_is_subject", p.get("contains_person", False))


def hero_rank(p):
    return (int(landscape(p) and p["width"] >= 1.2 * p["height"]), int(landscape(p)),
            int(p["role"] == "hero"), int(p.get("favorite", False)), p["quality"],
            p["width"] / p["height"])


def best(photos, key):
    # Stable tie-breaking makes a fixed manifest deterministic.
    return max(sorted(photos, key=lambda p: p["asset_id"]), key=key)


def describe(p, reason):
    # Do not emit paths, URLs, captured_at, raw metadata, credentials or identity.
    return {"asset_id": p["asset_id"], "role": p["role"],
            "favorite": bool(p.get("favorite")), "confirmed_person": portrait(p),
            "reason": reason}


def select(manifest):
    source, photos, requested, min_quality = validate(manifest)
    warnings = []
    excluded = Counter()
    if source == "uploads":
        # Explicitly supplied 5-7 images are the user's selected set.
        # Choose a hero but preserve every supplied image, even an apparent
        # duplicate. Report concerns rather than silently replacing uploads.
        if not 5 <= len(photos) <= 7 or (requested is not None and requested != len(photos)):
            return {"status": "needs_confirmation", "selected": [],
                    "warnings": ["Supply or confirm a set of 5-7 uploaded photos. "
                                 "No gallery access or silent replacement is attempted."]}
        if any(p.get("authorized") is False for p in photos):
            raise ValueError("An upload is marked unauthorized")
        hero = best(photos, hero_rank)
        if not landscape(hero):
            warnings.append("No confirmed scenic hero; inspect and confirm the cover.")
        if any(repeated(p, photos[:i]) for i, p in enumerate(photos)):
            warnings.append("Uploaded set contains apparent repeats; preserve unless "
                            "the user confirms a replacement.")
        if not any(portrait(p) for p in photos):
            warnings.append("No reliably confirmed person; do not infer identity.")
        elif sum(map(portrait, photos)) == 1:
            warnings.append("Only one reliably confirmed person photo.")
        return {"status": "ready", "selected": [describe(hero, "Best supplied cover")] +
                [describe(p, "User supplied; retained") for p in photos if p is not hero],
                "warnings": warnings, "requires_visual_review": True}

    candidates = []
    for p in photos:
        if p.get("authorized") is False:
            excluded["unauthorized"] += 1
        elif p.get("theme_match") is not True:
            excluded["topic_not_confirmed"] += 1
        elif p["quality"] < min_quality:
            excluded["quality_below_threshold"] += 1
        elif (p.get("contains_person", False)
                and p.get("person_is_subject", True)
                and not p.get("person_confirmed", False)):
            excluded["unconfirmed_person_subject"] += 1
        elif p["role"] in {"portrait", "group"} and not portrait(p):
            excluded["unconfirmed_person_subject"] += 1
        else:
            candidates.append(p)
    if not candidates:
        return {"status": "insufficient_candidates", "selected": [], "warnings":
                ["No eligible candidates in the approved topic; do not broaden scope automatically."],
                "excluded_counts": dict(excluded)}
    goal = requested or min(6, len(candidates))
    hero = best(candidates, hero_rank)
    chosen = [hero]
    reasons = ["Wide scenic cover" if landscape(hero) and hero["width"] >= 1.2 * hero["height"]
               else "Best available cover; inspect crop"]
    if not (landscape(hero) and hero["width"] >= 1.2 * hero["height"]):
        warnings.append("No eligible wide scenic cover; confirm the fallback crop.")

    def available():
        selected_ids = {p["asset_id"] for p in chosen}
        return [p for p in candidates if p["asset_id"] not in selected_ids
                and not repeated(p, chosen)]

    def adds_people_variety(p):
        return all(p["role"] != q["role"] or
                   (p.get("story_group") and q.get("story_group")
                    and p["story_group"] != q["story_group"])
                   for q in chosen if portrait(q))

    # Aim for two different confirmed people compositions when possible.
    # Do not repeat near-identical portraits just to satisfy a quota.
    while len(chosen) < goal and sum(map(portrait, chosen)) < 2:
        eligible = [p for p in available() if portrait(p) and adds_people_variety(p)]
        if not eligible:
            break
        p = best(eligible, lambda p: (int(p.get("favorite", False)), p["quality"]))
        chosen.append(p)
        reasons.append("Confirmed person; adds human story and variety")
    while len(chosen) < goal:
        # The role and story penalty permits a non-favorite to add missing
        # variety, but otherwise keeps good favorites ahead.
        people_count = sum(map(portrait, chosen))
        used_roles = {p["role"] for p in chosen}
        used_stories = {p["story_group"] for p in chosen if "story_group" in p}
        eligible = [p for p in available() if not portrait(p) or (people_count < 2 and adds_people_variety(p))]
        if not eligible:
            break

        def value(p):
            new_role = p["role"] not in used_roles
            different_story = "story_group" in p and p["story_group"] not in used_stories
            return (0.36 * int(p.get("favorite", False)) + p["quality"] * .35 +
                    .30 * int(new_role) + .15 * int(different_story),
                    int(p.get("favorite", False)), p["quality"])

        p = best(eligible, value)
        chosen.append(p)
        if p["role"] not in used_roles or ("story_group" in p and p["story_group"] not in used_stories):
            reasons.append("Adds a different scene or story detail"
                           + ("; favorite" if p.get("favorite") else ""))
        else:
            reasons.append("Relevant high-quality favorite" if p.get("favorite")
                           else "Completes the same-topic story")
    people_count = sum(map(portrait, chosen))
    if people_count == 0:
        warnings.append("No reliably confirmed person in selected candidates; "
                        "do not infer identity or add strangers.")
    elif people_count == 1:
        warnings.append("One confirmed person photo; no suitable diverse second photo selected.")
    if len(chosen) < 5 or (requested is not None and len(chosen) != requested):
        status = "insufficient_candidates"
        warnings.append("Not enough safe distinct candidates for the requested count; "
                        "ask for a revised count or explicit additional scope.")
    else:
        status = "ready"
        if requested is None and len(chosen) < goal:
            warnings.append("Fewer safe photos than preferred; using an eligible 5-photo set.")
    excluded["repeated_against_selected"] = sum(
        repeated(p, chosen) for p in candidates if p["asset_id"] not in {c["asset_id"] for c in chosen})
    return {"status": status, "selected": [describe(p, reason) for p, reason in zip(chosen, reasons)],
            "warnings": warnings, "excluded_counts": dict(excluded),
            "requires_visual_review": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", required=True)
    p.add_argument("--output", required=True)
    args = p.parse_args()
    inp = Path(args.manifest)
    out = Path(args.output)
    if inp.resolve() == out.resolve() or out.exists():
        p.error("Output must be a new separate file")
    try:
        result = select(json.loads(inp.read_text(encoding="utf-8")))
    except (ValueError, OSError) as e:
        p.error(str(e))
    with out.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(out)
    return 0 if result["status"] == "ready" else 2


if __name__ == "__main__":
    raise SystemExit(main())
