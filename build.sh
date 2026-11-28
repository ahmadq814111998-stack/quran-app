#!/bin/bash
# Builds and signs Zad.apk from ./app
set -e
cd "$(dirname "$0")"
mkdir -p tools out
[ -f tools/apktool.jar ] || curl -sL -o tools/apktool.jar https://github.com/iBotPeaches/Apktool/releases/download/v2.10.0/apktool_2.10.0.jar
[ -f tools/uber-signer.jar ] || curl -sL -o tools/uber-signer.jar https://github.com/patrickfav/uber-apk-signer/releases/download/v1.3.0/uber-apk-signer-1.3.0.jar
rm -rf out/*
java -jar tools/apktool.jar b app -o out/unsigned.apk
java -jar tools/uber-signer.jar -a out/unsigned.apk -o out/signed
cp out/signed/unsigned-aligned-debugSigned.apk out/Zad.apk
echo "Done: out/Zad.apk"
