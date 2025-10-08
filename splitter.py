import json
import sys
import os
from os.path import join, exists, split
import shutil
import tempfile

metadataKeys = ['__metadata__']

def cat(src, dst, bsize=4096):
    buf = src.read(bsize)
    n = len(buf)
    
    while len(buf):
        dst.write(buf)
        buf = src.read(bsize)
        n += len(buf)

    return n

def chunkFile(path, bsize = 1000000):
    dirPath = path + ".d"
    
    fp = open(path,"rb")

    buf = fp.read(bsize)
    n = 0
    while len(buf) != 0:
        with open(join(dirPath, f"chunk-{n}.bin"),"wb") as fp:
            chunkFp.write(buf)
        buf = fp.read


def dechunkFile(path):

if len(sys.argv) != 3:
    print(f"usage: {sys.argv[0]} [command] [hf repo path]")
    exit(1)

cmd = sys.argv[1]
repoDir = sys.argv[2]


if cmd not in ['chunk', 'dechunk']:
    print(f"unrecognized command")
    exit(1)

indexPath = join(repoDir, "model.safetensors.index.json")
if not exists(indexPath):
    print(f"no directory with safetensors index found. Aborting")
    exit(1)

with open(indexPath) as fp:
    index = json.load(fp)

safetensorPaths = list(set(index["weight_map"].values()))

for path in safetensorPaths:
    safetensorPath = join(repoDir, path)
    if cmd == 'chunk':
        chunkSafetensor(safetensorPath)
    if cmd == 'dechunk':
        dechunkSafetensor(safetensorPath)
