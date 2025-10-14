#!/bin/bash

podman push --compression-format zstd:chunked $@
