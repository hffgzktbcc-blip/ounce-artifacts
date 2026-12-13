#!/bin/sh
for n in 0 1 2; do R=$PWD/r$n ./run.sh int-files$n interpreter no & R=$PWD/r$n ./run.sh t4-files$n tier4 no & done
wait
