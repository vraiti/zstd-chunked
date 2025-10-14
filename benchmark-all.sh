#!/bin/bash
set -exuo pipefail

function shout() {
	echo "=====$1====="
}

function bench() {
	{ time $@; } 2>&1 > bench.out
	cat bench.out
	cat bench.out | grep real >> results.out
}

mkdir -p $PWD/storage

alias podman="podman --imagestore=$PWD/storage"

for (( i=0; i<10; i++ )); do
	podman system prune -f

	podman rmi -af

	echo "basic" >> results.out
	bench podman pull quay.io/vraiti/modelcar:v1 

	podman rmi -af

	echo "split pull" >> results.out
	bench podman pull quay.io/vraiti/split:v1

	echo "split update" > results.out
	bench podman pull quay.io/vraiti/split:v2

	podman rmi -af

	echo "chunk pull" >> results.out
	bench podman pull quay.io/vraiti/chunk:v1

	echo "chunk update" >> results.out
	bench podman pull quay.io/vraiti/chunk:v2

	echo "diff update" >> results.out
	bench curl -LO https://github.com/vraiti/peft-diff/raw/refs/heads/main/v1-v2.vcdiff

	cat results.out
done

cat results.out
