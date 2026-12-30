---
name: optimize-agora
description: Use this skill to enforce Agora RTC usage rules (joining, leaving and releasing the engine, threads, callbacks). Triggers on mentions of "Agora", "agora_rtc_engine", "RtcEngine", "AgoraRtcEngineKit", "leaveChannel", "joinChannel", "onLeaveChannel", or whenever writing code that starts, ends or controls an Agora call.
---

Agora's own rules, as documented in **`agora_rtc_engine` 6.6.4** (Flutter; native iOS SDK `AgoraRtcEngine_iOS` 4.6.4). Checked 2026-12-30.

If the project uses another version, check the rule in that version's docs first and update this line. The docs ship with the plugin: `~/.pub-cache/hosted/pub.dev/agora_rtc_engine-<version>/lib/src/agora_rtc_engine.dart`, the comment above each method.

## 1. Wait for `onLeaveChannel` Before `release`

`leaveChannel` is asynchronous: when it returns, the user has not actually left the channel yet. If `release` follows immediately, the SDK does not trigger `onLeaveChannel`. Wait for the callback, with a time limit of your own, then release.

- **Correct:** `await engine.leaveChannel(); await left.future.timeout(limit, onTimeout: () {}); await engine.release();`
- **Incorrect:** `await engine.leaveChannel(); await engine.release();`

## 2. One Engine per App, the Old One Gone First

The SDK supports only one `RtcEngine` instance per app. After `release`, wait until it has finished before creating the next engine; no method or callback of the released one may be used any more.

- **Correct:** a new call awaits the previous call's `release`, then creates and initializes its engine.
- **Incorrect:** creating the next engine while the previous `release` is still running.

## 3. Never `release` on the Main Thread

`release` is a synchronous call that waits for the engine's resources, so the docs recommend a sub-thread. The Flutter plugin already runs it off the main thread; native code has to do so itself.

- **Correct:** in Swift, `AgoraRtcEngineKit.destroy()` on a background queue.
- **Incorrect:** the same call in a button handler or `viewWillDisappear`.

## 4. Never `release` Inside an SDK Callback

The SDK waits for the callback to return before it recycles its objects, so releasing from inside one may deadlock. Let the callback return and release afterwards.

- **Correct:** `onLeaveChannel` completes a future; the code awaiting it releases.
- **Incorrect:** calling `release` in the body of `onLeaveChannel` or `onError`.

## 5. Call the Engine From One Thread

All methods are asynchronous unless documented otherwise, and the docs recommend calling them from the same thread. Do not reach the engine by a second path, such as native code beside the Flutter plugin.

- **Correct:** every command goes through the plugin's `RtcEngine`.
- **Incorrect:** Dart joins the channel while Swift calls the same engine from its own queue.
