"""Restore the production archive into an empty or partially restored folder."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

def checksum(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    ap.add_argument("directory",type=Path)
    opt = ap.parse_args()
    root = opt.directory.resolve()
    with zipfile.ZipFile(opt.archive) as archive:
        members = json.loads(archive.read("members.json"))
        print(f"{len(members)} files, {sum(m['size'] for m in members.values()) / 1e9:.2f} GB")
        for i,(name,item) in enumerate(members.items()):
            dest = (root/name).resolve()
            if not dest.is_relative_to(root) or ":" in name:
                raise ValueError(name)
            if dest.exists():
                if checksum(dest) == item["sha256"]:
                    continue
                raise FileExistsError(dest)
            dest.parent.mkdir(parents=True,exist_ok=True)
            tmp = dest.with_name(dest.name+".restoring")
            with archive.open(item["member"]) as inp, tmp.open("xb") as f:
                shutil.copyfileobj(inp,f,1024*1024)
            if tmp.stat().st_size != item["size"] or checksum(tmp) != item["sha256"]:
                raise IOError(name)
            tmp.replace(dest)
            if (i+1)%1000 == 0:
                print(i+1,flush=True)
        print("Verified", len(members))

if __name__ == "__main__":
    main()
