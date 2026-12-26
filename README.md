# Exploded smartphone in 3D

A made-up phone bursts open into nine layers and snaps shut again, made with Claude and Blender. The parts are for looks, not an engineering drawing.

By [ARQIVANTA](https://www.instagram.com/arqivanta/)

## Run it

```
pip install bpy numpy scipy scikit-image pillow
python phone.py still 20 60 200   # small test pictures
python phone.py all               # every frame, continues if stopped
ffmpeg -framerate 24 -i phone/f%04d.jpg -pix_fmt yuv420p phone.mp4
```

`bpy` is Blender as a Python package, so you do not need to open Blender. Check its page for the Python version it needs.

## How it works

1. **Layers.** Each part sits in one of nine groups: glass, screen, copper sheet, frame, board, battery, charging coil, cameras, back.
2. **Explode.** One number from 0 to 1 moves every group apart. Change the distances in `layer(...)`.
3. **Hook.** The first second shows a normal phone, because the viewer is holding one. Then it opens.
4. **Close-ups.** Chip, cameras and coil get about two seconds each.

## Prompts to try in Claude

- "Write a Blender Python script for a generic smartphone built from separate layers, each with metal or glass materials."
- "Add one explode value from 0 to 1 that moves the layers apart smoothly, then snaps them shut."
- "Think like the viewer: what makes them stop in the first second? Plan the shots around that."

The music, captions and logo from the reel are not included.
