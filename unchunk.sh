#!/bin/bash

if [[ $# -ne 1 ]]; then
	echo "usage: $0 [repo]"
	exit 1
fi

for d in $1/safetensors/*.d; do	
	f="${d::-2}"
	cat $d/* > $f
	rm -r $d
done
