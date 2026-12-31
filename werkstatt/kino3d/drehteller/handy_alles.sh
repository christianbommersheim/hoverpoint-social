#!/bin/bash
cd "$(dirname "$0")"; for m in p1 p2 p3 p4;do /home/claude/bv/bin/python handy.py $m 1360 11 $1 0:149 >> $1/log.txt 2>&1;done; echo FERTIG >> $1/log.txt
