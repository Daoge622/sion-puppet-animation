"""Launch Sion standalone intake and binding templates from a skill directory."""
import subprocess,sys
from pathlib import Path
tool=Path(__file__).resolve().parents[1]/'assets'/'Sion_Next'/'next_batch.py'
sys.exit(subprocess.call([sys.executable,str(tool),*sys.argv[1:]]))
