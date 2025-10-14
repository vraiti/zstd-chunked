#!/bin/bash

FILE=$1
OFFSET=100

# Generate a single random byte
RANDOM_BYTE=$(dd if=/dev/urandom bs=1 count=1 2>/dev/null)

# Use dd to overwrite the byte at the specified offset
echo -n "$RANDOM_BYTE" | dd of="$FILE" bs=1 seek="$OFFSET" conv=notrunc 2>/dev/null
