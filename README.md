# GUI-G1

The [GUI-G1-3B-v1 checkpoint](https://huggingface.co/Yuqi-Zhou/GUI-G1-3B-v1) is available. The example JSON in this repository is not the full training dataset.

# News
- **[2025/9/16]** Our model [**GUI-G1-3B-v1**](https://huggingface.co/Yuqi-Zhou/GUI-G1-3B-v1) in our paper is released.
- **[2025/5/22]** Our [**code**](https://github.com/Yuqi-Zhou/GUI-G1) is released.
- **[2025/5/22]** Our [**paper**](https://arxiv.org/abs/2505.15810) is released.

# GUI-G1: Understanding R1-Zero-Like Training for Visual Grounding in GUI Agents

<div style="width: 100%; margin: 0;">
  <img src="./src/assets/workflow.png" style="width: 100%; display: block;" />
</div>

> This repository is based on [VLM-R1](https://github.com/omlab/VLM-R1), with several improvements and adaptations for our use case, especially on **Template**, **Reward Functions**, and **GRPO Objective**.

In this work, we build upon the original [VLM-R1](https://github.com/omlab/VLM-R1) frameworks. We introduce **GUI-G1**, a VLM fine-tuned for **GUI Grounding**.

---

## 🔧 Major Modifications of GUI-G1

* Introduced a **Fast Thinking Template** that requires no model reasoning, accelerating training and inference
* Utilized diverse **reward functions (Hit, IoU, Box)** to prevent reward hacking and achieve multi-objective optimization
* Removed **length correction** from the GRPO objective and added a **difficulty coefficient** to enhance model robustness
---

## Grounding reward correction

The scores below predate this correction and have not been re-evaluated.
Compared with `e581fe9`, the training rewards now reject malformed, inverted,
empty or out-of-image predictions (zero for all three terms). Both boxes must
use continuous xyxy coordinates in the supplied image's pixel space; right and
bottom edges may equal the image dimensions. Invalid labels raise an error.
IoU now accounts for one-pixel and fractional overlaps. The sampler already
repeats examples, so reward inputs are no longer duplicated a second time.
Weights remain Hit + 0.25 IoU + 0.125 Box (maximum 1.375).

Run the CPU regression tests from the repository root without model dependencies:

```bash
PYTHONPATH=src/open-r1-multimodal/src python3 -m unittest discover -s src/open-r1-multimodal/tests -p test_grounding_rewards.py
```

## Setup

```bash
conda create -n myproject python=3.10
conda activate myproject
bash setup.sh
```

---

Follow the steps below to prepare data and train the model:

> 1. \[Data preparation instructions customized for your setup]
> 2. \[Reference to your configuration files or modified scripts]
> 3. Use the following command to launch training:

```bash
bash src/open-r1-multimodal/run_scripts/run.sh
```

---

## Results

| Model | ScreenSpot-V2 | ScreenSpot-Pro |
| --- | ---: | ---: |
| **GUI-G1-3B** | **89.8%** | **35.9%** |

ScreenSpot-V2 is reported on the [GUI-G1-3B-v1 model card](https://huggingface.co/Yuqi-Zhou/GUI-G1-3B-v1#benchmark-1-screenspotv2).
ScreenSpot-Pro is the [official leaderboard entry for GUI-G1](https://github.com/GUI-Agent/grounding-leaderboard/blob/e966ba46241e9f155712fdb3427b7c8c12b8bedd/results/screenspot_pro.json#L2), rounded to one decimal place. The leaderboard does not specify a checkpoint revision.

These public reference scores differ from the [original paper (Tables 4 and 5)](https://papers.neurips.cc/paper_files/paper/2025/file/89dcbea9f19960edd7765068adb13b1d-Paper-Conference.pdf#page=8).
ScreenSpot-V2 uses revised annotations and should not be compared directly with the original ScreenSpot results.
We could not verify full coverage of the 1,581 tasks from the published ScreenSpot-Pro breakdown.

---

## Acknowledgements

This repository builds upon the great work from:

* [VLM-R1](https://github.com/omlab/VLM-R1)

We thank the authors for their open-source contributions.

---

## Citation
If you find our code or work useful for your research, please cite our work:
```bib
@article{zhou2025guig1,
  title        = {GUI-G1: Understanding R1-Zero-Like Training for Visual Grounding in GUI Agents},
  author       = {Zhou, Yuqi and Dai, Sunhao and Wang, Shuai and Zhou, Kaiwen and Jia, Qinglin and Xu, Jun},
  journal      = {arXiv preprint arXiv:2505.15810},
  year         = {2025}
}
```

