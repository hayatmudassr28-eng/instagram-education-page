# Organ Stories

![Organ Stories](logo/organ-stories-wordmark.png)

Free animated lessons on the human body, for students preparing for MDCAT, NEET and medical school exams. Each lesson tells a short story and lists its sources. Made by a medical student in Pakistan and published on Instagram at [@organ.stories](https://www.instagram.com/organ.stories/).

## Lessons

| Lesson | Topic | Files |
|---|---|---|
| Reel 1 | How the heart beats without the brain | [reel-01-heart](reel-01-heart) |
| Reel 2 | Night blindness and retinitis pigmentosa | [reel-02-night-blindness](reel-02-night-blindness) |
| Reel 3 | Diabetic retinopathy | [reel-03-diabetic-retinopathy](reel-03-diabetic-retinopathy) |
| Reel 4 | Senile cataract, in two parts | [reel-04-cataract](reel-04-cataract) |

Each folder has the video, cover and caption. The captions of Reels 2 to 4 list their sources.

## Code

The Python scripts for the heart lesson turn open anatomy models into a "glass anatomy" animation, using free tools only.

| Script | What it does |
|---|---|
| [glass_heart.py](style-samples/glass_heart.py) | Renders a still glass heart in Blender. Lists the models it needs |
| [beating_heart_1_frames.py](reel-01-heart/scripts/beating_heart_1_frames.py) | Renders the frames of a beating heart |
| [beating_heart_2_video.py](reel-01-heart/scripts/beating_heart_2_video.py) | Joins the frames into a video with a synthesised heartbeat |
| [reel_01_builder.py](reel-01-heart/scripts/reel_01_builder.py) | Builds the full lesson with captions and labels |
| [reel_01_sound_mix.py](reel-01-heart/scripts/reel_01_sound_mix.py) | Mixes the voice, heartbeat and background sound |
| [reel_01_cover.py](reel-01-heart/scripts/reel_01_cover.py) | Makes the cover image |

To start, install Blender's Python module with `pip install bpy`, download the BodyParts3D models named at the top of `glass_heart.py`, and run:

```
python glass_heart.py /full/path/out.png 864 1080 24
```

The other scripts also need NumPy, Pillow and FFmpeg. The output paths in some scripts are fixed and need changing for your computer. Only the heart scripts are here so far.

## Contributing

Corrections to the science, new topics and code improvements are welcome. Please open an issue or a pull request, and include a source for any medical fact.

## Licence and credits

- The Python code is under the [MIT License](LICENSE). The licence does not cover the videos, images, captions or audio.
- 3D heart anatomy: BodyParts3D, © The Database Center for Life Science, CC BY-SA 2.1 Japan, modified.
- Human character models: MakeHuman community (CC0).

The code, animation and voices are made with the help of AI tools. The characters and their stories are fictional. This is for learning, not medical advice.
