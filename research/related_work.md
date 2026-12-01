# Related Work: VLMs as Judges of Interior Design Image Quality

*Literature review compiled 2026-11-04. Every paper listed here was located and checked against its arXiv, proceedings, publisher or dataset page. Some details came only from abstracts or search snippets, and those are flagged as "(abstract only)" or "(unverified detail)". Numbers are as reported by the original authors unless noted otherwise.*

---

## 1. Summary

The project is only partly covered by existing work. The closest paper is **SA-BENCH / SA-IQA** (Gao et al., arXiv 2512.05098, CVPRW 2026). It benchmarks zero-shot frontier MLLMs (GPT-4o, GPT-5, Claude 3.5 Sonnet, Qwen-VL-Max, Gemini 2.5 Pro) on **AI-inpainted** interior images rated by **professional interior designers**. Zero-shot results are weak: overall SRCC is 0.30-0.39, harmony reaches about 0.5-0.6, and layout and lighting sit near zero or below. Fine-tuned 7-9B MLLMs reach SRCC about 0.81-0.86. No paper I found evaluates current frontier VLMs against **lay-person ratings of real interior-design photographs** with a proper reliability ceiling, a pairwise protocol, or a position-bias and calibration analysis. The nearest real-photo studies are small. One rates restaurant interiors (GPT-4V and Gemini Pro Vision, 9 restaurants). Another rates urban and built-environment scenes (ChatGPT, Gemini and Grok against AEC experts). The general aesthetics and IQA literature (Q-Bench, Q-Align, VisJudge-Bench, the Visual Aesthetic Benchmark and others) gives a consistent picture:

- Zero-shot MLLMs rank better than they score.
- They inflate and compress absolute scores.
- They are sensitive to the order in which images are presented.
- Fine-tuning a 3-9B model on a few thousand to about 15k labeled images closes most of the gap to humans.

Phases 2 and 3 of this project therefore fill a real gap.

---

## 2. Directly related work

### 2.1 Interior and spatial aesthetics (the closest work)

