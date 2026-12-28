#!/bin/bash
# 3.9: light-only sajda detection (Dim.java) on simulated light curves
cd "$(dirname "$0")/.." && T=$(mktemp -d) && javac -d "$T" src/com/zad/app/Dim.java src/com/zad/app/Glow.java tests/DimTest.java && java -cp "$T" com.zad.app.DimTest
