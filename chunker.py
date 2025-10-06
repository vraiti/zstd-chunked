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

def chunkSafetensor(path):
    repoDir, safetensorFileName = split(path)
    safetensorDirName = join(repoDir,safetensorFileName.split(".")[0])

    if exists(safetensorDirName):
        shutil.rmtree(safetensorDirName)

    os.mkdir(safetensorDirName)

    # safetensorFile fp
    stfFp = open(path,'rb')
    
    headerSz = int.from_bytes(stfFp.read(8),'little',signed=False)
    headerBytes = stfFp.read(headerSz)
    header = json.loads(headerBytes.decode("utf-8"))

    headerPath = join(safetensorDirName, "header.json")
    with open(headerPath, 'wb') as fp:
        fp.write(headerBytes)

    byteBufferBegin = 8 + headerSz

    for tensorName in header:
        if tensorName in metadataKeys:
            continue

        print(f"chunking {tensorName}")

        offsets = header[tensorName]['data_offsets'] 
        n = offsets[1] - offsets[0]
        tensorPath = join(safetensorDirName, tensorName)

        with open(tensorPath, 'wb') as fp:
            stfFp.seek(offsets[0] + byteBufferBegin)
            fp.write(stfFp.read(n))
    
    stfFp.close()
    os.remove(path)

def dechunkSafetensor(path):
    repoDir, safetensorFileName = split(path)
    safetensorDirName = join(repoDir, safetensorFileName.split(".")[0])
    
    headerFile = join(safetensorDirName, 'header.json')
    with open(headerFile,'rb') as fp:
        headerBytes = fp.read()
        header = json.loads(headerBytes)
    
    tmpFp = open('tmp.safetensors','w+b')
    
    begin = 0

    for tensorName in header:
        if tensorName in metadataKeys:
            continue
       
        print(f"dechunking {tensorName}")

        offsets = header[tensorName]['data_offsets']

        tmpFp.seek(offsets[0])
        with open(join(safetensorDirName, tensorName), 'rb') as fp:
            shutil.copyfileobj(fp,tmpFp)
    
    headerSizeBytes = len(headerBytes).to_bytes(8, 'little', signed=False)

    tmpFp.seek(0)
    with open(path, 'wb') as fp:
        fp.write(headerSizeBytes)
        fp.write(headerBytes)
        shutil.copyfileobj(tmpFp, fp)

    tmpFp.close()
    os.remove('tmp.safetensors')

    shutil.rmtree(safetensorDirName)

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
