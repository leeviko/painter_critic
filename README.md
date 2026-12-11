# Painter and Critic

Two ADK agents paint and revise a 200 x 200 pixel image. Each round saves a PNG so you can follow the changes.

## Run locally

Use Python 3.11 or newer and a Lehmus AI API key. From the repository root, create a virtual environment and install the dependencies.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export LEHMUS_API_KEY="<your api key>"
```

The first image is saved as `output/round_00.png`, followed by `round_01.png` and so on. The Critic can end the run after any review, and ADK caps it at 30 iterations. New runs overwrite matching filenames, so copy the files you want to keep before rerunning.

**Multiple sessions is not supported**

## Design choices

- `LoopAgent` runs two `LlmAgent` instances in order. The Painter draws or revises the image and saves a PNG at the end of its turn. The Critic then checks the image against the brief and either returns feedback or calls ADK's `exit_loop` tool.

- The current canvas gets passed as PNG bytes to both agents. The Painter can inspect its edits as it works, and the Critic can check the visible result against the Painter's report. The Critic's **Keep**, **Change**, and **Next steps** feedback gets carried into the next round. Stable issue IDs help the Critic track unfinished repairs.

## Demo and observations

> Draw a peaceful sunset over a mountain range, with a lake reflecting the sun. Create a sense of depth using different shades of colour. Use warm, stony colors for the mountains.

| Round 1                          | Round 2                      | Round 3                     |
| -------------------------------- | ---------------------------- | --------------------------- |
| ![First pass](demo/round_00.png) | ![Second](demo/round_01.png) | ![Third](demo/round_02.png) |

Hardest thing to get right, was that the critic seemed to exit too early, even though there was clearly visual issues in the image. Especially at second revision rounds, when the painter fixed the given issues, but then left some artifacts.
