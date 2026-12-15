# Ideate, Create, Automate

A 72-second spoof of the card-flipping music video format: four programmers hold up rhyming word cards, timed to an original rock track, about what AI can do in a chaotic world. Unofficial spoof; original words and music; not affiliated with any band.

## What is here

| Path | What it is |
|---|---|
| `audio/song.mp3` | The chosen ElevenLabs Music v2.5 take ("Take B"), 70 s, ~108 BPM, E minor |
| `images/group.png` | Group shot of all four programmers with blank cards (Nano Banana Pro) |
| `images/p1.png`, `images/p2.png` | Close-ups of person 1 (beanie) and person 2 (beard), made from the group shot |
| `render.py` | Builds the photo-based MP4: cuts, card lettering, captions, pop-ups, grain, end title |
| `fonts/` | Permanent Marker (Apache 2.0), Inter Tight and JetBrains Mono (SIL OFL 1.1) |
| `web/index.html` | The animated web version (cartoon programmers), synced to the same track |
| `web/record.html`, `web/record.js` | Records the web version to video with Playwright (option 1 MP4) |

Rendered MP4s are not committed; `render.py` writes to `out/`.

## Card timing

Each card's time comes from a word-level transcription (ElevenLabs Scribe) of `audio/song.mp3`. The cue list is in `render.py` (`SECS`) and in `web/index.html`. The track drops the closing "Wait..." line, so it has no card.

## Still to do: close-ups of persons 3 and 4

The ElevenLabs free plan hit its daily image limit on 2026-12-15, so persons 3 (auburn hair, round glasses) and 4 (headset, green hoodie) are zoomed crops of the group shot. To replace them:

1. In ElevenLabs, open the image flow `5N4EZWYuhOWFGu3x1epH`. The group shot is node `vY2IioQpHrNR5MF9truu` (generation `yC0R9ItR8qoECV947wb4`).
2. Generate each close-up with `gemini-3-pro-image`, aspect ratio 16:9, with the group shot connected as the reference, using the prompts below.
3. Save them as `images/p3.png` and `images/p4.png`. `render.py` picks them up automatically and finds the blank card in each.
4. Run `python3 render.py` (needs Python 3 with Pillow, numpy and scipy, plus ffmpeg). Pass times in seconds, e.g. `python3 render.py 14.6 61.5`, to write preview frames instead of the full video.
5. Re-encode for upload: two-pass H.264 at 5 Mbps keeps it near 47 MB. The film grain makes a quality-based encode very large (about 390 MB at CRF 18).

**Person 3 prompt**

> Medium close-up 16:9 film still of the THIRD person from the left in the reference image: the same woman with long auburn hair, round black glasses and a black t-shirt, same face, same lighting and color grade, same dim office with glowing blue monitors softly out of focus behind her. She is centered in frame from mid-chest up, looking straight into the camera with a deadpan expression, holding the same blank matte white card in both hands at chest height, flat and facing the camera, the whole card fully visible in the lower third of the frame. Moody late-1980s music video look, 35mm film grain, shallow depth of field. The card is completely blank; no text anywhere in the image.

**Person 4 prompt**

> Medium close-up 16:9 film still of the FOURTH person on the right in the reference image: the same man with short curly hair, the gaming headset with boom mic, green hoodie and yellow lanyard, same face, same lighting and color grade, same dim office with warm lamp light and monitors softly out of focus behind him. He is centered in frame from mid-chest up, looking straight into the camera with a deadpan expression, holding the same blank matte white card in both hands at chest height, flat and facing the camera, the whole card fully visible in the lower third of the frame. Moody late-1980s music video look, 35mm film grain, shallow depth of field. The card is completely blank; no text anywhere in the image.

## ElevenLabs references

- Music flow `F0jEfipLxxx7cx07dtq5`; chosen take is generation `sFGeJJ43qfFkRHa6XPwq`.
- Image flow `5N4EZWYuhOWFGu3x1epH`.

## Spend to date (2026-12-15)

About $1.10 in ElevenLabs credits: four music takes ($0.42), two transcriptions ($0.19), three images ($0.49).
