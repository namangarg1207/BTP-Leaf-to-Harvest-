"""Duplicate and label-conflict audit (Section 5.2, Table 11) + duplicate-aware PlantVillage split.

Outputs (data/interim, data/processed):
  hashes_plantvillage.csv, hashes_plantdoc.csv   cached dHashes
  plantdoc_pairs.csv                              every near-duplicate pair with its kind
  plantvillage_split.csv                          path, class, group, split (70/10/20, by group)
  audit_summary.json                              the counts of Table 11
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm

from btp import config as C
from btp.class_map import PLANTDOC_TO_PV
from btp.dhash import IMG_EXT, dhash, group_ids, near_duplicate_pairs, stratified_group_split


def list_images(root: Path):
    return sorted(p for p in root.rglob("*") if p.suffix.lower() in IMG_EXT)


def hashed(paths, cache: Path) -> pd.DataFrame:
    done = pd.read_csv(cache).set_index("path")["hash"].to_dict() if cache.exists() else {}
    for p in tqdm(paths, desc=f"hash {cache.stem}"):
        if str(p) not in done:
            done[str(p)] = str(dhash(p))                # stored as text: uint64 does not fit int64
    df = pd.DataFrame({"path": list(done), "hash": list(done.values())})
    df.to_csv(cache, index=False)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plantvillage", default=C.RAW / "PlantVillage-Dataset/raw/color")
    ap.add_argument("--plantdoc", default=C.RAW / "PlantDoc-Dataset")
    a = ap.parse_args()
    C.INTERIM.mkdir(parents=True, exist_ok=True)
    C.PROCESSED.mkdir(parents=True, exist_ok=True)
    summary = {}

    # ---- PlantVillage: near-duplicates within a class, then duplicate-aware split
    pv = hashed(list_images(Path(a.plantvillage)), C.INTERIM / "hashes_plantvillage.csv")
    pv["cls"] = pv.path.map(lambda p: Path(p).parent.name)
    pv["h"] = pv.hash.astype("uint64")
    pv["group"] = -1
    n_dup, offset = 0, 0
    for c, idx in pv.groupby("cls").groups.items():
        sub = pv.loc[idx]
        pairs = near_duplicate_pairs(sub.h.values)
        n_dup += len({i for pr in pairs for i in pr})
        pv.loc[idx, "group"] = group_ids(len(sub), pairs) + offset
        offset += len(sub)
    pv["split"] = stratified_group_split(pv.cls.values, pv.group.values)
    pv[["path", "cls", "group", "split"]].to_csv(C.PROCESSED / "plantvillage_split.csv", index=False)
    summary["plantvillage_photos"] = len(pv)
    summary["plantvillage_photos_with_near_duplicate_same_class"] = n_dup      # report: 230

    # ---- PlantDoc: 27 matched classes, pairs within class / across classes / across train-test
    rows = []
    for split in ("train", "test"):
        for cls in PLANTDOC_TO_PV:
            for p in list_images(Path(a.plantdoc) / split / cls):
                rows.append((str(p), cls, split))
    pdoc = pd.DataFrame(rows, columns=["path", "cls", "orig_split"])
    pdoc = hashed([Path(p) for p in pdoc.path], C.INTERIM / "hashes_plantdoc.csv").merge(pdoc, on="path")
    pairs = near_duplicate_pairs(pdoc.hash.astype("uint64").values)
    recs = []
    for i, j in pairs:
        ci, cj = pdoc.cls.iloc[i], pdoc.cls.iloc[j]
        kind = "within_class" if ci == cj else "conflicting_labels"
        leak = ci == cj and pdoc.orig_split.iloc[i] != pdoc.orig_split.iloc[j]
        recs.append((pdoc.path.iloc[i], pdoc.path.iloc[j], ci, cj, kind, leak))
    pr = pd.DataFrame(recs, columns=["a", "b", "class_a", "class_b", "kind", "crosses_official_split"])
    pr.to_csv(C.INTERIM / "plantdoc_pairs.csv", index=False)
    summary.update({
        "plantdoc_photos_27_classes": len(pdoc),                                   # report: 2,570
        "plantdoc_train": int((pdoc.orig_split == "train").sum()),                  # 2,334
        "plantdoc_test": int((pdoc.orig_split == "test").sum()),                    # 236
        "plantdoc_pairs_within_class": int((pr.kind == "within_class").sum()),      # 38
        "plantdoc_pairs_conflicting_labels": int((pr.kind == "conflicting_labels").sum()),   # 35
        "plantdoc_pairs_across_official_split": int(pr.crosses_official_split.sum()),        # 15
    })
    (C.PROCESSED / "audit_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
