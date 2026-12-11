import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from utils import logger

_BUNDLED_MP4DECRYPT = (
    Path(__file__).resolve().parents[2]
    / 'tools'
    / 'mp4decrypt'
)
_BUNDLED_MP4BOX = (
    Path(__file__).resolve().parents[2]
    / 'tools'
    / 'MP4Box'
)
_BUNDLED_CCE = (
    Path(__file__).resolve().parents[2]
    / 'tools'
    / 'ccextractor'
)
MP4DECRYPT = (
    os.fspath(_BUNDLED_MP4DECRYPT)
    if sys.platform == 'darwin'
    and _BUNDLED_MP4DECRYPT.is_file()
    and os.access(_BUNDLED_MP4DECRYPT, os.X_OK)
    else 'mp4decrypt'
)
MP4BOX = (
    os.fspath(_BUNDLED_MP4BOX)
    if sys.platform == 'darwin'
    and platform.machine() == 'arm64'
    and _BUNDLED_MP4BOX.is_file()
    and os.access(_BUNDLED_MP4BOX, os.X_OK)
    else 'MP4Box'
)
CCEXTRACTOR = (
    os.fspath(_BUNDLED_CCE)
    if sys.platform == 'darwin'
    and platform.machine() == 'arm64'
    and _BUNDLED_CCE.is_file()
    and os.access(_BUNDLED_CCE, os.X_OK)
    else 'ccextractor'
)

if not shutil.which(MP4DECRYPT):
    logger.error("Unable to find 'mp4decrypt' in PATH!", 1)

if not shutil.which(MP4BOX):
    logger.error("Unable to find 'MP4Box' in PATH!", 1)

if not shutil.which(CCEXTRACTOR):
    logger.error("Unable to find 'ccextractor' in PATH!", 1)

def decrypt(input, output, key):
    cmd_args = [MP4DECRYPT, "--key", f"1:{key}", input, output]

    try:
        retCode = subprocess.Popen(
            cmd_args,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT
        ).wait()
    except:
        retCode = 1

    return retCode

def cc(input, output):
    cmd_args = [CCEXTRACTOR, input, '-o', output]

    try:
        retCode = subprocess.Popen(
            cmd_args,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT
        ).wait()
    except:
        retCode = 1
    
    return retCode

def muxhls(input, output):
    cmd_args = [MP4BOX, "-itags", "tool=", "-add", input, "-new", output]

    try:
        retCode = subprocess.Popen(
            cmd_args,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT
        ).wait()
    except:
        retCode = 1
    
    return retCode

def muxmv(video, audio, output, at, cc=None):
    cmd_args = [MP4BOX,
                '-itags', 'tool=',
                '-add', f'{video}#video:name=:lang=und:group=1',
                '-add', f'{audio}#audio:name=:lang={at["language"]}:group=2',
                '-new', output]
    if cc:
        cmd_args[7:7] = ['-add', f'{cc}:name=:lang=eng:group=3']
    
    try:
        retCode = subprocess.Popen(
            cmd_args,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT
        ).wait()
    except:
        retCode = 1
    
    return retCode
