#!/bin/bash
set -e
root=$PWD
dest=source/rocknix/projects/ROCKNIX/packages/emulators/standalone/bananads-update
mkdir -p "$dest/patches"
cp overlay/projects/ROCKNIX/packages/emulators/standalone/bananads-sa/patches/00[123478]* "$dest/patches/"
cp tools/bananads-update/package.mk "$dest/"
cp tools/bananads-update/patches/006* "$dest/patches/"
cd source/rocknix
export PROJECT=ROCKNIX DEVICE=RK3566 DEVICE_ROOT=RK3566 ARCH=aarch64 ENABLE_32BIT=false CONCURRENCY_MAKE_LEVEL=12 CONCURRENCY_LOAD=20 DOCKER_EXTRA_OPTS="--name bos-rgds-ds-update --memory=14g --memory-swap=22g -v $root/.git:$root/.git:ro"
make docker-package DOCKER_IMAGE=5d0f5f3cb6026c55919e2906e0dedde4410d8b30ac041ee0e12e5a2a2a571ca6 COMMAND='make package PACKAGE=bananads-update'
