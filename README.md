# PicoTTS Web

**Offline English text-to-speech in one HTML file.** Type a sentence and hear it in your browser. The voice model, pronunciation rules, synthesizer and player all fit in **15,904 bytes with Brotli** (25,806 bytes uncompressed).

[Download PicoTTS Web](https://github.com/byin-cwi/pico-tts-687/raw/refs/heads/main/web/index.html) · [View the HTML source](web/index.html) · [Python edition](#python-edition) · [Original 687-byte experiment](legacy-687/)

## Try it offline

1. Download `index.html` and open it in a modern browser. No installation or server is required.
2. Press **Play** to hear “Can you hear me?” or replace the introduction with your own English text.
3. Switch between **Flow** and **Fast** to compare the same sentence. Click the waveform to seek, expand **IPA** to see the pronunciation, or select **↓ WAV** to save 24 kHz mono audio.

Speech synthesis runs locally. Your text stays in the browser.

## What fits in each version?

| Edition | Size | What the number includes |
| --- | ---: | --- |
| [Web](web/index.html) | 15,904 B | Complete app after Brotli compression, including 5,917 bytes of encoded voice data |
| [Python](#python-edition) | 10,176 B | Standalone script and weights, with Python, NumPy and IPA input supplied separately |
| [Original](legacy-687/) | 687 B | Seed-based voice data only |

## Python edition

[Download the single Python file](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/picotts10k.py) · [Listen to “How are you today?”](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/standalone.wav) · [Full source and training scripts](downloads/PicoTTS-10K.zip)

**10,176 bytes** hold the weights, decoder, network and speech synthesizer. Supply English IPA and NumPy to generate a 24 kHz WAV offline. The script fits in 10 KiB with 64 bytes to spare. Python, NumPy and text-to-phoneme conversion are external.

```sh
python -m pip install numpy
python picotts10k.py "hˌaʊ ɑːɹ juː tədˈeɪ?"
```

Play `o.wav` in the current directory. Download the file as raw bytes. Saving it as UTF-8 will corrupt the embedded weights.

For plain English text, use the separate runtime in [PicoTTS-10K.zip](downloads/PicoTTS-10K.zip) with [9,944 bytes of weights](downloads/pico10k.bin) and the optional Piper frontend. [Listen to that version](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/hq.wav).

### Listen and compare

[12 English examples](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/Pico10K-English.wav) · [Same sentences, MiniClear + refine followed by PicoTTS 10K](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/Pico10K-AB.wav)

Extract the source archive, enter its directory and run `python samples.py` to recreate both recordings. These longer examples use the separate 9,944-byte voice. The single-file demo above generates its own noise, so waveforms vary on each run.

### Reported results for the Python models

The author evaluated 80 held-out sentences (697 words) with Whisper base.en int8 and UTMOS22-strong. Both scores are automatic estimates.

| Voice | Stored bytes | Word error rate ↓ | Predicted naturalness ↑ |
|---|---:|---:|---:|
| MiniClear + refine | 9,894 weights | 15.8% | 2.79 |
| Single Python file | 10,176 including code | 7.5% | 3.37 |
| PicoTTS 10K | 9,944 weights | 7.6% | 3.47 |

The 10K voice uses learned quantization scales and rANS coding. The [original 687-byte experiment](legacy-687/) uses a seed codebook and counts only voice data.

## Repository guide

| Path | Contents |
| --- | --- |
| [web/index.html](web/index.html) | Self-contained browser player with English text input and WAV export |
| [picotts10k.py](picotts10k.py) | Standalone NumPy voice with embedded weights |
| [downloads/](downloads/) | Full 10K source archive, training scripts inside the archive, and separate weights |
| [media/](media/) | 10K listening examples and the original [687-byte walkthrough](media/PicoTTS.mp4) |
| [legacy-687/](legacy-687/) | Seed-based experiment, original models, runtime, rebuild instructions and comparison |

## Credits and licensing

Built on [Ampixa’s sanoTTS](https://github.com/Ampixa/sanoTTS) and inspired by [Miles Cranmer’s MNIST demo](https://x.com/MilesCranmer/status/2137236204248764563). The [MIT notice](LICENSE) covers original contributions only. The bundled upstream code is GPL-3.0-or-later. The combined distribution follows the [GPL terms](COPYING). See the [original attribution](legacy-687/README.md#source-and-license) and license files in the 10K archive.
