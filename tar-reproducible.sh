#!/bin/bash

TARFLAGS="
  --sort=name --format=posix
  --pax-option=exthdr.name=%d/PaxHeaders/%f
  --pax-option=delete=atime,delete=ctime
  --clamp-mtime --mtime=@0
  --numeric-owner --owner=0 --group=0
"

tar $TARFLAGS $@
