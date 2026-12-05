#!/bin/bash
# Types a lowercase word on Gboard's docked on-screen keys by tapping them,
# so no key event reaches the device (one would switch Gboard to its
# physical-keyboard toolbar).
#
#   tap-type.sh <serial> <word> <y-row1> <y-row2> <y-row3>
#
# The y of each letter row (qwerty…, asdf…, zxcv…) is read off a screenshot
# with the keyboard up; x comes from the screen width (wm size, the override
# when one is set), since Gboard spreads ten keys over the full width.
set -euo pipefail
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}"
[ -d "$SDK" ] || SDK="$HOME/Library/Android/sdk"
ADB="$SDK/platform-tools/adb"
serial=$1 word=$2
size=$("$ADB" -s "$serial" shell wm size | tr -d '\r' | awk -F': ' '{s=$2} END{print s}')
w=${size%x*}

declare -A X Y
# a row's letters, its y, and how far in its first key sits, in half keys
place() {
  local row=$1 y=$2 half=$3 i
  for ((i = 0; i < ${#row}; i++)); do
    X[${row:i:1}]=$((w * (2 * i + 1 + half) / 20))
    Y[${row:i:1}]=$y
  done
}
place qwertyuiop "$3" 0
place asdfghjkl "$4" 1
place zxcvbnm "$5" 3

for ((i = 0; i < ${#word}; i++)); do
  c=${word:i:1}
  [ -n "${X[$c]:-}" ] || { echo "no key for '$c'" >&2; exit 1; }
  "$ADB" -s "$serial" shell input tap "${X[$c]}" "${Y[$c]}"
done
