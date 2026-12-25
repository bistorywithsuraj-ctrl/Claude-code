# Golden Hour: the film engine

This folder makes the full 3:38 music video (1920×1080, 24 fps, 5,232 frames). It draws everything on a normal computer: no graphics card, no paid service.

It replaces the first Blender pipeline in the folder above, because that one flickered: its lines and dots were computed new for every frame. Here nothing is random per frame, every picture is the average of eight moments in time, and the dots stay fixed to the screen. The water moves slowly enough that no mirror image is new from one picture to the next, and the mirror itself has smooth edges.

## How it works
1. **Scenes**: `film.py`, `film2.py`, `film3.py`, `film4.py` stage about 65 shots. Every shot is a function that says where he is, how he moves and where the camera stands at any moment.
2. **Clean pictures**: `farm2.py` renders what `plan.py` asks for into `plates/` (picture, his outline, and where things are on screen). It can be stopped and started again at any time.
3. **Edit**: `cutfull.py` is the whole film as a list of cuts, words, comic pages and transitions. Changing a word or a cut does not need a new render.

## Files
- `engine.py`, `shaders.py`, `post.py`: the renderer (cel light, ink lines, half-tone, shadows, water, glow, motion blur)
- `scene.py`: what a scene is made of: town, sea, sun, hero, crowd, lights
- `geo_base.py`, `geo.py`, `geo2.py`: houses, streets, sun, glass whale, tunnel, speakers
- `moves.py`, `moves2.py`: poses, walk, run and the signature dance (8 beats)
- `cut.py`, `post2.py`: the edit tool: transitions, layers, black paper bars, export
- `fx.py`, `fx3.py`: lettering: comic boxes, solid words standing in the 3D world, words that break or bend, neon, lamps, comic pages
- `cams.py`, `cams/`: camera data, so words can stand inside a scene
- `exp.py`: exports the film in 18 parts and joins them with the sound; `auto.py` exports a part by itself as soon as its pictures are there; `finish.sh` makes the copies for sharing and for a web page
- `need.py`, `pq.py`, `qafull.py`, `flick2.py`: checks: which pictures are still missing, jumps inside a scene, flashes and blinks in the finished film, flicker per scene
- `blink.py`, `tiles.py`: finds small spots that blink from picture to picture and shows them large
- `pops.py`, `popmap.py`, `sway.py`: big things that jump away and back within a few pictures, and how far the houses swing on the beat (never more than about 30 pixels)
- `visit.py`, `vsheet.py`: finds things that are on screen for one picture only (in colour) and shows each place with the picture before and after
- `boil.py`, `seaflow.py`: nervous surfaces: how much the picture, or only the water, changes from one picture to the next once the camera movement is taken out
- `nearbits.py`: paper pieces that would flash past the lens, worked out from the scenes without rendering; the engine now shrinks such pieces away before they get there
- `dense.py`: overview sheets of the whole film, four pictures a second
- `holes.py`: searches every scene for places below the horizon where no surface is, so the empty sky behind the world would show, and for a sea that ends before the horizon
- `keys.py`, `pulse.py`: compressed copies: puts the points where a copy renews its whole picture onto the scene changes, and measures whether a copy 'breathes' in calm shots
- `calmtest.py`: a quick half-size test of a few pictures of a scene; `shrink.py`: shimmer in a small player window
- `trs.py`, `seq.py`, `over.py`, `strip.py`: sheets to look at: every scene change picture by picture, pictures in a row, the whole film one picture a second
- `motion.py`: jerks in the camera or in his body, from the camera data alone (before anything is rendered)
- `cut10.py`: the 10-second piece; `thumb.py`: thumbnail tests
- `guide.py`: a guide soundtrack for checking the cut, made from the public 30-second preview

The song is **not included**. The film runs at 120 beats a minute: 12 frames a beat, 48 a bar, 109 bars.

## Make the film
Needs `ffmpeg`, Mesa (software OpenGL with EGL) and Python 3 with these packages:
```bash
pip install numpy scipy opencv-python-headless moderngl skia-python librosa soundfile
python3 ../hero_build.py                    # once, with Blender's Python: builds ../hero.pkl
LIB=film4 python3 farm2.py                  # all scenes -> plates/   (about 5 hours on 4 CPU cores)
python3 mkhalf.py pn_duo pn_side pn_front raise_ solo_front crew pn_dj solo_low
python3 exp.py check                        # which parts are ready to export
PROCS=2 python3 exp.py A A2 B B1 B2 C C2 C3 C4 D E F F2 F3 G G2 H H2      # the parts -> out/
python3 exp.py join film.mp4 song.wav       # the finished film with the song from 0:00
python3 qafull.py film.mp4                  # length, flashes, blinks, dark or still frames
python3 cut.py cutfull still 1316,3236      # single finished frames -> out/
```
