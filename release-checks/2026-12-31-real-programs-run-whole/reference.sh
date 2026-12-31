#!/bin/sh
# What FFmpeg and the C++ program print without ounce-core. usage: sh reference.sh ROOT EMPTY_WORK_DIR
# ROOT is the Alpine root assemble-and-run.sh builds. Needs qemu-aarch64 and g++.
set -eu
root=$(realpath "$1")
here=$(dirname "$(realpath "$0")")
cd "$2"
qemu-aarch64 --version | head -1
q="qemu-aarch64 -L $root $root/usr/bin"
$q/ffmpeg -hide_banner -v error -f lavfi -i testsrc2=size=320x240:rate=25 \
    -f lavfi -i sine=frequency=440:sample_rate=44100 -t 3 -c:v mpeg4 -q:v 5 -c:a aac -b:a 64k -bitexact -threads 4 v.mp4
$q/ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -of csv=p=0 v.mp4
$q/ffmpeg -hide_banner -v error -i v.mp4 -map 0:v -f framemd5 - | sha256sum
g++ --version | head -1
python3 -I -c 'import sys; print(open(sys.argv[1]).read().split("CPP = r\"\"\"", 1)[1].split("\"\"\"", 1)[0])' \
    "$here/jobs.py" >main.cpp
g++ -O3 -pthread main.cpp -o p
./p
