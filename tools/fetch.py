"""从项目的公开 GitHub Releases 下载并还原原件。Python >=3.11。"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/Daoge622/sion-puppet-animation/releases/download"
CHUNK = 1024 * 1024

def read_json(path):
    return json.loads(path.read_bytes())

def fingerprint(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def ok(p, item):
    return p.is_file() and p.stat().st_size == item["size"] and fingerprint(p) == item["sha256"]

def link(tag, name):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+', name) or name in ('.', '..'):
        raise ValueError("文件名不合法")
    return f"{URL}/{tag}/{name}"

def transfer(tag, item, target):
    if ok(target, item):
        return
    if target.exists():
        raise FileExistsError(f"同名文件校验不一致，保留原件 {target}")
    tmp = target.with_name(target.name + ".partial")
    for attempt in range(5):
        try:
            start = tmp.stat().st_size if tmp.exists() else 0
            if start == item["size"] and ok(tmp, item):
                tmp.replace(target)
                return
            if start >= item["size"]:
                start = 0
            req = Request(link(tag, item["name"]))
            if start:
                req.add_header("Range", f"bytes={start}-")
            with urlopen(req, timeout=120) as r:
                mode = "ab" if start and r.status == 206 else "wb"
                if r.status == 206 and not r.headers.get('Content-Range','').startswith(f"bytes {start}-"):
                    raise IOError("断点位置不一致")
                with tmp.open(mode) as f:
                    while block := r.read(CHUNK):
                        f.write(block)
            if not ok(tmp, item):
                raise IOError("下载长度或 SHA-256 不一致")
            tmp.replace(target)
            return
        except Exception as exc:
            if attempt == 4 or (isinstance(exc, HTTPError) and exc.code == 404):
                raise
            print("重试", item["name"], type(exc).__name__, flush=True)
            time.sleep(2**attempt)

def describe(tag, name):
    for catalog in ("masters-v1.json", "archives-v1.json"):
        file = ROOT/"catalog"/catalog
        if file.exists():
            for item in read_json(file):
                if item["tag"] == tag and item["name"] == name:
                    return item
    with urlopen(link(tag, name+".json"), timeout=50) as r:
        data = json.loads(r.read(1024*1024))
    if data["name"] != name or data["tag"] != tag:
        raise ValueError("清单与请求不一致")
    return data

def materialize(tag, item, dest, keep=False):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if ok(dest, item):
        print("已校验", dest)
        return
    if dest.exists():
        raise FileExistsError(f"已有不同文件，已保留 {dest}")
    if item.get('encoding','copy') == 'copy':
        transfer(tag, item, dest)
    else:
        decoder = None
        if item["encoding"] == "zstd":
            try:
                import zstandard
            except ImportError:
                raise RuntimeError('请先运行 python -m pip install zstandard') from None
            decoder = zstandard.ZstdDecompressor().decompressobj()
        elif item['encoding'] != 'concat':
            raise ValueError('未知分卷格式')
        cache = dest.parent/(dest.name + ".parts")
        cache.mkdir(exist_ok=True)
        paths = []
        for i, part in enumerate(item["parts"], 1):
            expected = item['name'] + ('.zst' if decoder else '') + f'.{i:03d}'
            if part["name"] != expected:
                raise ValueError("分卷编号错误")
            path = cache/expected
            print(f"{i}/{len(item['parts'])}", expected, flush=True)
            transfer(tag, part, path)
            paths.append(path)
        tmp = dest.with_name(dest.name + ".assembling")
        with tmp.open("wb") as sink:
            for path in paths:
                with path.open("rb") as f:
                    while block := f.read(CHUNK):
                        sink.write(decoder.decompress(block) if decoder else block)
        if (decoder and not decoder.eof) or not ok(tmp, item):
            raise IOError(f"还原后校验未通过，已保留分卷 {cache}")
        tmp.replace(dest)
        if not keep:
            for path in paths:
                path.unlink()
            if not any(cache.iterdir()):
                cache.rmdir()
    print("SHA-256 通过", dest, flush=True)

def entries(kind, shot):
    if kind in ("preview52","preview32","history"):
        name = {"history":"Sion_Production_History.zip","preview52":"Sion_Preview_52.zip","preview32":"Sion_Preview_32.zip"}[kind]
        yield "workshop-v1", name, None
    elif kind == "packages":
        for row in read_json(ROOT/"catalog"/"workshop-base.json"):
            yield row["tag"],row["path"],row
    elif shot.lower() == "reed":
        name = "Reed_"+{"hd":"HD","4k":"4K"}.get(kind,kind)+(".mov" if kind in ("hd","4k") else ".webm")
        row = next((r for r in read_json(ROOT/"catalog"/"workshop-base.json") if r["name"] == name),None)
        yield "workshop-v1","prototypes/"+name,row
    else:
        numbers = {f'{int(n):02d}' for n in shot.split(",")} if shot != "all" else {f'{i:02d}' for i in range(1,53)}
        if any(not 1 <= int(n) <= 52 for n in numbers):
            raise ValueError("镜头范围为 01 至 52")
        films = {r["path"]:r for r in read_json(ROOT/"catalog"/"films-v1.json")}
        with (ROOT/"文件清单.csv").open(encoding="utf-8-sig",newline="") as f:
            for row in csv.DictReader(f):
                if row["编号"] in numbers and row["版本"].lower() == kind:
                    path = row["相对路径"].replace("\\","/")
                    if kind in ("watch","mesh"):
                        yield "films-v1",path,films[path]
                    else:
                        yield f"masters-{kind}-v1",path,None

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kind",choices=["watch","mesh","hd","4k","preview52","preview32","packages","history"])
    ap.add_argument("shot",nargs="?",default="01",help="01 至 52，可用逗号分隔，或 all、Reed")
    ap.add_argument("--out",type=Path,default=ROOT/"downloads")
    ap.add_argument("--keep-parts",action="store_true")
    args = ap.parse_args()
    errors = 0
    jobs = list(entries(args.kind,args.shot))
    if not jobs:
        ap.error("没有匹配的项目")
    for tag, rel, item in jobs:
        try:
            dest = (args.out/rel).resolve()
            if not dest.is_relative_to(args.out.resolve()):
                raise ValueError("目标目录越界")
            item = item or describe(tag, dest.name)
            if item["name"] != dest.name:
                raise ValueError("文件名不一致")
            materialize(tag, item, dest, args.keep_parts)
        except HTTPError as e:
            print(rel, "未发布或链接不可用" if e.code == 404 else f"HTTP {e.code}", file=sys.stderr)
            errors += 1
        except Exception as e:
            print(rel, type(e).__name__, str(e), file=sys.stderr)
            errors += 1
    return int(errors > 0)

if __name__ == "__main__":
    sys.exit(main())
