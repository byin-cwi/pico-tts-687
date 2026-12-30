---
name: picotts-compress
description: Compress standalone PicoTTS Web and TinyTalk-style HTML speech apps, measure Brotli and gzip size, and test lossless neural voice repacking. Use for requests about shrinking offline TTS, byte budgets, preserving voice quality, or comparing encoded model and whole-app sizes. Supports exact model repacking only for the compatible PicoTTS Web range decoder.
---

# PicoTTS Compress

Keep the original immutable. Default to the full English interface, unchanged speech and a smaller Brotli body. Honor an explicit target such as raw bytes, gzip, or a feature budget instead. Treat 10 KB as 10,000 B and 10 KiB as 10,240 B. Distinguish the raw file opened offline from the compressed HTTP body and the voice payload.

## Run

Use the attached HTML or the project file the user selected. If given several builds, prefer the editable full English page unless the user says otherwise. Work in a fresh output directory with an existing parent. Use Node 22+ and the absolute path to this skill's scripts directory.

For any UTF-8 HTML, measure and precompress without executing its contents.

```sh
node "$SKILL_DIR/scripts/compress.cjs" "$INPUT" "$NEW_DIRECTORY"
```

This verifies container round trips only. It retains the original HTML verbatim and writes index.html, index.html.br, index.html.gz and report.json. Never describe this alone as model compression.

For the compatible PicoTTS Web codec, run static repacking in another fresh output directory. The tool reads symbols from the embedded data without running the HTML. Check the decoder matches the reference page in byin-cwi/pico-tts-687 at web/index.html (d512c7c). Use passive mode for other layouts.

```sh
node "$SKILL_DIR/scripts/compress.cjs" "$INPUT" "$OTHER_NEW_DIRECTORY" --repack
```

The supported layout has a single inline script, a packed _D stream, 116 spelling labels, a 143-symbol integer tensor decoder, and 40 hidden channels. The script captures original spelling symbols and quantized tensors, fits per-tensor centers and distributions, varies adaptive frequency increments and re-encodes the stream. It tests 12 combinations by actual Brotli size, keeping the original if no candidate lowers Brotli without increasing raw bytes. The label in the report gives distribution scale, exponent step and three spelling increments. For other metrics compare the relevant before/after fields and retain the original if the requested metric regresses.

## Check and deliver

- Check report.json. A verified run compares all decoded spelling events and all integer tensors including their scales. An unchanged winner is a baseline check, not a saving. Any mismatch disqualifies that build. On errors diagnose the source layout and revert to passive packaging until the adapter has equivalent regression tests.
- Confirm controls such as editable English, IPA, seek, playback and WAV export in a browser when available. Use existing project regression tests with fixed randomness to compare PCM samples for both modes on questions, statements, numbers and pauses. Report untested audio explicitly. Static checks do not prove listening quality. When changing the range decoder, test multiple target engines if available because rounding can matter.
- Report input and output in bytes, actual saving, which paths were tested and any limitations. Give the user the usable HTML and include the report and compressed assets if helpful. Serve precompressed responses with matching Content-Encoding and Vary headers. Never tell someone to open a .br file directly.
- If the target remains unmet, separate the optional tradeoffs. Offer a simpler interface, IPA-only edition or retraining as separate experiments. Never silently remove functionality or label lossy changes as identical. Do not publish or overwrite the original unless requested.
