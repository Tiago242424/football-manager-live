#!/bin/bash
# Builds the desktop app from this folder. Nothing is published.
#   tools/build_desktop.sh mac      -> $OUT/<name>-mac-arm64.zip    Apple silicon, signed ad-hoc
#   tools/build_desktop.sh win      -> $OUT/<name>-win-x64.zip
#   tools/build_desktop.sh linux    -> $OUT/<name>-linux-x64.zip    KEEP=1 also leaves steam/dist/linux-unpacked for tests/desktop_app_test.py
# The name is "productName" in steam/package.json and nowhere else. The icon is steam/build/icon.png (1024 px), or the website's icon if it is not there.
set -euo pipefail
WHAT="${1:-mac}"; case "$WHAT" in mac|win|linux) ;; *) echo "use: $0 [mac|win|linux]"; exit 2;; esac
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; ST="$ROOT/steam"
OUT="${OUT:-$([ -d /home/claude ] && echo /home/claude/out || echo "$ST/out")}"; TOOLS="${FML_TOOLS:-$HOME/.cache/fml-tools}/bin"
mkdir -p "$OUT"; cd "$ST"
[ -d node_modules/electron-builder ] || npm ci --ignore-scripts --no-audit --no-fund
NAME="$(node -p 'require("./package.json").productName')"; FREE=$(df -Pk "$ST" | awk 'NR==2{print int($4/1024)}')
[ "$FREE" -ge 1200 ] || { echo "Only $FREE MB free; the build needs about 1200 MB for a moment."; exit 1; }
rm -rf dist; node stage.mjs

if [ "$WHAT" = mac ] && ! command -v codesign >/dev/null && [ ! -x "$TOOLS/rcodesign" ]; then   # signs Mac programs on Linux; build tool only, never shipped
  V=0.29.0; F="apple-codesign-$V-x86_64-unknown-linux-musl.tar.gz"; SHA=dbe85cedd8ee4217b64e9a0e4c2aef92ab8bcaaa41f20bde99781ff02e600002; D="$(mktemp -d)"; mkdir -p "$TOOLS"
  curl -sfL -m 180 -o "$D/$F" "https://github.com/indygreg/apple-platform-rs/releases/download/apple-codesign%2F$V/$F"; echo "$SHA  $D/$F" | sha256sum -c --quiet; tar xzf "$D/$F" -C "$TOOLS" --strip-components=1; rm -rf "$D"
fi

# the settings of package.json, with only what this build needs: Steam's library stays out until the game has a Steam number, and then only for this system
ICON=build/app-icon.png; if [ "$WHAT" = mac ]; then python3 "$ROOT/tools/mac_icon.py" build/app-icon.png build/app-icon.icns; ICON=build/app-icon.icns; fi
WHAT="$WHAT" ICON="$ICON" node -e '
  const fs = require("fs"), c = require("./package.json").build, w = process.env.WHAT, keep = { mac: "osx", win: "win64", linux: "linux64" }[w];
  if (!fs.existsSync("steam_appid.txt")) { c.files.push("!node_modules/**"); delete c.asarUnpack; } else for (const d of ["osx", "win64", "linux64"]) if (d !== keep) c.files.push("!node_modules/steamworks.js/dist/" + d + "/**");
  c[w].icon = process.env.ICON; fs.writeFileSync("build/builder.json", JSON.stringify(c));'
case "$WHAT" in mac) A=--arm64;; *) A=--x64;; esac
CSC_IDENTITY_AUTO_DISCOVERY=false node node_modules/electron-builder/cli.js "--$WHAT" dir $A --publish never --config build/builder.json

zipup() { rm -f "$2"; (cd "$1" && zip -qry -X "$2" "$3"); }   # -y keeps links as links; zip keeps the permission bits
case "$WHAT" in
mac) APP="dist/mac-arm64/$NAME.app"; Z="$OUT/$NAME-mac-arm64.zip"
  find "$APP" -name '*.cstemp' -delete
  # Changing the name and Info.plist breaks the signature Electron came with, and Apple silicon starts no program without a valid one. No hardened runtime: that needs an Apple team.
  if command -v codesign >/dev/null; then codesign --force --deep --sign - "$APP"; codesign --verify --deep --strict "$APP"; else "$TOOLS/rcodesign" sign "$APP" >dist/sign.log 2>&1 || { tail -20 dist/sign.log; exit 1; }; fi
  zipup dist/mac-arm64 "$Z" "$NAME.app"
  # check what is in the zip, not what was zipped
  rm -rf "$APP"; T=dist/check; mkdir -p $T; unzip -q "$Z" -d $T; python3 "$ROOT/tools/check_mac_app.py" "$T/$NAME.app";;
win) Z="$OUT/$NAME-win-x64.zip"; mv dist/win-unpacked "dist/$NAME"; zipup dist "$Z" "$NAME";;
linux) Z="$OUT/$NAME-linux-x64.zip"; mv dist/linux-unpacked "dist/$NAME"; zipup dist "$Z" "$NAME"; mv "dist/$NAME" dist/linux-unpacked;;
esac
[ -n "${KEEP:-}" ] || rm -rf dist game
ls -l "$Z"; sha256sum "$Z"
