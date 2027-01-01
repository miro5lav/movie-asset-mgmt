## 1. "AI-Toolkit-Easy-Install" vs. the Ostris AI Toolkit

You asked about the Ostris AI Toolkit. Yes, but there is an important distinction:

| Repository | Purpose |
|---|---|
| `https://github.com/ostris/ai-toolkit` | Official Ostris AI Toolkit repository |
| `Tavris1/AI-Toolkit-Easy-Install` | Third-party **Windows** installer for the original Ostris AI Toolkit. It automates installation of Python, PyTorch and the dependencies, plus the AI Toolkit itself, and provides a launcher and update functionality. |

**Important for your setup:** since you've previously used Ubuntu with an NVIDIA RTX PRO 4000 (Blackwell), I recommend installing the **official Ostris repository directly on Ubuntu**. Tavris1's installer is designed for Windows.

---

## 2. Which dataset structure is better?

I strongly recommend your **second** structure, with one small improvement:

```
characters/
└── character_01/
    ├── master/
    │   └── original.png
    ├── dataset/
    │   ├── 001.png
    │   ├── 001.txt
    │   ├── 002.png
    │   ├── 002.txt
    │   ├── 003.png
    │   └── 003.txt
    ├── validation/
    │   └── prompts.txt
    └── output/
```

**Why?**

- `master/` contains your original character reference.
- `dataset/` contains the training images and captions.
- `validation/` contains the prompts used to test identity consistency.
- `output/` stores the resulting LoRA and related training artifacts.

Keep the master image **outside** the training dataset unless you deliberately want it included in training.

This structure also scales to multiple characters:

```
characters/
├── character_01/
├── character_02/
├── character_03/
└── character_04/
```

Each character can have a separate LoRA.

---

## 3. Prepare the dataset

For your goal of consistent characters across images and LTX video clips, start with approximately **20–35 high-quality images per character**. This is a recommended starting range, not a toolkit requirement.

### Suggested image distribution

| Type | Images |
|---|---|
| Front-facing portraits | 5 |
| Side profiles | 4 |
| Three-quarter views | 5 |
| Upper-body images | 5 |
| Full-body images | 5 |
| Different expressions | 4 |
| Different lighting | 4 |
| **Total** | **32** |

> ⚠️ Avoid using 32 nearly identical portraits. You want the LoRA to learn the character's *identity*, not memorize one composition.

### Caption files

Every training image should have a matching `.txt` file. Example:

| Image | Caption file |
|---|---|
| `001.png` — character standing, front view | `001.txt` — `chr01woman, standing, front view, full body, neutral expression, wearing a dark blue dress, soft natural lighting` |
| `002.png` — character sitting | `002.txt` — `chr01woman, sitting on a wooden chair, three-quarter view, relaxed posture, wearing a dark blue dress, indoor lighting` |
| `003.png` — character looking sideways | `003.txt` — `chr01woman, side profile, looking to the left, neutral expression, soft studio lighting` |

Here `chr01woman` is an example unique trigger token. Use the same token consistently across the dataset. If clothing should be changeable, vary the clothing in the training images and describe it in the captions.

---

## 4. Install Ostris AI Toolkit

I'll assume Ubuntu and an NVIDIA GPU. The official repository is:

```
https://github.com/ostris/ai-toolkit
```

The toolkit provides both a GUI and command-line training functionality.

**Step 1 — Check your GPU**

```bash
nvidia-smi
```

Note: GPU model, available VRAM, driver version.

**Step 2 — Download the toolkit**

```bash
git clone https://github.com/ostris/ai-toolkit.git
cd ai-toolkit
```

**Step 3 — Create a Python environment**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Step 4 — Install dependencies**

For the exact PyTorch/CUDA combination, follow the current installation section in the official README rather than installing an arbitrary PyTorch version. Your Blackwell GPU needs a compatible CUDA-enabled PyTorch build. Then install the toolkit requirements as directed by the repository.

**Step 5 — Launch the interface**

The toolkit includes a web interface for configuring, starting and monitoring training jobs. Use the launch instructions from the checked-out version of the repository.

---

## 5. Create your first character LoRA

We'll use FLUX.2 Klein as the example. The official Ostris repository lists both:

- `black-forest-labs/FLUX.2-klein-base-4B`
- `black-forest-labs/FLUX.2-klein-base-9B`

as supported training models. I recommend starting with **4B**, because it is the lighter option, especially for testing your first dataset.

### Step 1 — Create a training job

