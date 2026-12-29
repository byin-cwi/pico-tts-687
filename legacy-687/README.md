# Original 687-byte neural voice

[Watch the 32-second walkthrough](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/media/PicoTTS.mp4) · [Listen to the comparison](https://raw.githubusercontent.com/byin-cwi/pico-tts-687/main/legacy-687/comparison.wav) · [Inspect the seed generator](seeds.py)

Can one byte stand in for four neural weights? Inspired by [Miles Cranmer's MNIST demo](https://x.com/MilesCranmer/status/2137236204248764563) and built on [Ampixa's sanoTTS](https://github.com/Ampixa/sanoTTS), this experiment trains a small network to predict speech controls from phoneme IDs.

| Voice | Stored bytes | Encoding |
| --- | ---: | --- |
| sanoTTS QR teacher | 2,795 | Upstream QR payload, decoded to 18,342 bytes in teacher.bin |
| [pico.bin](pico.bin) | 992 | Three-bit scalar weights |
| [seed.bin](seed.bin) | 687 | 610 seed bytes + 77 bytes of scales, biases and header |

**The byte count covers the voice data only.** The synthesizer, runtime and text frontend are external. The students use a smaller architecture than the teacher, so the size difference combines distillation and quantization. We haven't measured intelligibility or compared the seed approach against a size-matched two-bit scalar baseline.

Two English student voices distilled from Ampixa's sanoTTS QR voice. Research prototype. Expect distorted or unrecognizable speech. No listening score or word error rate has been established.

## Quick start

Run from `legacy-687/` with Python 3.11 and NumPy (tested with NumPy 2.x). No network or teacher file is used at inference.

    python3 -m pip install numpy
    python3 pico.py -o hello.wav
    python3 pico.py --voice seed.bin --ipa "ðɪs ɪz ɐ tˈaɪni vˈɔɪs." -o seed.wav
    python3 pico.py --ids 1,20,59,24,120,165,3,35,120,62,122,24,17,10,2 -o test.wav

For arbitrary English text, optionally install "piper-tts>=1.8" and run
`python3 pico.py --text "Hello world." -o text.wav`.
This optional frontend was unavailable during testing. The models accept the 62 nonzero embedding IDs from the teacher. Unsupported IDs raise an error. Use Piper-style IPA or numeric IDs for offline testing. The IPA frontend can skip unknown characters.

## Listening test

comparison.wav plays "Hello world" and "This is a tiny voice" three times, in order of teacher, pico.bin and seed.bin. Each phrase is independently peak normalized. Run python3 compare.py to regenerate. The script tests five hand-written phoneme sequences, including the two in the recording. It reports mean absolute duration error in 256-sample frames at 24 kHz, and mean absolute log harmonic band error at teacher timings. See results.txt. Neither metric measures comprehension.

## Storage

Both models use 62 x 10 embeddings, a 34 x 18 hidden matrix and an 18 x 67 output matrix. The context consists of previous, current and next phone, three within-phone timing features and a constant. Duration is predicted first with timing features zeroed. The frame pass predicts 66 controls for the upstream minimum-phase harmonic plus noise synthesizer with zero phase offsets.

Each file includes a 4-byte signature, three binary16 scales and 67 signed 8-bit biases. PIC1 adds 915 bytes for 2,438 three-bit values. SED1 adds 610 seed bytes. Each seed selects four weights by signed 64-bit overflow of powers, summing triples of normalized results. No learned codebook is external. The final two generated weights are discarded. Sizes exclude Python, NumPy, the synthesis code, fixed architecture, ID mapping and optional frontend. The archive includes the teacher and training material for reproducibility.

## Rebuild

Use a clean checkout. These commands overwrite the included models. Training used CPU PyTorch 2.14.1. Results may vary by platform. Pillow is only required to extract the teacher from the bundled QR.

    python3 -m pip install numpy torch pillow
    python3 decode.py
    python3 train.py
    python3 train.py --seeded
    python3 refine.py
    python3 compare.py

decode.py handles the specific unmodified version 40-L image and verifies the reconstructed SNT1 digest. Training uses 650 synthetic phoneme strings and selects checkpoints on 40 other synthetic strings. Quantization is introduced gradually. refine.py searches individual output codes and calibrates biases on training frames. Run it once after training. The training distribution lacks real English prosody and the context window is short.

## Source and license

The MIT notice in [LICENSE](../LICENSE) covers original contributions only. The bundled upstream Python code is GPL-3.0-or-later. See [COPYING](../COPYING) for the GPL text and [upstream licensing](https://github.com/Ampixa/sanoTTS#license) for details. The combined distribution follows the GPL terms. Based on https://github.com/Ampixa/sanoTTS by Ampixa Labs. The base directory contains upstream Python modules, qr.py is upstream qr/qr_to_tts.py, qr.png is qr/sanotts_9k_qr.png and config.json is mcu/models/en-hfc-26k/piper-phoneme-config.json. teacher.bin is the decoded upstream QR voice. The student models, training, extraction, comparison and inference scripts are experimental additions. No affiliation or endorsement implied.
