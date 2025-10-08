#!/bin/bash

if [[ $# -ne 2 ]]; then
	echo "usage: $0 [repo] [bsize]"
	exit 1
fi

for f in $1/*.safetensors; do
	mkdir $f.d
	split -b $2 $f $f.d/chunk_ 
	rm $f
done
