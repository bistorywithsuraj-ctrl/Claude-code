# Golden Hour: 3D music video

A comic-book 3D animation for "Golden Hour" (OMAR, pop house anthem). The world is built from the cover art: the stained-glass sun, the hillside town and the water. Every cut, step and word lands on the 120 BPM beat.

**The full 3:38 video is made in [`film/`](film/README.md)**, with a new picture engine that does not flicker. The steps below build the first version of the 10-second demo (1920×1080, 24 fps) as `demo.mp4`; the film uses its hero and town. The videos themselves are not stored here.

## How it works
1. **3D**: `shots.py` stages 12 shots in Blender. `render_shot.py` renders each frame twice: once for colour and light, once for depth, shape and object data.
2. **Comic finish**: `comic.py` draws the ink lines, half-tone dots, print offset, light shafts and glow from that data.
3. **Edit**: `edit.py` adds the cinema bars, pop-outs, lyric boxes, comic page and title, then `mux.sh` joins the frames with the song.

## Files
- `shots.py`: every shot, camera move and beat. `moves.py` holds the poses, run cycle and dance.
- `stage.py`: the dance panel without the hero, for the comic page's gold line art
- `hero_build.py`, `hero_rt.py`, `rig.py`, `poser.py`, `garment.py`: the hero, an original character
- `world.py`, `dress.py`: the sun, town, sea, sky and rooftop props
- `comic.py`: the comic-book finish
- `fx.py`, `edit.py`: lettering, bursts, panels and the final cut
- `audio.py`, `aud.npz`: loudness and beat data taken from the song
- `finish.sh`, `mux.sh`, `qa.py`: final assembly and checks
- `cover.jpg`: the single's cover art

The song itself is **not included**. The demo uses the official 30-second preview. For the full video, use the original MP3 or WAV.

## Render it again
Needs `ffmpeg` and Python 3.13 with these packages:
```bash
pip install bpy==5.3.1 numpy scipy OpenEXR opencv-python-headless skia-python
export BLENDER_PY=python3.13
$BLENDER_PY hero_build.py                   # builds hero.pkl
$BLENDER_PY refl.py                         # sun reflection for the glasses
./final.sh                                  # all 3D frames -> out/   (about an hour on 4 CPU cores)
./finish.sh                                 # finished frames -> frames/, then demo.mp4 with song.wav
python3 qa.py demo.mp4                      # checks length, colour, flicker and kick timing
CRF=15 RATE=50M LEVEL=4.2 ./mux.sh frames master.mp4   # top-quality copy for uploading (demo.mp4 is the phone-friendly one)
```
`$BLENDER_PY animatic.py -f 120,132 s4b 1` renders quick low-quality previews of chosen frames.

## Credits
- Body base mesh: Blender Human Base Meshes bundle (CC0), reshaped, dressed and rigged here
- Lettering: Jost, SIL Open Font License (`fonts/Jost-LICENSE.txt`)
