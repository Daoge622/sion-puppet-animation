"""Check reconstructed HD and 4K frame bytes against the delivery digests."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Studio'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shots", nargs="*", type=int, choices=range(1,53))
    args = parser.parse_args()
    from puppet import Scene, initctx
    initctx()
    differences = []
    total = 0
    with TemporaryDirectory() as tmp:
        for k in args.shots or range(1,53):
            scene = Scene(f"{k:02d}",output_root=tmp)
            try:
                for mode in ("HD", "4K"):
                    ref = root/"Review"/scene.name/f"{mode}_digest.json"
                    hashes = json.loads(ref.read_bytes())
                    if set(hashes) != {"0","50","119","460","605"}:
                        raise ValueError(ref)
                    for frame, expected in hashes.items():
                        image = scene.frame(int(frame),scene.dims(mode),False)
                        total += 1
                        if sha256(image).hexdigest() != expected:
                            differences.append((scene.name,mode,frame))
                print(scene.name, "checked", total, "differences", len(differences), flush=True)
            finally:
                scene.release()
    for row in differences:
        print("Mismatch", *row)
    return int(bool(differences))

if __name__ == "__main__":
    sys.exit(main())