**Gao, Song, Fei, Li, Yang. "Beyond Pixels: Benchmarking and Reward-Based Assessing Framework for Visual Spatial Aesthetics" (SA-BENCH / SA-IQA).** arXiv 2512.05098, v1 Dec 2025, v2 Aug 2026. The arXiv page says CVPRW 2026; the HF card says "CVPR 2025 Workshop", so the two sources disagree. The v1 title was "SA-IQA: Redefining Image Quality Assessment for Spatial Aesthetics with Multi-Dimensional Rewards". [arXiv](https://arxiv.org/abs/2512.05098) · [HF dataset](https://huggingface.co/datasets/AliHome3D/SA-BENCH)

**Dataset construction**
- 17,753 images and 50,476 annotations.
- Real interior photos were deduplicated (DreamSim plus K-means), and objects were masked with BiRefNet.
- Qwen2.5-VL wrote the base prompts, and ChatGPT perturbed each into 9 prompts of varying quality.
- Four inpainting models produced the images: SD1.5-Inpaint, SDXL-BrushNet, FLUX-Inpaint and FLUX EasyControl.
- Each image has 1-5 ratings from up to 5 trained interior designers on four dimensions: layout, harmony, lighting and distortion.

**Zero-shot results (PLCC/SRCC)**

| Model | Overall | Harmony | Layout | Lighting | Distortion |
|---|---|---|---|---|---|
| GPT-4o | 0.312/0.298 | 0.537/0.542 | 0.017/-0.009 | | |
| GPT-5 | 0.318/0.308 | | 0.185/0.147 | -0.031/-0.054 | |
| Claude 3.5 Sonnet | 0.326/0.304 | | | -0.179/-0.197 | |
| Qwen-VL-Max | 0.362/0.359 | | | | |
| Gemini 2.5 Pro (best) | 0.414/0.393 | 0.594/0.603 | 0.246/0.181 | -0.023/-0.043 | 0.252/0.225 |

Classical and deep IQA models (MUSIQ through Q-Eval-Score) reach only 0.08-0.17 overall SRCC.

**Fine-tuned results**
- SFT of open MLLMs reaches 0.81 (mPLUG-Owl3-7B) to 0.846 (Qwen3-VL-8B) overall SRCC.
- SA-IQA (Ovis2.5-9B, full-parameter SFT with the LLM unfrozen and the ViT frozen, lr 2e-5, 3 epochs) reaches PLCC/SRCC 0.864/0.860 overall.
  - Per dimension (SRCC): layout 0.822, harmony 0.895, lighting 0.694, distortion 0.596.
  - **LoRA was far worse: 0.642/0.617.**
  - Adding 1,500 distortion samples raised distortion PLCC to 0.878.

**Downstream uses**
- **GRPO:** used as a GRPO reward for FLUX-Inpaint, where it gave a +11 pt human win rate (200 cases, 3 designers).
- **Best-of-N:** used for Best-of-4 selection, where it gave +14 pt over no filtering.

**Dataset card notes**
- Apache-2.0 license, restricted to non-commercial research use.
- Each dimension is a separate subset (distortion 2,226, harmony 6,741, layout 5,556, lighting 3,245), with train, test and full splits.
- The card provides individual scores, fractional MOS, and an integer-rounded MOS.

**Why it matters:** These are the reference numbers our Phase 1 must reproduce or beat with newer frontier models and better prompting. They also show that frontier models are blind on *lighting* and *layout* in generated interiors. I did not find any papers citing SA-BENCH yet. Semantic Scholar's citation API was rate-limited, and web searches found none.

**Yang, Mao, Wang. "Design-MLLM: A Reinforcement Alignment Framework for Verifiable and Aesthetic Interior Design."** arXiv 2603.13312, Mar 2026. [arXiv](https://arxiv.org/abs/2603.13312) MLLM interior-layout generation that applies programmatic feasibility constraints before an aesthetic reward, with group-relative optimization. One third-party review notes that the aesthetic evaluation metric partly equals the reward term itself (unverified detail). It is relevant as a design pattern: separate hard constraints from soft aesthetics.

**Yang, Wang, Mou. "Mind the Couch! Eliciting MLLM Reasoning in Interior Design via Weak-to-Strong Task Vector Injection" (DART-I).** arXiv 2608.23242, Aug 2026. [arXiv](https://arxiv.org/abs/2608.23242) The paper argues that MLLM visual encoders lose high-frequency layout and fine-grained aesthetic cues in interiors. Its fix is lightweight "weak experts" (spatial distance, colour) whose outputs are injected as residual task vectors into a frozen MLLM, with no fine-tuning. A search snippet describes a blind A/B/C study with 20 professional interior designers (unverified detail; abstract only). This is supporting evidence that SA-BENCH's poor layout and lighting scores come from perception limits, not only from prompting.

**Interior-design generation papers that use VLMs or humans as judges** (method papers, not judge validations):
- **I-Design** (Çelen et al., arXiv 2404.02838). Uses GPT-4V as a proxy rater of generated rooms on functionality, layout, colour/material and overall aesthetics, without validating it against humans. [arXiv](https://arxiv.org/abs/2404.02838)
- **FlairGPT** (arXiv 2501.04648). Uses an LLM to label layouts good or bad. In a user study its layouts scored 4.19 versus 3.82 for novice designs on a 1-5 scale. [arXiv](https://arxiv.org/abs/2501.04648)
- **iDesigner** (arXiv 2312.04326). Human pairwise wins of more than 58% against DALL-E 3 and SD-XL. [arXiv](https://arxiv.org/abs/2312.04326)
- **DiffDesign** (arXiv 2411.16301). Human study of design appeal and usability, with a win rate above 62%. [arXiv](https://arxiv.org/abs/2411.16301)
- **Chen et al. 2024, Sci. Rep. 14:3496 (ADSSFID-49 / AIDDM).** 7 professional designers gave binary judgments on 1,960 generated interiors across 8 criteria. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10861501/)

The common pattern is that the interior-generation literature uses GPT-4V-style judges **without checking them against human ratings**. That is the gap our work addresses.

### 2.2 VLMs and LLMs versus humans on built-environment, architecture and room appeal

- **"Evaluating the agreement between human preferences, GPT-4V and Gemini Pro Vision assessments: Can AI recognize what people might like?"** ScienceDirect (Computers in Human Behavior: Artificial Humans), 2025; preprint Research Square rs-4257623. [Journal](https://www.sciencedirect.com/science/article/pii/S2949882125001185) · [Preprint](https://www.researchsquare.com/article/rs-4257623/v1)
  - Design: three raters (participants, GPT-4V, Gemini) scored 9 restaurants on general preference, interior design and food, with agreement measured by ICC.
  - Results: GPT-4V reached only moderate agreement on general preference. A snippet reports ICC 0.840 for GPT-4V and 0.791 for Gemini on interior design (unverified detail).
  - The authors conclude that the ability is limited.
  - It is the closest real-photo interior study, but it is tiny (9 items) and uses old models.
- **Belaroussi, "Subjective Assessment of a Built Environment by ChatGPT, Gemini and Grok: Comparison with AEC Expert Perception."** Big Data Cogn. Comput. 9(4):100, 2025. [MDPI](https://www.mdpi.com/2504-2289/9/4/100) Compared GPT-4o, Gemini 2.0 and Grok 3 with architecture, engineering and construction experts on 4 virtual urban scenes. Models agreed on space/scale and architectural style but diverged on emotional resonance.
- **Belaroussi & Martín-Gutierrez, "Architectural Ambiance: ChatGPT Versus Human Perception."** Electronics 14(11):2184, 2025. [MDPI](https://www.mdpi.com/2079-9292/14/11/2184) ChatGPT compared with humans on enclosure, scale, style and overall feeling in urban scenes (abstract only).
- **Boys Smith & Salingaros, "AI Judging Architecture for Well-Being: LLMs Simulate Human Empathy and Predict Public Preference."** Designs 9(5):118, 2025. [MDPI](https://www.mdpi.com/2411-9660/9/5/118) Pairwise LLM comparisons of 3 pairs of architectural proposals matched public polls. The sample is very small, and the first author founded an advocacy group that commissioned the polls, a conflict of interest the paper itself declares.
- **Malekzadeh et al., "Assessing Greenspace Attractiveness with ChatGPT, Claude, and Gemini."** arXiv 2512.11827, 2025. [arXiv](https://arxiv.org/abs/2512.11827) Agreement with residents was strong for clear cases (attractive formal or unattractive informal spaces) and weak for ambiguous ones. Models over-weight visual aesthetics relative to function and safety.
- **Edwards, Tehranchi, Miller, Ahmed, "AI Judges in Design: Statistical Perspectives on Achieving Human Expert Equivalence With VLMs."** arXiv 2504.00938, 2025. [arXiv](https://arxiv.org/abs/2504.00938)
  - Provides a statistical framework for testing whether an AI judge is equivalent to experts, benchmarked against trained novices.
  - The best judge used text plus image in-context examples with reasoning. It reached expert-equivalence on uniqueness and drawing quality and matched or beat novices on all metrics.
  - **Its framework is directly reusable for us**, with "is the VLM as good as an extra human rater?" as the test.
- **Real-estate and listing photos.** These are not VLM-judge studies, but they show what drives appeal.
  - Zhang, Lee, Singh, Srinivasan, "What Makes a Good Image? Airbnb Demand Analytics Leveraging Interpretable Image Features," *Management Science* 2021. Verified professional photos raised occupancy by 8.98%. [INFORMS](https://pubsonline.informs.org/doi/10.1287/mnsc.2021.4175)
  - Almaas, Oust, Pollestad, "Giving Eyes to Automated Valuation Models: Computer Vision Assessment of Interior Home Condition," *J. Real Estate Finance & Economics* 2026. Uses MTurk 1-5 condition labels and a CNN (details from a search snippet). [Springer](https://link.springer.com/article/10.1007/s11146-026-10071-w)
  - Cherep et al., "Visual Persuasion: What Influences Decisions of VLMs?" ICML 2026, arXiv 2602.15278. Composition, lighting and background edits shift frontier-VLM choices. This is a warning that VLM judges reward presentation. [arXiv](https://arxiv.org/abs/2602.15278)

### 2.3 Closely analogous "VLM-as-aesthetic-judge" benchmarks in other design domains

- **VisJudge-Bench** (Xie et al., ICLR 2026, arXiv 2510.22373). [arXiv](https://arxiv.org/abs/2510.22373)
  - 3,090 expert-rated visualizations. GPT-5 has MAE 0.553 and correlation 0.428 with humans.
  - **Most models inflate scores.** The human mean is 3.13, against Qwen2.5-VL-7B 3.89, Claude 3.5 Sonnet 3.87, Gemini 2.0 Flash 3.64, GPT-4o 3.53 and GPT-5 3.36. Gemini 2.5 Pro is *conservative* (3.02). Several models pile up around 4.0.
  - VisJudge (Qwen2.5-VL-7B, GRPO plus LoRA, **only 2,163 training samples**) reaches correlation 0.687 and MAE 0.421.
  - **It is the best template for our calibration analysis and our Phase 3 data budget.**
- **Visual Aesthetic Benchmark (VAB)** (Feng et al., arXiv 2605.12684, May 2026). [arXiv](https://arxiv.org/abs/2605.12684)
  - 8 experts' score-based rankings matched their own direct comparisons poorly. **Direct ranking gave much higher inter-annotator agreement.**
  - 400 best/worst-of-set tasks (1,195 images, 10 expert judges each). The best of 20 frontier MLLMs was correct under 3 order permutations in 26.5% of tasks, versus 68.9% for humans.
  - A 35B model fine-tuned on 2,000 expert examples approached a 397B model.
- **TASTE** (Zhu et al., arXiv 2605.20731, 2026). [arXiv](https://arxiv.org/abs/2605.20731)
  - Designer-annotated, multi-criterion preference data for AI graphic design: two cohorts of 5 designers, 9 criteria, validated with Kendall's tau, majority-vote probability and Condorcet cycles.
  - Off-the-shelf VLM judges do not reach majority agreement. A small MLP head trained on TASTE narrows the gap toward the single-rater ceiling.
- **AesEval-Bench**, "Can Vision Language Models Assess Graphic Design Aesthetics?" (2026). Found only on ResearchGate, so venue and arXiv ID are unverified. [ResearchGate](https://www.researchgate.net/publication/401470688_Can_Vision_Language_Models_Assess_Graphic_Design_Aesthetics_A_Benchmark_Evaluation_and_Dataset_Perspective)
- **A³: Advertising Aesthetic Assessment** (Ji et al., CVPR 2026, arXiv 2603.24037). 30K ad images, 120K CoT instruction pairs, theory-driven hierarchical rubric. [arXiv](https://arxiv.org/abs/2603.24037)
- **"Beauty is in the AI of the beholder: MLLMs systematically overrate facial attractiveness"** (Grandas et al., arXiv 2609.02512, 2026). [arXiv](https://arxiv.org/abs/2609.02512) Pre-registered, 2,513 humans compared with Claude, Gemini, GPT and Grok. Models rate **more favourably and in a narrower range** but **track rank order well**. Individual humans agree more with other humans than with the models.

---

## 3. Datasets

Gen = AI-generated; Real = photographs.

| Dataset | Domain | Size | Rating scale / labels | Raters | Real/Gen | Availability |
|---|---|---|---|---|---|---|
| **SA-BENCH** (Gao et al. 2025) [HF](https://huggingface.co/datasets/AliHome3D/SA-BENCH) | Interior (inpainted) | 17,753 imgs / 50,476 annots; per-dimension subsets | 1-5 on layout, harmony, lighting, distortion; MOS + individual scores | 1-5 trained interior designers per image (mostly 5) | Gen (from real seeds) | Apache-2.0, non-commercial research use |
| **Houzz luxury dataset** (Poursaeed, Matera, Belongie, MVA 2018) [arXiv](https://arxiv.org/abs/1707.05489) | Interior + exterior real-estate photos | 140k Houzz interior photos (room-type labels); crowd luxury labels on a subset | 8-level *luxury* (not aesthetics), via crowdsourced comparisons/anchors | Crowd (MTurk) | Real | Released by authors (check terms; Houzz copyright) |
| **ADSSFID-49** (Chen et al., Sci. Rep. 2024) [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10861501/) | Interior | ~20-22k images, 7 styles × 7 room functions | Aesthetic 1-10 **from an automatic model (ImageReward), not humans**; style/function by designers | Designers (labels only) | Real (web) | On request from authors |
| **MMIS** (Kassab et al., arXiv 2407.05980) [arXiv](https://arxiv.org/abs/2407.05980) | Interior | ~160k images | Text + speech descriptions, style labels; no ratings | n/a | Real | CC BY-SA 4.0 (paper) |
| **Architectural interior styles** (Zenodo 8327806) [Zenodo](https://zenodo.org/records/8327806) | Interior (Houzz-sourced) | ~11.5k images (sample set ~1.6k) | Style labels only | n/a | Real | Zenodo (check license) |
| **Kaggle Interior Design Images & Metadata** [Kaggle](https://www.kaggle.com/datasets/galinakg/interior-design-images-and-metadata) | Interior (Pinterest) | n/a | Room type/style | n/a | Real | Kaggle (copyright unclear) |
| **Coburn et al. 2020 stimuli** [PDF](https://neuroaesthetics.med.upenn.edu/assets/user-content/documents/publications/coburn-vartanian-kenett-nadal-hartung-hayn-leichsenring-navarrete-gonzalez-mora-chatterjee-2020-01.pdf) | Interior architecture | ~200 interiors (exact count unverified) | Many psychological scales → coherence/fascination/hominess | Lab participants + fMRI n=18 | Real | Ask authors |
| **Tawil, Ascone, Kühn 2022** [Frontiers](https://www.frontiersin.org/articles/10.3389/fpsyg.2022.933344) | Living rooms | 20 controlled renders | Aesthetic + stress ratings | 198 online | Rendered | Ask authors |
| **Building exteriors perception** (Liang et al., Building & Environment 2024) [PDF](https://ual.sg/publication/2024-bae-building/2024-bae-building.pdf) | Exteriors | 250k images, 1,200 rated | 6 attributes via pairwise | Crowd | Real | Check paper |
| **Facade aesthetics** (ScienceDirect 2026) [link](https://www.sciencedirect.com/science/article/pii/S2590123026022620) | Facades | 1,300 images, 77,600 evaluations | Expert aesthetic labels | 388 architects/urban designers | Real | Unknown |
| **AVA** (Murray et al., CVPR 2012) | General photos | ~250k | 1-10 histograms | ~200 per image (DPChallenge) | Real | Public |
| **AADB** (Kong et al., ECCV 2016) [arXiv](https://arxiv.org/abs/1606.01621) | General | 10k | Overall + 11 attributes, rater IDs | 5 per image | Real | Public |
| **PARA** (Yang et al., CVPR 2022) [CVF](https://openaccess.thecvf.com/content/CVPR2022/html/Yang_Personalized_Image_Aesthetics_Assessment_With_Rich_Attributes_CVPR_2022_paper.html) | General | 31,220 | Aesthetics + 9 image attrs + 4 subjective attrs; rater personality/demographics | 438 raters total | Real | Public (registration) |
| **EVA** (Kang et al., ACM MM 2020) | General | ~4k | Aesthetics + attributes | 30+ per image | Real | Public |
| **KonIQ-10k** (Hosu et al., TIP 2020) [arXiv](https://arxiv.org/abs/1910.06180) | Technical quality | 10,073 | 1-5 ACR → MOS | 120 per image, 1,459 workers | Real | Public |
| **RealQA** (Li et al., arXiv 2503.06141) [arXiv](https://arxiv.org/abs/2503.06141) | UGC quality + aesthetics | 14,715 | 10 fine-grained attributes | n/a | Real | Check paper |
| **ArtiMuse-10K** (Cao et al., CVPR 2026, arXiv 2507.14533) [arXiv](https://arxiv.org/abs/2507.14533) | Photos/art | 10k | Overall + 8 attribute critiques | Experts | Real | Announced |
| **AGIQA-3K** [arXiv](https://arxiv.org/abs/2306.04717) / **AIGIQA-20K** [arXiv](https://arxiv.org/abs/2404.03407) | AIGC | 2,982 / 20,000 | MOS perception + alignment | ~21 subjects (20K) | Gen | Public |
| **Q-Eval-100K** [arXiv](https://arxiv.org/abs/2503.02357) | AIGC img+video | 100k (60k img) | Quality + alignment MOS, 960k annots | Crowd | Gen | Public |
| **HPDv2/HPDv3** (HPSv2/v3) [arXiv](https://arxiv.org/abs/2508.03789) | T2I preference | v3: 1.08M pairs, 1.17M comparisons | Pairwise | Crowd | Gen+Real | Public |
| **MHP** (MPS, CVPR 2024) [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_Learning_Multi-Dimensional_Human_Preference_for_Text-to-Image_Generation_CVPR_2024_paper.html) | T2I | 607k images, 918k choices | Pairwise on aesthetics, alignment, detail, overall | Crowd | Gen | Announced |
| **VisionReward data** [arXiv](https://arxiv.org/abs/2412.21059) | T2I/T2V | 81k samples, 5M binary annots | Checklist yes/no | Crowd | Gen | Public (GitHub) |
| **VisJudge-Bench** [arXiv](https://arxiv.org/abs/2510.22373) | Visualizations | 3,090 | 1-5 multi-dim | Experts | Real/rendered | Public |
| **VAB** [arXiv](https://arxiv.org/abs/2605.12684) | Art/photo/illustration | 400 tasks, 1,195 imgs | Best/worst-of-set | 10 experts per task | Real | Check paper |
| **DEAR** [arXiv](https://arxiv.org/abs/2512.05209) | Photo renderings (FiveK; has interior subset) | n/a | Pairwise | ~25 per pair | Real (edited) | Check paper |

**Key finding:** No public dataset of **real interior-design photographs with human 1-5 aesthetic ratings from many lay raters** was found. ADSSFID-49 uses machine scores, the Houzz set labels luxury rather than beauty, and the style datasets have no ratings. The Phase 2 dataset would be a first.

---

## 4. MLLM aesthetics/IQA methods and findings relevant to our evaluation design

### 4.1 Foundational benchmarks and models

- **Q-Bench** (Wu et al., ICLR 2024, arXiv 2309.14181). [arXiv](https://arxiv.org/abs/2309.14181) Introduced zero-shot MLLM quality scoring with a **softmax over the logits of "good" and "poor"** after the prompt "Rate the quality of the image". This correlates better than taking the argmax text answer. Models score best with their own most frequent tokens.
- **Q-Align** (Wu et al., ICML 2024, arXiv 2312.17090). [arXiv](https://arxiv.org/abs/2312.17090)
  - **Method:** Train on 5 text levels (bad, poor, fair, good, excellent). At inference the score is S = Σ i · softmax(logit_level_i) over i=1..5. Base model mPLUG-Owl2, 2 epochs.
  - **Results (SRCC/PLCC):** KonIQ 0.940/0.941, SPAQ 0.930/0.933, AVA 0.822/0.817.
  - **Levels beat direct numeric-score training by about 10% out of distribution.** Using 10-20% of the data already matches the previous state of the art.
- **Q-Instruct** (CVPR 2024, arXiv 2311.06783) and **Co-Instruct** (ECCV 2024, arXiv 2402.16641). [arXiv](https://arxiv.org/abs/2402.16641) Low-level instruction tuning. Co-Instruct-562K teaches **multi-image comparison**, distilled partly from GPT-4V as teacher, and outperforms its GPT-4V teacher on comparison benchmarks (MICBench). Without comparative data, accuracy drops sharply.
- **DepictQA** (You et al., ECCV 2024, arXiv 2312.08962) and **DepictQA-Wild** (arXiv 2405.18842). Language-based quality description and comparison. [arXiv](https://arxiv.org/abs/2405.18842)
- **VisualCritic** (Huang et al., arXiv 2403.12806). Cross-dataset MOS and attribute scoring for both photos and AIGC. [arXiv](https://arxiv.org/abs/2403.12806)
- **AesBench** (Huang et al., arXiv 2401.08276). [arXiv](https://arxiv.org/abs/2401.08276) · [GitHub](https://github.com/yipoh/AesBench) 2,800 expert-labeled images testing perception, empathy, assessment and interpretation. Its conclusion: "MLLMs only possess rudimentary aesthetic perception". GPT-4V scored about 72% on perception.
- **UNIAA** (Zhou et al., arXiv 2404.09619) and **AesExpert** (Huang et al., arXiv 2404.09624; AesMMIT 409K instructions; LLaVA-1.5 and mPLUG-Owl2 fine-tunes). Both beat GPT-4V on aesthetic perception. UNIAA scores with softmax pooling over rating-word logits. [UNIAA](https://arxiv.org/abs/2404.09619) · [AesExpert](https://arxiv.org/abs/2404.09624)
- **MLLM-as-a-Judge** (Chen et al., ICML 2024 oral, arXiv 2402.04788). [arXiv](https://arxiv.org/abs/2402.04788) Across scoring, pair comparison and batch ranking, **pair comparison was the most human-like, while scoring and batch ranking diverged significantly**. Biases, hallucination and inconsistency persist even in GPT-4V.

### 4.2 Recent (2025-2026) aesthetics- and IQA-specific MLLM work

- **ArtiMuse** (Cao et al., CVPR 2026, arXiv 2507.14533). [arXiv](https://arxiv.org/abs/2507.14533) Joint score plus 8-attribute critique. AVA SRCC 0.827, against **zero-shot GPT-4o 0.509 and Gemini 2.0 Flash 0.474** (authors' numbers).
- **Aes-R1 / RAPO** (Liu et al., arXiv 2509.21871). [arXiv](https://arxiv.org/abs/2509.21871) CoT cold-start (AesCoT), then RL that jointly optimizes **absolute score regression and relative ranking**. Gives +47.9% PLCC and +34.8% SRCC over the backbone, and generalizes with limited supervision. A snippet puts zero-shot GPT-4o at about 0.49 SRCC on AVA in their table.
- **"Multimodal LLMs Can Reason about Aesthetics in Zero-Shot" (ArtCoT)** (Jiang & Chen, ACM MM 2025, arXiv 2501.09012). [arXiv](https://arxiv.org/abs/2501.09012)
  - **Free-form aesthetic reasoning makes MLLMs hallucinate** subjective, unsupported interpretations.
  - Evidence-grounded, objective step-by-step reasoning (ArtCoT) improves human alignment.
  - A snippet shows GPT-4o at about 0.40 zero-shot, little change with plain CoT, and about 0.63 with ArtCoT (unverified detail).
- **"Feed the Panel Dimensions, Not Verdicts: Rubric-Decomposed Fusion of VLM Aesthetic Judges"** (Jadhav, Beriwala, Kim, arXiv 2609.27110, Sep 2026). [arXiv](https://arxiv.org/abs/2609.27110)
  - Ensembling holistic verdicts across VLMs does **not** beat the best single judge.
  - Having each VLM score a fixed **5-dimension human rubric**, then fusing the dimension scores across model families with a learned out-of-fold combiner, beats the best single VLM on EVA (about +0.07-0.10 SRCC). It ties on PARA.
  - Needs a few hundred labels that do not transfer across datasets, and about 4.8× the API calls.
  - **Directly applicable to our multi-dimension prompts.**
- **"VLM Judges Can Rank but Cannot Score"** (Kumar et al., arXiv 2604.25235, 2026). [arXiv](https://arxiv.org/abs/2604.25235) Conformal intervals built from score-token log-probabilities cover about 40% of the score range on aesthetics. Judges reach high rank correlation while their absolute scores stay uninformative.
- **EvoQuality** (Wen et al., ICLR 2026, arXiv 2509.25787). [arXiv](https://arxiv.org/abs/2509.25787)
  - Self-supervised: the VLM makes pairwise comparisons, majority voting turns them into pseudo-rankings, and these become fidelity rewards optimized with GRPO.
  - **+31.8% zero-shot PLCC** for Qwen2.5-VL-7B (0.615→0.770 weighted). Competitive with supervised IQA models on 5 of 7 benchmarks.
  - It can amplify the backbone's own biases.
- **Q-Insight** (Li et al., NeurIPS 2025, arXiv 2503.22679). GRPO on Qwen2.5-VL-7B with score regression plus degradation perception, needing little labeled data. KonIQ PLCC/SRCC about 0.93, and it shows zero-shot comparison reasoning. [arXiv](https://arxiv.org/abs/2503.22679) · [GitHub](https://github.com/bytedance/Q-Insight)
- **VisualQuality-R1** (Wu et al., NeurIPS 2025, arXiv 2505.14460). [arXiv](https://arxiv.org/abs/2505.14460) **RL-to-rank**: GRPO samples several scores per image of a pair, a Thurstone model gives the preference probability, and a continuous fidelity reward is applied. It beats Q-Insight and allows multi-dataset training without re-aligning perceptual scales.
- **DeQA-Score** (You et al., CVPR 2025, arXiv 2501.11561). [arXiv](https://arxiv.org/abs/2501.11561) Discretizes the **full human score distribution** into a soft label instead of a one-hot MOS, with a fidelity loss. Improves PLCC in and out of distribution and predicts distributions that match human annotations.
- **Compare2Score** (Zhu et al., NeurIPS 2024 spotlight, arXiv 2405.19298). [arXiv](https://arxiv.org/abs/2405.19298) Trains an LMM on within-dataset pairwise comparisons. At inference it compares the test image against **anchor images** and converts the preference probabilities to a score via MAP. **The probability-to-score conversion also improves zero-shot general LMMs.**
- **"Next Token Is Enough" / RealQA** (Li et al., arXiv 2503.06141). Predicting the score as next-token text with 2 extra significant digits reaches state of the art, and CoT over fine-grained attributes helps. [arXiv](https://arxiv.org/abs/2503.06141)
- **"Reasoning as Representation" / RALI** (Zhao et al., ICLR 2026 oral, arXiv 2510.11369). [arXiv](https://arxiv.org/abs/2510.11369) RL reasoning helps IQA mainly by mapping images to compact, domain-general text representations. RALI distills that with contrastive learning and matches reasoning models at under 5% of the parameters and inference cost.
- **"Can MLLMs Critique Like Humans?"** (Ghiasvand et al., arXiv 2606.29689). [arXiv](https://arxiv.org/abs/2606.29689) Across 1,227 r/photocritique posts, MLLM critiques are comprehensive while humans are selective. LLM-judge preferences over the same pairs vary from 9% to 81%, so **never use an LLM judge to grade another LLM's aesthetic rationale without human checks**.
- **AesBiasBench** (Li et al., EMNLP 2025, arXiv 2509.11620). [arXiv](https://arxiv.org/abs/2509.11620) Across 19 MLLMs, smaller models show more demographic stereotype bias in personalized aesthetics. **Adding identity information to prompts makes bias worse.**
- **Personalization:** Abe, Daikoku, Kuniyoshi, arXiv 2605.14761 (2026). LLM interviews plus semantic features predict an individual's ratings with error smaller than that person's own test-retest variability. [arXiv](https://arxiv.org/abs/2605.14761)

### 4.3 Reward models for image generation (baselines for Phase 1/2)

- **ImageReward** (Xu et al., NeurIPS 2023, arXiv 2304.05977), **PickScore** (Kirstain et al., NeurIPS 2023, arXiv 2305.01569) and **HPSv2** (Wu et al., arXiv 2306.09341). CLIP/BLIP-based preference scorers.
- **MPS** (Zhang et al., CVPR 2024). Multi-dimensional (aesthetics, alignment, detail, overall) preference scorer. [CVF](https://openaccess.thecvf.com/content/CVPR2024/html/Zhang_Learning_Multi-Dimensional_Human_Preference_for_Text-to-Image_Generation_CVPR_2024_paper.html)
- **HPSv3** (Ma et al., ICCV 2025, arXiv 2508.03789). Qwen2-VL-7B backbone with an uncertainty-aware RankNet loss. HPDv3 accuracy 76.9 versus 65.6 for PickScore. [arXiv](https://arxiv.org/abs/2508.03789) · [GitHub](https://github.com/ModelTC/HPSv3)
- **VisionReward** (Xu et al., AAAI 2026, arXiv 2412.21059). Interpretable **checklist of binary questions**, each answered by a VLM, combined by linear regression. Good for rubric-style interior judging. [arXiv](https://arxiv.org/abs/2412.21059)
- **UnifiedReward-Think** (NeurIPS 2025, arXiv 2505.03318). Cold start on GPT-4o-distilled CoT, then rejection sampling, then GRPO. Long CoT improves reward accuracy. [arXiv](https://arxiv.org/abs/2505.03318)
- **OmniQuality-R** (Lu et al., arXiv 2510.10609). CoT SFT, then GRPO with a **Gaussian reward for continuous scores**, plus std filtering and entropy gating, covering aesthetics, technical quality and alignment. [arXiv](https://arxiv.org/abs/2510.10609)

### 4.4 Synthesis: what the literature says about our evaluation questions

| Question | Evidence | Implication |
|---|---|---|
| Zero-shot MLLM vs human correlation | AVA: GPT-4o SRCC about 0.49-0.51; SA-BENCH overall 0.30-0.39 (Gemini 2.5 Pro best); VisJudge GPT-5 0.43; AesBench "rudimentary" | Expect overall SRCC about 0.3-0.5 zero-shot; much lower on lighting and layout |
| Absolute vs pairwise | MLLM-as-a-Judge: pairwise most human-like; "Can rank but cannot score"; facial attractiveness study: rank tracked but absolute inflated; VAB: experts agree more under direct ranking | Report both, and expect pairwise and SRCC to look better than QWK or MAE |
| Position bias | Order swap reverses 45.5-60.9% of verdicts for image-editing judges (arXiv 2610.01670); CVPR 2025 study (Tian et al.) shows multi-image LVLMs change answers with image order; VAB requires consistency across 3 permutations | Always run both orders; report consistency and "consistent accuracy" |
| Calibration / generosity | VisJudge-Bench: rightward shift and pile-up at 4; facial attractiveness study: higher and narrower; Gemini 2.5 Pro is conservative | Report mean bias and a score histogram per model; fit a monotone calibration on train |
| Logit-weighted scores | Q-Bench, Q-Align, UNIAA, G-Eval (Liu et al., arXiv 2303.16634), Compare2Score | Use expected score from level-token probabilities where logprobs exist; otherwise average N samples |
| CoT | ArtCoT: free CoT hallucinates and evidence-based CoT helps; fine-grained perception papers find CoT can hurt | Test no-CoT, structured evidence-first CoT, and score-only as separate conditions |
| Few-shot anchors | Compare2Score anchors; AI Judges in Design (image+text ICL best); FewMMBench (arXiv 2602.21854): few-shot gains often small | Try 1 anchor per score level from the train split; measure, don't assume |
| Rubric decomposition | Feed the Panel (+0.07-0.10 SRCC); VisionReward checklists | Score per dimension, then learn the fusion |

---

## 5. Fine-tuning approaches for Phase 3

### 5.1 What worked, ranked by evidence relevant to us

1. **Full-parameter SFT on level tokens or score tokens with a 7-9B MLLM.** On SA-BENCH itself this gave overall SRCC 0.81-0.86. Ovis2.5-9B was best, and Qwen3-VL-8B reached 0.846. **Full FT beat LoRA by a wide margin (0.860 vs 0.617)** in that paper. The LoRA hyperparameters there may not be optimal, so treat this as a warning rather than a law.
2. **Q-Align-style discrete levels with probability-weighted inference.** Better out-of-distribution transfer than training on raw numbers, and 10-20% of the data already gives near state-of-the-art results.
3. **Distribution-aware labels (DeQA-Score).** Use the per-rater histogram, which SA-BENCH and our Phase 2 data both provide, as a soft target. This preserves rater disagreement, which is large for interiors (see §6).
4. **GRPO / RL after SFT:**
   - **Ranking rewards:** VisualQuality-R1 (Thurstone fidelity reward on pairs), Aes-R1/RAPO (joint absolute plus relative).
   - **Regression rewards:** Q-Insight (score plus degradation), OmniQuality-R (Gaussian reward).
   - **Small-data evidence:** VisJudge got large gains from GRPO plus LoRA on Qwen2.5-VL-7B with **2,163 samples**.
   - **Self-supervised (EvoQuality):** pairwise self-voting needs no labels, which suits a large pool of *unlabeled* real interior photos.
5. **Distillation from frontier models.** Co-Instruct exceeded its GPT-4V teacher on comparisons, and UnifiedReward-Think distills GPT-4o CoT. Use frontier rationales for format and coverage only, and keep human scores as the target. Frontier VLMs score poorly on SA-BENCH, so distilling their *scores* would cap performance at their level.
6. **Lightweight heads.**
   - HumanAesExpert: LM head plus regression head plus expert sub-dimension head, fused by MetaVoter.
   - TASTE: a small MLP on frozen features narrows the gap to the single-rater ceiling.
   - RALI: about 5% of the compute of reasoning models.
   - These are good, cheap baselines that a fine-tuned VLM must beat.

### 5.2 Base-model choices seen in the literature

| Model | Used for |
|---|---|
| Qwen2.5-VL-7B | Q-Insight, VisualQuality-R1, EvoQuality, VisJudge |
| Qwen2.5-VL-3B | VisJudge ablations |
| Qwen2-VL-7B | HPSv3; LoRA in RealQA |
| Qwen3-VL-8B | A³ (per snippet); SA-BENCH SFT |
| Ovis2.5-9B | SA-IQA |
| mPLUG-Owl2 | Q-Align, AesExpert |
| InternVL3-8B | VisJudge ablations |

I found no interior-specific work with ≤4B models. Testing Qwen3-VL-2B/4B, Qwen2.5-VL-3B and Gemma 3 4B would itself be a contribution.

### 5.3 Data budget heuristics from the literature

- About 2k expert examples gave large gains for VisJudge (7B) and VAB (35B).
- About 14k training images (the SA-BENCH train split) gave SRCC 0.85+.
- Q-Align: 10-20% of KonIQ or AVA was enough to approach state of the art.
- Feed-the-Panel fusion needed only a few hundred labels.

---

## 6. Human rating study design guidance for Phase 2

### What psychology and architecture research says humans value in interiors

- **Coburn et al. 2020** (*Cortex* 126:217-241). [PDF](https://neuroaesthetics.med.upenn.edu/assets/user-content/documents/publications/coburn-vartanian-kenett-nadal-hartung-hayn-leichsenring-navarrete-gonzalez-mora-chatterjee-2020-01.pdf)
  - Three components, **coherence, fascination and hominess**, explain about 90% of the variance in ratings of interiors, and they replicated in a second sample.
  - Hominess is specific to interiors.
  - A follow-up found that design students weight coherence, while lay groups also weight hominess and fascination.
  - **Recommendation:** add short items for these three alongside overall appeal.
- **Vessel, Maurer, Denker, Starr 2018** (*Cognition* 179:121-131). [MPG](https://pure.mpg.de/pubman/item/item_2604469_2) Shared taste is high for faces and landscapes but **low for interior and exterior architecture**, where individual differences dominate.
  - Mean ratings will have a lower ceiling.
  - More raters are needed per image.
  - Phase 2 must report the inter-rater ceiling, because a VLM cannot be expected to correlate with the MOS better than humans correlate with each other.
- **Gifford et al. 2000** (*Environment and Behavior* 32(2):163-187). Architects' and laypersons' aesthetic evaluations are largely unrelated, because they draw on different features. **Record rater expertise** and analyse designers separately from lay raters. This also explains why SA-BENCH (designer raters) may not transfer to lay ratings.
- **Vartanian et al. 2013** (*PNAS* 110 Suppl 2:10446-53). Curvilinear rooms are judged more beautiful, and pleasantness explains about 60% of beauty variance. [PubMed](https://pubmed.ncbi.nlm.nih.gov/23754408/) **Tawil, Ascone, Kühn 2022.** The curvature effect is small for aesthetics (η²g 1-2%), larger for stress, and depends on style and sex; it does not appear in VR. [Frontiers](https://www.frontiersin.org/articles/10.3389/fpsyg.2022.933344) **Pohlmann et al. 2025** (Sci. Rep., DOI 10.1038/s41598-025-23543-5) studies form and style preference through interactive room design. [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12518833/)
- **Neuroarchitecture / EEG.** CNN-LSTM on ERP data classifies preferred versus non-preferred spaces (Applied Sciences 15(8):4217, 2025). [MDPI](https://mdpi.com/2076-3417/15/8/4217) There is also a systematic review of VR+EEG in architecture (J. Building Engineering 2024; 19 studies). These are useful only as context: preference is measurable but noisy at the single-trial level.
- **Real-estate economics.** What a photo *shows* (room type, extent of interior design) matters more for Airbnb demand than photographic clarity or brightness (Image features and demand in the sharing economy, *IJRM* 2023). [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0167811623000174) Professional photography still raises demand (Zhang et al. 2021). **Photographic quality and design quality are confounded**, so measure them separately.

### Concrete protocol recommendations

1. **Scale:** a 1-5 absolute category rating (ACR) with labelled anchors (ITU-T P.910 style). [ITU](https://www.itu.int/dms_pubrec/itu-t/rec/p/T-REC-P.910-202310-I!!TOC-HTM-E.htm) Show 1-2 example images per level at onboarding, as SA-BENCH did.
2. **Items per image (keep it short):**
   - (a) overall design appeal (primary);
   - (b) "I would like to live or spend time here" (approach);
   - (c) coherence, hominess and fascination;
   - (d) **photo quality** (separate from design);
   - optionally (e) SA-BENCH dimensions (layout, harmony, lighting) for cross-dataset comparability.
3. **Raters per image:** aim for **≥15-20** for the primary item. Standards and fine-MOS AIGC datasets cite "more than 15" (BT.500 style), KonIQ used 120, and AADB only 5. Low shared taste for interiors argues for the high end. Pilot about 50 images with about 30 raters, compute split-half reliability with the Spearman-Brown correction, and pick k so the projected reliability is ≥0.8 (KonIQ and the Spearman-Brown literature both use this approach).
4. **Reliability reporting:**
   - ICC(2,k) and ICC(2,1), interpreted with the Koo & Li 2016 thresholds;
   - split-half SRCC of MOS (the human ceiling);
   - **leave-one-rater-out "single human vs rest" SRCC**, which is the fair comparison for a single VLM.
   - Then use the AI Judges in Design equivalence framework: is the VLM within the spread of individual humans?
5. **Pairwise subset:** forced-choice pairwise comparison has the lowest measurement variance (Mantiuk, Tomaszewska, Mantiuk 2012, CGF). [PDF](https://www.cl.cam.ac.uk/~rkm38/pdfs/mantiuk12cfms.pdf) VAB found that experts agree more under direct ranking. Collect a few hundred pairs (or best/worst-of-4 sets) on a subset, then compare ACR-derived and pairwise-derived rankings.
6. **Quality control:** use gold and attention-check images, repeated images (intra-rater test-retest), minimum viewing time and outlier screening (BT.500-style rejection). Crowdsourcing work for aesthetic appeal (Redi & Povoa 2014, "Crowdsourcing for Rating Image Aesthetic Appeal: Better a Paid or a Volunteer Crowd?") discusses exclusion rates. [ResearchGate](https://www.researchgate.net/publication/267751508_Crowdsourcing_for_Rating_Image_Aesthetic_Appeal_Better_a_Paid_or_a_Volunteer_Crowd)
7. **Rater metadata (PARA style):** age, gender, country, design expertise, housing context and a short personality or taste profile. This enables personalized analysis. Do **not** feed identity attributes to VLM prompts naively (AesBiasBench).
8. **Image sampling:** stratify by room type, style, professional versus amateur photography and expected quality, so the full 1-5 range is covered. Avoid copyright problems: Houzz and Pinterest images have unclear licenses, so prefer CC0 sources or own photos. Strip watermarks and text that could cue VLMs.
9. **Pre-register** hypotheses and metrics, as the facial attractiveness study did.

---

## 7. Gaps and how this project can be novel

1. **Real photos with lay raters.** SA-BENCH is generated and inpainted, with designer raters. No benchmark tests frontier VLMs (GPT-5.x, Gemini 2.5/3, Claude 4.x, Qwen3-VL, Gemma 3) against **lay ratings of real interior-design photos**.
2. **Cross-domain transfer.** Nobody has tested whether models tuned on generated interiors (SA-IQA, or our SA-BENCH fine-tunes) transfer to real photos, or whether designer judgments transfer to lay judgments. Gifford et al. predict they may not.
3. **Pairwise vs absolute for interiors**, with position-bias and order-consistency analysis. This exists generically (MLLM-as-a-Judge, VAB, edit-judge audits) but not for interiors.
4. **Calibration in interiors.** Score inflation has been shown for visualizations and faces but not for interiors. Comparing a raw versus calibrated SA-BENCH result is a cheap new contribution.
5. **Human ceiling and single-rater equivalence.** SA-BENCH does not report inter-rater agreement as a ceiling. Reporting "VLM vs one human vs MOS" is uncommon in this domain.
6. **Disentangling photo quality from design quality.** No interior dataset separates the two.
7. **Small (≤4B) interior judges.** None found. SA-IQA is 9B and needs full fine-tuning.
8. **Psychology-grounded dimensions** (coherence, hominess, fascination) have never been used as VLM judging rubrics.
9. **Personalization and taste heterogeneity.** Interiors have low shared taste, so a personalized judge is a natural extension that has not been done for this domain.

---

## 8. Concrete recommendations for our pipeline

### Phase 1 (SA-BENCH) — prompting and inference

- **Per-dimension prompts with operational definitions** taken from the SA-BENCH paper and card. For example, distortion covers geometric distortion, alignment and material realism; harmony covers style, colour coordination and coherence. Describe each level 1-5 in words. Each SA-BENCH dimension is a *separate image subset*, so evaluate each subset only on its own dimension.
- **Probability-weighted expected score.** Where OpenRouter exposes `logprobs` for a provider (for example, OpenAI models and some open-weight hosts), compute E[score] = Σ k · p(k) over tokens "1"-"5", renormalized. Where it does not (Anthropic models do not return logprobs; Gemini support varies by route, so check this), **sample N=5 at temperature 1 and average**, as G-Eval does. Keep a greedy temperature-0 run as well for comparison.
- **Prompt conditions to ablate:**
  - (i) score-only;
  - (ii) evidence-first structured CoT, where the model lists observed issues (objects, perspective lines, light sources, shadows) before scoring, in the ArtCoT style;
  - (iii) free CoT;
  - (iv) few-shot anchors, one train-split image per level, to test whether anchors help;
  - (v) rubric checklist of yes/no items, VisionReward style.
- **Pairwise protocol:**
  - Sample pairs from the same dimension subset, preferably the same source photo and object (SA-BENCH has 36 variants per seed), stratified by |ΔMOS| (e.g. <0.5, 0.5-1, 1-2, >2).
  - **Query both orders**, and also try a "single composite image" layout versus two separate images.
  - Allow a "tie" option and evaluate with and without it.
  - Report accuracy per ΔMOS bin, **position consistency** (same winner in both orders), first-slot preference rate, and accuracy counted only when consistent.
  - Optionally convert pairwise outcomes to scores via Bradley-Terry or Thurstone (or Compare2Score-style anchors) and correlate those with MOS.
- **Rubric fusion:** following Feed-the-Panel, collect per-dimension scores from 2-3 model families and fit an out-of-fold ridge or logistic combiner on the SA-BENCH train split.

### Metrics

- SRCC and KRCC (primary); PLCC both raw and after the standard 4- or 5-parameter logistic mapping (VQEG convention).
- QWK on the rounded MOS (`_score_mos_int`).
- MAE/RMSE before and after **monotone (isotonic) or linear calibration** fitted on the train split and tested on the test split.
- **Mean bias** (model mean minus human mean) and score histograms per model, to detect inflation and pile-up at 4.
- Bootstrap 95% CIs; Williams or Steiger test, or a paired bootstrap, for model-vs-model correlation differences.
- **Human ceiling:** split-half MOS SRCC, and single-rater-vs-rest SRCC from the individual `_score_*` columns. Many rows have fewer than 5 ratings, so restrict to images with ≥4 raters for the ceiling.
- For pairwise: accuracy, consistency, and Cohen's kappa against the human-preferred side.
- Track cost and latency per 1k images.

### Baselines

1. Constant and random predictors, plus a "predict the generator model's mean" baseline. The `model` column exists, and generator identity may explain a lot of variance.
2. Classical/learned IQA and IAA:
   - MUSIQ, LIQE, Q-Align/OneAlign (zero-shot), DeQA-Score;
   - LAION aesthetic predictor (CLIP+MLP);
   - ImageReward, PickScore, HPSv2/HPSv3, MPS, VisionReward.
3. The published SA-BENCH zero-shot rows (GPT-4o, GPT-5, Claude 3.5 Sonnet, Qwen-VL-Max, Gemini 2.5 Pro), and SA-IQA and the released `sa-iqa-prompt4` model mentioned on the HF card, if weights are available.
4. Linear probe or MLP on frozen CLIP/SigLIP/DINOv2 features trained on the SA-BENCH train split. This is a cheap floor for Phase 3, per TASTE and RALI.

### Phase 2 and Phase 3 hooks

- Reuse the identical prompts and metrics on the real-photo set, so the generated-vs-real comparison is clean.
- Phase 3 ladder:
  1. Frozen features + MLP;
  2. Q-Align level-token SFT on Qwen2.5-VL-3B and Qwen3-VL-4B/8B, LoRA vs full FT;
  3. DeQA soft labels from individual ratings;
  4. GRPO with a Thurstone pairwise fidelity reward plus Gaussian absolute reward (RAPO / VisualQuality-R1 style);
  5. EvoQuality-style self-voting on unlabeled real interiors.
- Train on SA-BENCH alone and on SA-BENCH plus Phase 2, and evaluate on held-out real photos.

---

## 9. References

### Interior / architecture / built-environment judging
1. Gao Y., Song J., Fei Y., Li G., Yang R. *Beyond Pixels: Benchmarking and Reward-Based Assessing Framework for Visual Spatial Aesthetics* (SA-BENCH/SA-IQA). arXiv 2512.05098, 2025; CVPRW 2026. https://arxiv.org/abs/2512.05098 · https://huggingface.co/datasets/AliHome3D/SA-BENCH
2. Yang Y., Mao X., Wang J. *Design-MLLM: A Reinforcement Alignment Framework for Verifiable and Aesthetic Interior Design.* arXiv 2603.13312, 2026. https://arxiv.org/abs/2603.13312
3. Yang Y., Wang J., Mou L. *Mind the Couch! Eliciting MLLM Reasoning in Interior Design via Weak-to-Strong Task Vector Injection.* arXiv 2608.23242, 2026. https://arxiv.org/abs/2608.23242
4. Çelen A. et al. *I-Design: Personalized LLM Interior Designer.* arXiv 2404.02838, 2024. https://arxiv.org/abs/2404.02838
5. *FlairGPT: Repurposing LLMs for Interior Designs.* arXiv 2501.04648, 2025. https://arxiv.org/abs/2501.04648
6. *iDesigner: A High-Resolution and Complex-Prompt Following Text-to-Image Diffusion Model for Interior Design.* arXiv 2312.04326, 2023. https://arxiv.org/abs/2312.04326
7. *DiffDesign: Controllable Diffusion with Meta Prior for Efficient Interior Design Generation.* arXiv 2411.16301, 2024. https://arxiv.org/abs/2411.16301
8. Chen J., Shao Z., Zheng X., Zhang K., Yin J. *Integrating aesthetics and efficiency: AI-driven diffusion models for visually pleasing interior design generation.* Sci. Rep. 14:3496, 2024. https://pmc.ncbi.nlm.nih.gov/articles/PMC10861501/
9. *Evaluating the agreement between human preferences, GPT-4V and Gemini Pro Vision assessments: Can AI recognize what people might like?* 2025. https://www.sciencedirect.com/science/article/pii/S2949882125001185 (preprint https://www.researchsquare.com/article/rs-4257623/v1)
10. Belaroussi R. *Subjective Assessment of a Built Environment by ChatGPT, Gemini and Grok: Comparison with AEC Expert Perception.* BDCC 9(4):100, 2025. https://www.mdpi.com/2504-2289/9/4/100
11. Belaroussi R., Martín-Gutierrez J. *Architectural Ambiance: ChatGPT Versus Human Perception.* Electronics 14(11):2184, 2025. https://www.mdpi.com/2079-9292/14/11/2184
12. Boys Smith N., Salingaros N. *AI Judging Architecture for Well-Being: LLMs Simulate Human Empathy and Predict Public Preference.* Designs 9(5):118, 2025. https://www.mdpi.com/2411-9660/9/5/118
13. Malekzadeh M. et al. *Assessing Greenspace Attractiveness with ChatGPT, Claude, and Gemini.* arXiv 2512.11827, 2025. https://arxiv.org/abs/2512.11827
14. Edwards K.M., Tehranchi F., Miller S.R., Ahmed F. *AI Judges in Design: Statistical Perspectives on Achieving Human Expert Equivalence With VLMs.* arXiv 2504.00938, 2025. https://arxiv.org/abs/2504.00938
15. Poursaeed O., Matera T., Belongie S. *Vision-based Real Estate Price Estimation.* Machine Vision and Applications 29:667-676, 2018. https://arxiv.org/abs/1707.05489
16. Zhang S., Lee D., Singh P.V., Srinivasan K. *What Makes a Good Image? Airbnb Demand Analytics Leveraging Interpretable Image Features.* Management Science, 2021. https://pubsonline.informs.org/doi/10.1287/mnsc.2021.4175
17. *Image features and demand in the sharing economy: A study of Airbnb.* IJRM, 2023. https://www.sciencedirect.com/science/article/abs/pii/S0167811623000174
18. Almaas V., Oust A., Pollestad A.J. *Giving Eyes to Automated Valuation Models: Computer Vision Assessment of Interior Home Condition.* J. Real Estate Finance & Economics, 2026. https://link.springer.com/article/10.1007/s11146-026-10071-w
19. Cherep M., M R P., Maes P., Singh N. *Visual Persuasion: What Influences Decisions of Vision-Language Models?* ICML 2026, arXiv 2602.15278. https://arxiv.org/abs/2602.15278
20. Kassab H. et al. *MMIS: Multimodal Dataset for Interior Scene Visual Generation and Recognition.* arXiv 2407.05980, 2024. https://arxiv.org/abs/2407.05980
21. *Architectural interior styles dataset.* Zenodo 8327806. https://zenodo.org/records/8327806
22. *Evaluating human perception of building exteriors using street view imagery.* Building and Environment, 2024. https://ual.sg/publication/2024-bae-building/2024-bae-building.pdf
23. *Evaluating the aesthetic quality of urban façades with deep learning approaches.* 2026. https://www.sciencedirect.com/science/article/pii/S2590123026022620

### Design-domain VLM-judge benchmarks
24. Xie Y. et al. *VisJudge-Bench: Aesthetics and Quality Assessment of Visualizations.* ICLR 2026, arXiv 2510.22373. https://arxiv.org/abs/2510.22373
25. Feng Y. et al. *Visual Aesthetic Benchmark: Can Frontier Models Judge Beauty?* arXiv 2605.12684, 2026. https://arxiv.org/abs/2605.12684
26. Zhu H. et al. *TASTE: A Designer-Annotated Multi-Dimensional Preference Dataset for AI-Generated Graphic Design.* arXiv 2605.20731, 2026. https://arxiv.org/abs/2605.20731
27. *Can Vision Language Models Assess Graphic Design Aesthetics? (AesEval-Bench).* 2026 (ResearchGate; venue unverified). https://www.researchgate.net/publication/401470688
28. Ji K. et al. *A³: Towards Advertising Aesthetic Assessment.* CVPR 2026, arXiv 2603.24037. https://arxiv.org/abs/2603.24037
29. Grandas S. et al. *Beauty is in the AI of the beholder: MLLMs systematically overrate facial attractiveness.* arXiv 2609.02512, 2026. https://arxiv.org/abs/2609.02512

### MLLM IQA/IAA and judging methodology
30. Wu H. et al. *Q-Bench.* ICLR 2024, arXiv 2309.14181. https://arxiv.org/abs/2309.14181
31. Wu H. et al. *Q-Align: Teaching LMMs for Visual Scoring via Discrete Text-Defined Levels.* ICML 2024, arXiv 2312.17090. https://arxiv.org/abs/2312.17090
32. Wu H. et al. *Q-Instruct.* CVPR 2024, arXiv 2311.06783. https://arxiv.org/abs/2311.06783
33. Wu H. et al. *Towards Open-ended Visual Quality Comparison (Co-Instruct).* ECCV 2024, arXiv 2402.16641. https://arxiv.org/abs/2402.16641
34. You Z. et al. *Depicting Beyond Scores (DepictQA).* ECCV 2024, arXiv 2312.08962; *DepictQA-Wild* arXiv 2405.18842. https://arxiv.org/abs/2405.18842
35. Huang Z. et al. *VisualCritic.* arXiv 2403.12806, 2024. https://arxiv.org/abs/2403.12806
36. Huang Y. et al. *AesBench.* arXiv 2401.08276, 2024. https://arxiv.org/abs/2401.08276
37. Zhou Z. et al. *UNIAA.* arXiv 2404.09619, 2024. https://arxiv.org/abs/2404.09619
38. Huang Y. et al. *AesExpert.* arXiv 2404.09624, 2024. https://arxiv.org/abs/2404.09624
39. Chen D. et al. *MLLM-as-a-Judge.* ICML 2024, arXiv 2402.04788. https://arxiv.org/abs/2402.04788
40. Cao S. et al. *ArtiMuse.* CVPR 2026, arXiv 2507.14533. https://arxiv.org/abs/2507.14533
41. Liu B. et al. *Unlocking the Essence of Beauty: Aes-R1 / RAPO.* arXiv 2509.21871, 2025. https://arxiv.org/abs/2509.21871
42. Jiang R., Chen C. *Multimodal LLMs Can Reason about Aesthetics in Zero-Shot (ArtCoT).* ACM MM 2025, arXiv 2501.09012. https://arxiv.org/abs/2501.09012
43. Jadhav A., Beriwala S., Kim B. *Feed the Panel Dimensions, Not Verdicts.* arXiv 2609.27110, 2026. https://arxiv.org/abs/2609.27110
44. Kumar D. et al. *VLM Judges Can Rank but Cannot Score.* arXiv 2604.25235, 2026. https://arxiv.org/abs/2604.25235
45. Huang Y., Song Z., Chen X. *Do MLLM Judges Judge the Edit? (EditJudgeBias).* arXiv 2610.01670, 2026. https://arxiv.org/abs/2610.01670
46. Tian X. et al. *Identifying and Mitigating Position Bias of Multi-image Vision-Language Models.* CVPR 2025. https://openaccess.thecvf.com/content/CVPR2025/papers/Tian_Identifying_and_Mitigating_Position_Bias_of_Multi-image_Vision-Language_Models_CVPR_2025_paper.pdf
47. Zhang M. et al. *Aligning Vision Models with Human Aesthetics in Retrieval.* NeurIPS 2024, arXiv 2406.09397. https://arxiv.org/abs/2406.09397
48. Liu Y. et al. *G-Eval.* EMNLP 2023, arXiv 2303.16634. https://arxiv.org/abs/2303.16634
49. Ghiasvand S. et al. *Can MLLMs Critique Like Humans?* arXiv 2606.29689, 2026. https://arxiv.org/abs/2606.29689
50. Li K. et al. *AesBiasBench.* EMNLP 2025, arXiv 2509.11620. https://arxiv.org/abs/2509.11620
51. Abe Y., Daikoku T., Kuniyoshi Y. *AI Outperforms Humans in Personalized Image Aesthetics Assessment via LLM-Based Interviews.* arXiv 2605.14761, 2026. https://arxiv.org/abs/2605.14761
52. Abe Y., Daikoku T., Kuniyoshi Y. *Interoceptive Divergence in Aesthetic Evaluation and Implications for Human-AI Alignment.* arXiv 2605.18759, 2026. https://arxiv.org/abs/2605.18759
53. *FewMMBench: A Benchmark for Multimodal Few-Shot Learning.* arXiv 2602.21854, 2026. https://arxiv.org/abs/2602.21854
54. Levering A., Marcos D., Jacobs N., Tuia D. *Prompt-guided and multimodal landscape scenicness assessments with VLMs.* PLOS ONE 19:e0307083, 2024. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11441650/

### Fine-tuning / reward models
55. Li W. et al. *Q-Insight.* NeurIPS 2025, arXiv 2503.22679. https://arxiv.org/abs/2503.22679
56. Wu T., Zou J., Liang J., Zhang L., Ma K. *VisualQuality-R1.* NeurIPS 2025, arXiv 2505.14460. https://arxiv.org/abs/2505.14460
57. You Z., Cai X., Gu J., Xue T., Dong C. *Teaching LLMs to Regress Accurate Image Quality Scores using Score Distribution (DeQA-Score).* CVPR 2025, arXiv 2501.11561. https://arxiv.org/abs/2501.11561
58. Zhu H. et al. *Adaptive Image Quality Assessment via Teaching Large Multimodal Model to Compare (Compare2Score).* NeurIPS 2024, arXiv 2405.19298. https://arxiv.org/abs/2405.19298
59. Wen W. et al. *Self-Evolving VLMs for IQA via Voting and Ranking (EvoQuality).* ICLR 2026, arXiv 2509.25787. https://arxiv.org/abs/2509.25787
60. Zhao S. et al. *Reasoning as Representation (RALI).* ICLR 2026, arXiv 2510.11369. https://arxiv.org/abs/2510.11369
61. Li M. et al. *Next Token Is Enough (RealQA).* arXiv 2503.06141, 2025. https://arxiv.org/abs/2503.06141
62. Lu Y. et al. *OmniQuality-R.* arXiv 2510.10609, 2025. https://arxiv.org/abs/2510.10609
63. Liao Z. et al. *HumanAesExpert.* arXiv 2503.23907, 2025. https://arxiv.org/abs/2503.23907
64. Wang Y. et al. *Unified Multimodal Chain-of-Thought Reward Model through Reinforcement Fine-Tuning (UnifiedReward-Think).* NeurIPS 2025, arXiv 2505.03318. https://arxiv.org/abs/2505.03318
65. Xu J. et al. *ImageReward.* NeurIPS 2023, arXiv 2304.05977. https://arxiv.org/abs/2304.05977
66. Kirstain Y. et al. *Pick-a-Pic / PickScore.* NeurIPS 2023, arXiv 2305.01569. https://arxiv.org/abs/2305.01569
67. Wu X. et al. *Human Preference Score v2.* arXiv 2306.09341, 2023. https://arxiv.org/abs/2306.09341
68. Ma Y. et al. *HPSv3: Towards Wide-Spectrum Human Preference Score.* ICCV 2025, arXiv 2508.03789. https://arxiv.org/abs/2508.03789
69. Zhang S. et al. *Learning Multi-Dimensional Human Preference for Text-to-Image Generation (MPS).* CVPR 2024, arXiv 2405.14705. https://arxiv.org/abs/2405.14705
70. Xu J. et al. *VisionReward.* AAAI 2026, arXiv 2412.21059. https://arxiv.org/abs/2412.21059

### Datasets (general)
71. Murray N., Marchesotti L., Perronnin F. *AVA: A large-scale database for aesthetic visual analysis.* CVPR 2012.
72. Kong S. et al. *Photo Aesthetics Ranking Network with Attributes and Content Adaptation (AADB).* ECCV 2016, arXiv 1606.01621. https://arxiv.org/abs/1606.01621
73. Yang Y. et al. *Personalized Image Aesthetics Assessment with Rich Attributes (PARA).* CVPR 2022, arXiv 2203.16754. https://arxiv.org/abs/2203.16754
74. Hosu V., Lin H., Sziranyi T., Saupe D. *KonIQ-10k.* IEEE TIP 2020, arXiv 1910.06180. https://arxiv.org/abs/1910.06180
75. Li C. et al. *AGIQA-3K.* arXiv 2306.04717. https://arxiv.org/abs/2306.04717 ; Li C. et al. *AIGIQA-20K.* arXiv 2404.03407. https://arxiv.org/abs/2404.03407
76. Zhang Z. et al. *Q-Eval-100K.* CVPR 2025, arXiv 2503.02357. https://arxiv.org/abs/2503.02357
77. *DEAR: Dataset for Evaluating the Aesthetics of Rendering.* arXiv 2512.05209. https://arxiv.org/abs/2512.05209

### Human perception / study design
78. Coburn A., Vartanian O., Kenett Y.N., Nadal M., Hartung F., Hayn-Leichsenring G., Navarrete G., González-Mora J.L., Chatterjee A. *Psychological and neural responses to architectural interiors.* Cortex 126:217-241, 2020.
79. Vessel E.A., Maurer N., Denker A.H., Starr G.G. *Stronger shared taste for natural aesthetic domains than for artifacts of human culture.* Cognition 179:121-131, 2018. https://pure.mpg.de/pubman/item/item_2604469_2
80. Vartanian O. et al. *Impact of contour on aesthetic judgments and approach-avoidance decisions in architecture.* PNAS 110(Suppl 2):10446-10453, 2013. https://pubmed.ncbi.nlm.nih.gov/23754408/
81. Gifford R., Hine D.W., Muller-Clemm W., Reynolds D.J., Shaw K.T. *Decoding modern architecture: A lens model approach for understanding the aesthetic differences of architects and laypersons.* Environment and Behavior 32(2):163-187, 2000.
82. Tawil N., Ascone L., Kühn S. *The contour effect: Differences in the aesthetic preference and stress response to photo-realistic living environments.* Front. Psychol. 2022. https://www.frontiersin.org/articles/10.3389/fpsyg.2022.933344
83. Pohlmann K., Lichtlein N., Mostajeran F., Tawil N., Kühn S. *Interactive room design as a tool for understanding form and style preferences.* Sci. Rep. 2025, DOI 10.1038/s41598-025-23543-5. https://pmc.ncbi.nlm.nih.gov/articles/PMC12518833/
84. *EEG/ERP-based CNN-LSTM classification of architectural space preference.* Applied Sciences 15(8):4217, 2025. https://mdpi.com/2076-3417/15/8/4217
85. Mantiuk R.K., Tomaszewska A., Mantiuk R. *Comparison of Four Subjective Methods for Image Quality Assessment.* Computer Graphics Forum 31(8):2478-2491, 2012. https://www.cl.cam.ac.uk/~rkm38/pdfs/mantiuk12cfms.pdf
86. ITU-T Rec. P.910 (10/2023), *Subjective video quality assessment methods for multimedia applications*; ITU-R BT.500-15 (05/2023). https://www.itu.int/dms_pubrec/itu-t/rec/p/T-REC-P.910-202310-I!!TOC-HTM-E.htm
87. Koo T.K., Li M.Y. *A Guideline of Selecting and Reporting Intraclass Correlation Coefficients for Reliability Research.* J. Chiropractic Medicine 15(2):155-163, 2016.
88. Redi J., Povoa I. *Crowdsourcing for Rating Image Aesthetic Appeal: Better a Paid or a Volunteer Crowd?* ACM CrowdMM 2014. https://www.researchgate.net/publication/267751508
