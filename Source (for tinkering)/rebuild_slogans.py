"""Rebuild every preset that cycles through the approved slogans, after the NUMBER of lines in SLOGANS.txt changed.

    python3 rebuild_slogans.py

Builds the whole pack into a scratch folder, then copies into the presets folder each preset that uses
bc_slogans.png and came out different. (Changing only the wording needs no rebuild: run make_words.swift,
which redraws bc_slogans.png, and the presets pick it up.)"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build_presets import OUT, NOT_IN_SET, PREFIX, slogan_count  # noqa: E402

BUILDERS = sorted(glob.glob(os.path.join(HERE, "build_presets*.py")))

with tempfile.TemporaryDirectory() as tmp:
    for b in BUILDERS:
        subprocess.run([sys.executable, b], cwd=HERE, env=dict(os.environ, BOG_OUT=tmp), check=True, stdout=subprocess.DEVNULL)
    changed = []
    for f in sorted(glob.glob(os.path.join(tmp, "*.milk"))):
        name = os.path.basename(f)[len(PREFIX):-len(".milk")]
        if name in NOT_IN_SET or "sampler_fw_bc_slogans" not in open(f).read():
            continue
        dest = os.path.join(OUT, os.path.basename(f))
        if not os.path.exists(dest) or open(dest, "rb").read() != open(f, "rb").read():
            shutil.copyfile(f, dest)
            changed.append(name)
print("%d approved slogans; rebuilt: %s" % (slogan_count(), ", ".join(changed) or "nothing needed it"))
