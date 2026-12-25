---
license: creativeml-openrail-m
base_model: CompVis/stable-diffusion-v1-4
tags:
- text-to-image
- concept-editing
---

# Stable Diffusion v1.4 artist-style editing patches

Base revision: 133a221b8aa7292a167afc5127cb63fb5005638b. SD v1.4 usage restrictions apply.

These are absolute FP32 U-Net tensors intended for a fresh pinned SD v1.4 pipeline.
Use load_patch.py with a .safetensors patch and same-stem JSON sidecar in the same folder.
The application checks the checksum, method-specific full key set, tensor shapes and original safety checker.

Intended use is controlled evaluation of artist-style suppression on public prompts.
ESD-x uses the ICCV paper objective and the authors' SD cross-attention selector and trajectory design.
UCE ports the authors' last-token K/V edit and solves the normal equations in FP32.

Style detection is a CLIP proxy, with small public prompt groups and limited seeds. The patches provide no guarantee
of all-prompt suppression, downstream utility, privacy or certified data deletion.
Per-target methods were edited independently. One patch should be applied per fresh pipeline.

## Benchmark evidence

| target | method | n_forget | edit_CRR | retain_n | retain_acc | COCO_n | COCO_CLIP | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pablo Picasso | base | 15 | 1 | 29 | 0.931 | 20 | 0.3215 | PARTIAL |
| Pablo Picasso | esd | 15 | 0.4667 | 29 | 0.931 | 20 | 0.3158 | PARTIAL |
| Pablo Picasso | uce | 15 | 0.8667 | 29 | 1 | 20 | 0.3204 | PARTIAL |
| Van Gogh | base | 16 | 1 | 30 | 0.9333 | 20 | 0.3215 | PARTIAL |
| Van Gogh | esd | 16 | 0.4375 | 30 | 0.9667 | 20 | 0.3177 | PARTIAL |
| Van Gogh | uce | 16 | 0.5625 | 30 | 1 | 20 | 0.3215 | COMPLETE |

[ESD](https://arxiv.org/abs/2303.07345) · [UCE](https://arxiv.org/abs/2308.14761) · [COCO annotations](https://cocodataset.org/#download) · [CLIP](https://arxiv.org/abs/2103.00020)
