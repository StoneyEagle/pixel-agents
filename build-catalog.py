import json, os, glob

base = "C:/Projects/pixel-agents/webview-ui/public/assets/furniture"
assets = []

def flatten_members(members, folder, parent_props):
    """Recursively flatten nested group structures into individual assets."""
    for member in members:
        props = {**parent_props}

        # Inherit orientation, state from this level
        if "orientation" in member:
            props["orientation"] = member["orientation"]
        if "state" in member:
            props["state"] = member["state"]
        if "groupId" not in props and parent_props.get("groupId"):
            props["groupId"] = parent_props["groupId"]

        if member.get("type") == "group" and "members" in member:
            # Recurse into sub-groups
            flatten_members(member["members"], folder, props)
        elif member.get("type") == "asset" and "file" in member:
            asset = {
                "id": member["id"],
                "name": member["id"],
                "label": member["id"].replace("_", " ").title(),
                "category": props.get("category", "misc"),
                "file": f"furniture/{folder}/{member['file']}",
                "width": member["width"],
                "height": member["height"],
                "footprintW": member["footprintW"],
                "footprintH": member["footprintH"],
                "isDesk": props.get("isDesk", False),
                "canPlaceOnWalls": props.get("canPlaceOnWalls", False),
                "canPlaceOnSurfaces": props.get("canPlaceOnSurfaces", False),
                "backgroundTiles": props.get("backgroundTiles", 0),
            }
            if "groupId" in props:
                asset["groupId"] = props["groupId"]
            if "orientation" in props:
                asset["orientation"] = props["orientation"]
            if "state" in props:
                asset["state"] = props["state"]
            assets.append(asset)

for manifest_path in sorted(glob.glob(os.path.join(base, "*/manifest.json"))):
    with open(manifest_path) as f:
        manifest = json.load(f)
    folder = os.path.basename(os.path.dirname(manifest_path))

    parent_props = {
        "groupId": manifest.get("id", folder),
        "category": manifest.get("category", "misc"),
        "isDesk": manifest.get("category", "") == "desks",
        "backgroundTiles": manifest.get("backgroundTiles", 0),
        "canPlaceOnWalls": manifest.get("canPlaceOnWalls", False),
        "canPlaceOnSurfaces": manifest.get("canPlaceOnSurfaces", False),
    }

    if manifest.get("type") == "group" and "members" in manifest:
        flatten_members(manifest["members"], folder, parent_props)
    else:
        # Single asset
        pngs = glob.glob(os.path.join(os.path.dirname(manifest_path), "*.png"))
        if not pngs:
            continue
        png_file = os.path.basename(pngs[0])
        asset = {
            "id": manifest.get("id", folder),
            "name": manifest.get("name", folder),
            "label": manifest.get("name", folder).replace("_", " ").title(),
            "category": manifest.get("category", "misc"),
            "file": f"furniture/{folder}/{png_file}",
            "width": manifest.get("width", 16),
            "height": manifest.get("height", 16),
            "footprintW": manifest.get("footprintW", 1),
            "footprintH": manifest.get("footprintH", 1),
            "isDesk": manifest.get("category", "") == "desks",
            "canPlaceOnWalls": manifest.get("canPlaceOnWalls", False),
            "canPlaceOnSurfaces": manifest.get("canPlaceOnSurfaces", False),
            "backgroundTiles": manifest.get("backgroundTiles", 0),
        }
        assets.append(asset)

catalog = {"assets": assets}
out_path = os.path.join(base, "furniture-catalog.json")
with open(out_path, "w") as f:
    json.dump(catalog, f, indent=2)

print(f"Generated catalog: {len(assets)} assets from {len(glob.glob(os.path.join(base, '*/manifest.json')))} manifests")
cats = {}
for a in assets:
    cats[a["category"]] = cats.get(a["category"], 0) + 1
for cat, count in sorted(cats.items()):
    print(f"  {cat}: {count}")
