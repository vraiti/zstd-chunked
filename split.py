import json
import sys
import os
from os.path import join, exists, split
import shutil

from safetensors.torch import load_file, save_file

splitDirName = "safetensors"

def splitSafetensorsTorch(safetensorsFileName, safetensorsIndex):

    assert exists(splitDirName)

    tensors = load_file(safetensorsFileName)

    for tensorName in tensors:
        print(f"splitting {tensorName}")
        tensor = {tensorName: tensors[tensorName]}
        
        path = join(splitDirName, tensorName)
        
        save_file(tensor, path)
        safetensorsIndex['weight_map'][tensorName] = path

    os.remove(safetensorsFileName)

if len(sys.argv) != 2:
    print(f"usage: {sys.argv[0]} [repo]")


repoDir = sys.argv[1]

os.chdir(repoDir)

safetensorsIndexPath = "model.safetensors.index.json" # what an abomiation of a file name
safetensorsPath = "model.safetensors"

if exists(safetensorsPath):
    # there is just one safetensors file
    safetensorsIndex = {}
    safetensorsPaths = [safetensorsPath]

elif exists(safetensorsIndexPath):
    with open(safetensorsIndexPath) as fp:
        safetensorsIndex = json.load(fp)
    
    safetensorsPaths = list(set([v for v in safetensorsIndex['weight_map'].values()]))
    safetensorsIndex = {k:v for k,v in safetensorsIndex.items() if k == 'metadata'}
else:
    print(f"Can't find safetensors in {repoDir}")
    exit(1)

safetensorsIndex['weight_map'] = {}

if exists(splitDirName):
    print(f"Looks like {repoDir} has already been split")
    exit(1)

os.mkdir(splitDirName)

for path in safetensorsPaths:
    splitSafetensorsTorch(path, safetensorsIndex)

with open("model.safetensors.index.json", "w") as fp:
    json.dump(safetensorsIndex, fp, indent=1)