In the AI Toolkit interface: open the training configuration and create a new LoRA training job.

- **Job name:** `character_01_flux2_klein_4b`
- **Base model:** FLUX.2 Klein 4B Base — do not accidentally select the *distilled* Klein variant if your goal is training the Base model.

| Parameter | Value |
|---|---|
| Training type | LoRA |
| Model | FLUX.2 Klein 4B Base |
| Resolution | 1024, if VRAM permits |
| Batch size | 1 |
| Learning rate | 0.0001 |
| Training steps | 1,000 |
| Checkpoint interval | 250 steps |
| LoRA rank | *(value lost in corruption — see notes)* |
| Trigger token | `chr01woman` |

### Step 2 — Point it at the dataset

Set the dataset directory to:

```
/home/YOUR_USERNAME/characters/character_01/dataset
```

Use the directory containing the images and matching captions, **not** the parent `character_01` directory. Your dataset should look like:

```
001.png
001.txt
002.png
002.txt
003.png
003.txt
```

### Step 3 — Understand the numbers

These are starting values, not guaranteed optimal settings. Exact fields and memory requirements depend on the toolkit version and selected model.

For 32 images and 1,000 steps at batch size 1, that represents approximately **31 image presentations per image** on average, assuming uniform sampling and no additional dataset weighting.

**Why save every 250 steps?** You can compare: Step 250, Step 500, Step 750, Step 1000. The final checkpoint is not necessarily the best one. A character LoRA can become overtrained, resulting in repetitive faces, poses, clothing or backgrounds.

---

## 6. Configure validation prompts

This is especially important for your video-production workflow. You want to know whether the LoRA preserves character identity when the camera angle, clothing and pose change. **Use the same test prompts for every checkpoint.**

- **Test A — Portrait:** `chr01woman, close-up portrait, looking directly at camera, natural skin texture, soft cinematic lighting`
- **Test B — Full body:** `chr01woman, full body, standing in a medieval courtyard, wearing a red cloak, cinematic lighting`
- **Test C — Different pose:** `chr01woman, sitting beside a window, reading an old manuscript, three-quarter view`
- **Test D — Side profile:** `chr01woman, side profile, walking through an ancient library, warm candlelight`
- **Test E — Different clothing:** `chr01woman, wearing a modern black jacket, standing on a city street, full body photograph`

Evaluate whether:

- The face remains recognizable.
- Hair and facial proportions remain consistent.
- Different poses work.
- Clothing can change without changing identity.
- Backgrounds are not memorized.

Keep the inference seed and other generation settings **consistent** when comparing checkpoints.

---

## 7. Start training

Once the configuration is complete:

1. Save the job.
2. Start training.
3. Monitor GPU memory usage.
4. Check validation images at each checkpoint.
5. Stop if the output begins to deteriorate.

You can monitor GPU usage from another terminal:

```bash
watch -n 2 nvidia-smi
```

If you encounter CUDA out-of-memory errors, first check the toolkit's model-specific memory optimization settings. Lowering resolution or using a smaller model may also help.

---

## 8. Find your trained LoRA

When training finishes, locate the saved LoRA checkpoint in the job's output directory. For ComfyUI, the expected deliverable is a compatible LoRA weights file, commonly using the `.safetensors` format — for example:

```
character_01_step_750.safetensors
```

This is an illustrative filename; the actual naming and output directory depend on the training configuration.

Copy the chosen file into:

```
ComfyUI/models/loras/
```

Then restart ComfyUI or refresh its model list.

> **Important:** A LoRA trained for FLUX.2 Klein 4B Base is **not** automatically compatible with FLUX.2 Klein 9B Base, FLUX.1 Dev, or Qwen Image. You must use a compatible base model and LoRA loader.

---

## 9. Use the LoRA in your video workflow

For your character-consistency workflow, I recommend:

**Stage 1 — Generate character images**
Use ComfyUI with:
- FLUX.2 Klein 4B Base
- Your trained character LoRA
- The trigger token `chr01woman`

**Stage 2 — Generate scene keyframes**
Create images showing the same character in different scenes. Examples:
- Character entering a church
- Character opening an ancient manuscript
- Character standing beside a window
- Character walking through a forest

**Stage 3 — Animate**
Feed the generated images into your LTX-2.5 image-to-video workflow. The FLUX LoRA is used during **image generation**; it is not directly loaded into LTX-2.5.

**Stage 4 — Edit**
Combine your video clips in Kdenlive, then add dialogue, music and sound effects.

---
