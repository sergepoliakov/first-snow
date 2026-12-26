# First Snow · 初雪

[**Watch with sound**](https://sergepoliakov.github.io/first-snow/) · [Read the prompts](docs/prompts.txt) · [Direct MP4](https://sergepoliakov.github.io/first-snow/first-snow.mp4) · [Original post on X](https://x.com/serge_ai_lab/status/2136430999345262708)

A snow crystal slips through the window of my living room. Something cracks under the oak floor. For thirteen seconds I wanted the audience to think they were watching a horror film.

<a href="https://sergepoliakov.github.io/first-snow/"><img src="docs/poster.jpg" width="270" alt="Watch First Snow. A gold star shines above the fir beside a snowy window."></a>

I made this 28-second loop with GPT-6.3 Astra in OpenAI Codex, Blender and Unreal Engine 5.9. The room comes from my [Home for Christmas](https://github.com/sergepoliakov/home-for-christmas) project. The film has a new fir, a new camera path and an original stereo score. The public player uses a 1080 × 1920 encode at 30 fps with the original AAC audio.

## The shot that needed a second take

In the first cut, the tree flowed out of the floor like water. I had modeled 812,682 needles, but they all needed to move with the right branch. The [generator](model/fir.py) now stores each branch’s attachment height, delay and direction in the mesh. The [branch shader](cinema/materials/branch.hlsl) swings the whole family of shoots out from that pivot, starting at the bottom.

The [silk](cinema/materials/silk.hlsl) follows one continuous curve. Its gold edges travel with the cloth. In the last shot the camera moves into a red ornament, where the opening [snow crystal](model/stellar.py) takes the place of a point of light.

[The production prompts](docs/prompts.txt) include nine edited and translated directing notes, three original audio prompts and the timing of the final mix.

## Rebuild the tree and the score

Run these commands from the repository root with Python 3.11 or later in a virtual environment.

```sh
python3 -m pip install -r requirements.txt
python3 model/build.py output
python3 sound/score.py output/mix.wav
```

Use a new directory for the meshes. Allow about 230 MB for the outputs. The geometry scripts were adapted from the Python files embedded in the Blender scene. They now run with ordinary Python and NumPy.

- Import `Spruce.glb`, `Ornaments.glb` and `Botany.glb` together in Blender at their original coordinates. Select the objects and frame the selection. Use Material Preview to see the vertex colors. The GLBs contain the static meshes and the attributes used for animation.
- Inspect `DecemberIce.glb` separately. The crystal is deliberately 100 times larger for import. Scale by 0.01 to return to its physical size.
- `T_Satin.png` and `T_Satin_N.png` are the repeating weave and normal maps for the ribbon. The remaining arrays hold procedural data.
- [score.py](sound/score.py) mixes the three included recordings with synthesized wind, bells, impacts and room reflections. The result is a 28-second, 48 kHz stereo WAV. The final encode lowers the mix by 1.6 dB.

## Follow the timing

| Film time | Picture and sound |
| --- | --- |
| 0.00 s | A single ice crystal crosses the garden. Wind carries across the loop. |
| 5.78 s | The boards lift. Two bass impacts sit under the wood fracture. |
| 8.32 s | The free end of the red silk begins its flight. |
| 13.55 s | A click breaks the quiet. Ten ascending notes follow the lights. |
| 15.82 s | The star flares. The parcels jump and settle. |
| 27.53 s | The last fourteen frames blend into the approach to the opening shot. |

[Camera and lighting](cinema/camera.py), [shot settings](cinema/set.json), [Unreal material code](cinema/materials/) and [frame assembly](cinema/finish.py) are included for study. The HLSL files are the bodies of Unreal Material Custom nodes. The animation clock uses film time minus one second, passed through Custom Primitive Data slot 0. The camera script expects the original Unreal level and named actors. Frame assembly also requires OpenCV and FFmpeg. The private house scene and intermediate render passes are excluded, so the complete shot cannot be re-rendered from this repository alone.

## Watch locally

Open [docs/index.html](docs/index.html) in a browser from a local copy or serve the player with `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs`. Press **Play with sound**. The film loops automatically after the first click.
