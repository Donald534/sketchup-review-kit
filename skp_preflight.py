#!/usr/bin/env python3
"""Read an SKP in a local process and export a GLB preview and a read-only preflight report."""
import argparse, hashlib, json, math, os, shutil, struct, tempfile, time
from pathlib import Path

def sha(path):
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()

def inspect_glb(path):
    with path.open("rb") as f:
        magic, version, size, chunk_size, kind = struct.unpack("<4sIII4s", f.read(20))
        if magic != b"glTF" or version != 2 or size != path.stat().st_size or kind != b"JSON" or chunk_size > size - 20:
            raise ValueError("invalid GLB header")
        g = json.loads(f.read(chunk_size))
    accessors = g.get("accessors", [])
    slots = 0
    bounds = []
    for mesh in g.get("meshes", []):
        for p in mesh.get("primitives", []):
            if "POSITION" not in p.get("attributes", {}):
                continue
            accessor = accessors[p["attributes"]["POSITION"]]
            if accessor.get("count", 0) <= 0:
                continue
            vals = accessor.get("min", []) + accessor.get("max", [])
            if vals and not all(math.isfinite(v) for v in vals):
                raise ValueError("non-finite position bounds in GLB")
            bounds.extend(vals)
            slots += 1
    if not slots:
        raise ValueError("no position geometry exported")
    return {"mesh_count": len(g.get("meshes", [])), "position_primitives": slots,
            "position_bounds_present": bool(bounds), "bytes": size, "sha256": sha(path)}

def run(src, dest):
    from openskp import SkpFile
    from openskp.export import glb
    from importlib.metadata import version
    tick = time.perf_counter
    t = tick()
    if src.suffix.lower() != ".skp" or not src.is_file():
        raise ValueError("requires one existing .skp")
    if dest.exists():
        raise FileExistsError("choose a new output directory")
    original = sha(src)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".quick-", dir=dest.parent) as scratch:
        work = Path(scratch) / "result"
        work.mkdir()
        copy = Path(scratch) / "input.skp"
        shutil.copyfile(src, copy)
        if sha(copy) != original:
            raise ValueError("source changed before copying finished")
        t1 = tick()
        f = SkpFile.open(str(copy))
        m = f.parse()
        t2 = tick()
        review = work / "review.glb"
        glb.export(f, str(review))
        t3 = tick()
        geometry = inspect_glb(review)
        if sha(src) != original or sha(copy) != original:
            raise ValueError("input bytes changed during the check")
        t4 = tick()
        report = {
            "input": {"name": src.name, "bytes": src.stat().st_size, "sha256": original},
            "parser": {"name": "OpenSKP", "version": version("openskp"), "skp_version": str(m.version),
                       "definition_count": len(m.definitions), "material_count": len(m.materials)},
            "geometry_preview": geometry,
            "elapsed_s": {k: round(v, 3) for k,v in {
                "copy_and_hash": t1-t, "parse": t2-t1, "export": t3-t2,
                "verify": t4-t3, "total": t4-t}.items()},
            "checks": {"input_unchanged": True, "skp_parse": "passed",
                "geometry_export": "passed", "local_connections": "not_checked",
                "sketchup_native_reopen": "not_checked", "fixed_view_screenshots": "not_checked"},
        }
        (work / "check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        if dest.exists():
            raise FileExistsError("output directory appeared during the run")
        os.rename(work, dest)
    return report

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("skp", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    try:
        print(json.dumps(run(a.skp.resolve(), a.out.absolute()), ensure_ascii=False, indent=2))
    except Exception as exc:
        p.exit(1, f"Preflight failed: {exc}\n")
