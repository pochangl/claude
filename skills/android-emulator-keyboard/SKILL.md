---
name: android-emulator-keyboard
description: Get the real on-screen keyboard (Gboard docked at the bottom) on an Android emulator and type with it, so a layout can be checked with the keyboard taking its share of the screen. Triggers on "叫出 keyboard", "叫出鍵盤", "鍵盤沒跳出來", "keyboard 浮動", "floating keyboard", "soft keyboard on the emulator", "test with the keyboard open", "/android-emulator-keyboard".
user-invocable: true
---

# Android Emulator Keyboard

An emulator out of the box shows either no on-screen keyboard or Gboard's
floating toolbar, not the keyboard a phone docks at the bottom. A floating
keyboard does not shrink the app (`MediaQuery.viewInsets` stays 0), so a
screen cannot be checked "with the keyboard up" until the keyboard docks.
Driving the emulator from adb is what usually breaks it, so the rules below
are mostly about what not to send.

## Rules

- **The AVD must not claim a hardware keyboard.** With `hw.keyboard=yes`
  Android hides the on-screen keyboard, or Gboard shows only its floating
  toolbar. Set it to `no` (step 1).
- **Never send a key event to the device.** `adb shell input text`, `input
  keyevent` (BACK included) and typing on the computer's keyboard into the
  emulator window all count. After one, Gboard decides a physical keyboard is
  in use and floats from then on, and nothing switches it back short of a
  restart. Type by tapping the keys (step 3); go back with the app's own back
  arrow; close the keyboard with Gboard's ⌄ at its bottom left.
- **Once it floats, restart the emulator.** On a `-read-only` instance a
  restart resets Gboard; nothing else tried did (below).
- **Check the keyboard is really up before reading a layout:**
  `"$ADB" -s <serial> shell dumpsys input_method | grep -m1 mInputShown`
  must say `true`.

## 1. Make the AVD's keyboard soft

The AVD's folder is the `path=` line of `~/.android/avd/<AVD name>.ini`. In
its `config.ini`:

```bash
INI="$HOME/.android/avd/<AVD name>.ini"
CFG="$(grep '^path=' "$INI" | cut -d= -f2)/config.ini"
sed -i 's/^hw.keyboard=yes$/hw.keyboard=no/' "$CFG"   # macOS: sed -i ''
grep '^hw.keyboard=' "$CFG"
```

Then restart every running instance of that AVD; the setting is read at boot.
It changes the AVD for every later use too, so tell the user, and how to set
it back.

## 2. Open the keyboard

Tap the text field (`input tap`, never a key). Expect Gboard docked at the
bottom with its toolbar (feature grid, gear, translate, clipboard, mic) above
the letter rows. A field the app focuses by itself when the screen opens may
come up without the keyboard; tap it.

## 3. Type by tapping keys

```bash
~/.claude/skills/android-emulator-keyboard/tap-type.sh <serial> <word> <y-row1> <y-row2> <y-row3>
```

Take a screenshot with the keyboard up and read off the y of the three letter
rows (q…p, a…l, z…m) in the screenshot's pixels; the script works out each
key's x from the screen width, override included. Lowercase letters only. At a
375×667 dp screen (`wm size 750x1334`, `wm density 320`) the rows sat at
y = 880, 980, 1080.

## When the keyboard still will not stay up

If `mInputShown` flips back to false, read the IME log around a tap:

```bash
"$ADB" -s <serial> logcat -c
"$ADB" -s <serial> shell input tap <x> <y>
"$ADB" -s <serial> logcat -d | grep ImeTracker
```

`onRequestShow … ORIGIN_CLIENT` followed within a moment by `onRequestHide …
ORIGIN_CLIENT reason HIDE_SOFT_INPUT` is the app closing its own keyboard,
not the emulator: typically the focused field was rebuilt and lost focus, for
example when the keyboard's arrival changed the layout. In Flutter, a sibling
inserted or removed before the field's subtree in a `Column` rebuilds it
unless that subtree carries a key.

## Tried and did not help

- `settings put secure show_ime_with_hard_keyboard 1`: no keyboard, or a
  floating one, while `hw.keyboard=yes`.
- Gboard's ≡ menu → "Show on-screen keyboard": floating again.
- Dragging the floating keyboard to the bottom edge: it stays floating.
- Force-stopping Gboard (`am force-stop com.google.android.inputmethod.latin`):
  floating again on the next field.
