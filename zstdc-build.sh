#!/bin/bash
podman build --squash --format oci $@
