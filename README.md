# PicoTTS · English speech in 10 KiB

[Download the single Python file](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/picotts10k.py) · [Listen to “How are you today?”](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/standalone.wav) · [Full source and training scripts](downloads/PicoTTS-10K.zip)

**10,176 bytes** hold the weights, decoder, network and speech synthesizer. Supply English IPA and NumPy to generate a 24 kHz WAV offline. The script fits in 10 KiB with 64 bytes to spare. Python, NumPy and text-to-phoneme conversion are external.

```sh
python -m pip install numpy
python picotts10k.py "hˌaʊ ɑːɹ juː tədˈeɪ?"
```

Play `o.wav` in the current directory. Download the file as raw bytes. Saving it as UTF-8 will corrupt the embedded weights.

For plain English text, use the separate runtime in [PicoTTS-10K.zip](downloads/PicoTTS-10K.zip) with [9,944 bytes of weights](downloads/pico10k.bin) and the optional Piper frontend. [Listen to that version](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/hq.wav).

## Listen and compare

[12 English examples](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/Pico10K-English.wav) · [Same sentences, MiniClear + refine followed by PicoTTS 10K](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/Pico10K-AB.wav)

Extract the source archive, enter its directory and run `python samples.py` to recreate both recordings. These longer examples use the separate 9,944-byte voice. The single-file demo above generates its own noise, so waveforms vary on each run.

## Reported results

The author evaluated 80 held-out sentences (697 words) with Whisper base.en int8 and UTMOS22-strong. Both scores are automatic estimates.

| Voice | Stored bytes | Word error rate ↓ | Predicted naturalness ↑ |
|---|---:|---:|---:|
| MiniClear + refine | 9,894 weights | 15.8% | 2.79 |
| Single Python file | 10,176 including code | 7.5% | 3.37 |
| PicoTTS 10K | 9,944 weights | 7.6% | 3.47 |

The new voice uses learned quantization scales and rANS coding. The [original 687-byte experiment](legacy-687/) uses a seed codebook and counts only voice data.

## Repository guide

| Path | Contents |
| --- | --- |
| [picotts10k.py](picotts10k.py) | Standalone NumPy voice with embedded weights |
| [downloads/](downloads/) | Full 10K source archive, training scripts inside the archive, and separate weights |
| [media/](media/) | 10K listening examples and the original [687-byte walkthrough](media/PicoTTS.mp4) |
| [legacy-687/](legacy-687/) | Seed-based experiment, original models, runtime, rebuild instructions and comparison |

## Credits and licensing

Built on [Ampixa’s sanoTTS](https://github.com/Ampixa/sanoTTS) and inspired by [Miles Cranmer’s MNIST demo](https://x.com/MilesCranmer/status/2137236204248764563). The [MIT notice](LICENSE) covers original contributions only. The bundled upstream code is GPL-3.0-or-later. The combined distribution follows the [GPL terms](COPYING). See the [original attribution](legacy-687/README.md#source-and-license) and license files in the 10K archive.
