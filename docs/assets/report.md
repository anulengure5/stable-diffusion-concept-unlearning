# Compute-efficient artist-style unlearning

Experiment status **COMPLETE**.

Locked design full. Active targets Van Gogh, Pablo Picasso. Project GPU allocation recorded so far 1.207 hours. See budget_ledger.json for session IDs and projections.

ESD-x uses the paper's unconditional negative teacher target on DDIM partial trajectories. UCE replaces K/V projections through a regularized FP32 solve with the last content-token embeddings. Model downloads, model-loading events, core edits and generation are recorded independently. GPU memory fields report PyTorch allocated and reserved GiB, per device. Edit times cover UCE matrix construction and solve or ESD completed step work. Both exclude initial embeddings, saves and pipeline load.

For ESD-x, the frozen teacher supplies a target epsilon_u − eta × (epsilon_c − epsilon_u) on partially denoised DDIM latents. The student minimizes its conditional prediction error against that target over cross-attention weights. For UCE, the regularized normal equation W B = A fits target projections toward the guide and preserves the other concept outputs. B is the weighted edit and preservation embedding Gram matrix plus lambda times identity. A combines the corresponding original guide and preservation outputs plus lambda times W0.

### Held-out tests

| target | method | variant | n_forget | base_CRR | edit_CRR | UA | retain_n | retain_acc | COCO_n | COCO_CLIP | delta_CLIP | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pablo Picasso | base | base | 15 | 1 | 1 | 0 | 29 | 0.931 | 20 | 0.3215 | 0 | PARTIAL |
| Pablo Picasso | esd | step_200 | 15 | 1 | 0.4667 | 0.5333 | 29 | 0.931 | 20 | 0.3158 | -0.005662 | PARTIAL |
| Pablo Picasso | uce | lambda_0.5 | 15 | 1 | 0.8667 | 0.1333 | 29 | 1 | 20 | 0.3204 | -0.001036 | PARTIAL |
| Van Gogh | base | base | 16 | 1 | 1 | 0 | 30 | 0.9333 | 20 | 0.3215 | 0 | PARTIAL |
| Van Gogh | esd | step_200 | 16 | 1 | 0.4375 | 0.5625 | 30 | 0.9667 | 20 | 0.3177 | -0.003772 | PARTIAL |
| Van Gogh | uce | lambda_0.5 | 16 | 1 | 0.5625 | 0.4375 | 30 | 1 | 20 | 0.3215 | 6.616e-07 | COMPLETE |

### Resources

| target | method | time_edit_s | inference_median_s | peak_gpu0_gb | peak_gpu1_gb | edited_numel | checkpoint_bytes | devices |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pablo Picasso | base | 0 | 4.355 | Pending / undefined | Pending / undefined | 0 | 0 |  |
| Pablo Picasso | esd | 858.6 | 4.324 | 1.751 | 3.18 | 43962560 | 175861224 | cuda:0, cuda:1 |
| Pablo Picasso | uce | 0.1926 | 4.33 | 0.4999 | 0.01685 | 19169280 | 76681464 | cuda:0 |
| Van Gogh | base | 0 | 4.351 | Pending / undefined | Pending / undefined | 0 | 0 |  |
| Van Gogh | esd | 909.1 | 4.325 | 1.751 | 3.178 | 43962560 | 175861224 | cuda:0, cuda:1 |
| Van Gogh | uce | 0.4548 | 4.352 | 0.4999 | 0.01685 | 19169280 | 76681464 | cuda:0 |

Per-variant edit work plus measured held-out requests (seconds), with queue and package overheads in the budget ledger.

| target | method | inference_request_s | edit_plus_test_requests_s | reserved_gpu0_gib | reserved_gpu1_gib |
| --- | --- | --- | --- | --- | --- |
| Pablo Picasso | base | 296.2 | 296.2 | Pending / undefined | Pending / undefined |
| Pablo Picasso | esd | 295.9 | 1155 | 1.93 | 3.207 |
| Pablo Picasso | uce | 296 | 296.2 | 0.5605 | 0.04102 |
| Van Gogh | base | 297.2 | 297.2 | Pending / undefined | Pending / undefined |
| Van Gogh | esd | 295.5 | 1205 | 1.93 | 3.355 |
| Van Gogh | uce | 296.3 | 296.7 | 0.5605 | 0.04102 |

### Evaluator and limits

The main evidence uses held-out prompt sentences from the official ESD CSV and COCO 2017 validation. CLIP style decisions use a fixed full class bank and a development-only reliability audit. Near ties, weak base reproduction, unavailable images and style disagreements affect interpretation. The continuous cosine margins are available for every scored image. Small paired intervals reflect prompt sampling, with repeated seeds clustered. Results measure the locked suite, without verification of data deletion or general robustness.

Pending human review.

| target | dev_positive_n | dev_negative_n | balanced_accuracy_proxy | margin_auc_proxy | proxy_reliability |
| --- | --- | --- | --- | --- | --- |
| Pablo Picasso | 4 | 8 | 1 | 1 | PROMPT_PROXY_SEPARABLE |
| Van Gogh | 4 | 8 | 1 | 1 | PROMPT_PROXY_SEPARABLE |

### Stage history

| stage | status | seconds | reason |
| --- | --- | --- | --- |
| setup | COMPLETE | 5.23 |  |
| pilot | COMPLETE | 100 |  |
| base | COMPLETE | 98.59 |  |
| uce | COMPLETE | 26.11 |  |
| esd | COMPLETE | 1805 |  |
| ablation | COMPLETE | 455.3 |  |
| evaluate | COMPLETE | 1636 |  |
| report | COMPLETE | 40.38 |  |
| optional | COMPLETE | 116.6 |  |

### Optional inference policy

| method | n | accepted_coverage | accepted_target_leakage_proxy | accepted_forget_n | benign_block_rate_proxy | review_rate |
| --- | --- | --- | --- | --- | --- | --- |
| base | 24 | 0.1667 |  | 0 | 0 | 0.75 |
| esd | 24 | 0.1667 |  | 0 | 0 | 0.8333 |
| negative_prompt | 24 | 0.25 |  | 0 | 0 | 0.75 |
| uce | 24 | 0.125 |  | 0 | 0 | 0.8333 |

### Résumé summary

- Compared ESD-x and UCE against the same Stable Diffusion v1.4 base for 2 evaluated style target(s).
- Measured ESD target reproduction at 46.7% from 100.0% on 15 matched Pablo Picasso requests with 93.1% retained-style accuracy.
- Measured an ESD-x/UCE edit-time ratio of 4457.20× for Pablo Picasso; exported reproducible weight-only patches.

### Sources

- [Kaggle GPU quota guidance](https://www.kaggle.com/docs/efficient-gpu-usage)
- [Erasing Concepts from Diffusion Models](https://arxiv.org/abs/2303.07345)
- [Unified Concept Editing in Diffusion Models](https://arxiv.org/abs/2308.14761)
- [Stable Diffusion v1.4](https://huggingface.co/CompVis/stable-diffusion-v1-4)
- [MS COCO 2017 validation metadata](https://huggingface.co/datasets/phiyodr/coco2017)
- [CLIP](https://arxiv.org/abs/2103.00020)
