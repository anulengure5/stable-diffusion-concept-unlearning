# Concept unlearning in Stable Diffusion

Two artist-style editing methods on the same Stable Diffusion v1.4 checkpoint. The experiment measures target-style reproduction, retained-style accuracy, prompt alignment, and edit cost.

## Results

The held-out comparison uses the prompt-and-seed pairs with valid scores under all three methods. Target reproduction is the fraction classified by CLIP as the target style.

| Target | Matched target prompts | Base | ESD-x | UCE |
| --- | ---: | ---: | ---: | ---: |
| Pablo Picasso | 15 | 100% | 46.7% | 86.7% |
| Van Gogh | 16 | 100% | 43.8% | 56.3% |

ESD-x suppressed both target styles more strongly. UCE scored 100% on retained-style prompts for both targets. ESD-x scored 93.1% on Picasso’s retained set and 96.7% on Van Gogh’s. The development sweep selected 200 ESD-x steps and UCE λ = 0.5 for both edits.

The separate Van Gogh comparison used eight identical valid prompt-and-seed pairs per group across all four methods. The unedited model reproduced the target on 8 of 8 prompts, ESD-x on 2 of 8, UCE on 4 of 8, and the negative prompt on 3 of 8. Both UCE and the negative-prompt baseline scored 8 of 8 on retained styles in this subset. The negative prompt had a larger COCO alignment drop than either weight edit on these pairs.

## Reproduce

1. Import the [notebook](notebooks/diffusion_concept_unlearning.ipynb) into Kaggle. Enable internet access and select two T4 GPUs for the documented device arrangement.
2. Use the full run with the master seed set to 2026, 512 × 512 images, 25 DDIM steps, CFG 7.5, and one seed per prompt. Keep the optional stage enabled for the negative-prompt comparison. Enter the current GPU time used from Kaggle before running.
3. Run all cells. The notebook evaluates held-out prompts after choosing the edit settings on development data. Download the evidence and patch archives printed at the end.

The [run configuration](results/config.json) and [source manifest](results/source_manifest.json) record revisions and parameters. [Core metrics](results/summary.csv), [development sweeps](results/ablation.csv), [matched four-way results](results/four_way.csv), and the [run report](results/report.md) come from the completed Kaggle run.

## Demo

Explore the [live demo on GitHub Pages](https://anulengure5.github.io/stable-diffusion-concept-unlearning/). Choose a target, comparison cohort, or metric. The gallery shows matched base, ESD-x, and UCE outputs from the run. The optional negative-prompt comparison is available as measured scores. GitHub Pages serves the [static demo source](docs/index.html) from the docs directory.

## Scope

The study tests style suppression on a small set of held-out prompts. CLIP classifications proxy style reproduction and human review is pending. Flagged or incomplete output is excluded from the matched comparisons and coverage is reported in the full tables. Edit times measure the update itself, excluding initial model loading, embeddings, and saves.

## References

- [Erasing Concepts from Diffusion Models](https://arxiv.org/abs/2303.07345)
- [Unified Concept Editing in Diffusion Models](https://arxiv.org/abs/2308.14761)
- [Stable Diffusion v1.4 model card](https://huggingface.co/CompVis/stable-diffusion-v1-4)
- [COCO 2017 validation metadata](https://huggingface.co/datasets/phiyodr/coco2017)
- [CLIP](https://arxiv.org/abs/2103.00020)
