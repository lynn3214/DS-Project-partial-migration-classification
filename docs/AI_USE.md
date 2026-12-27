# AI-use disclosure

**How Reliable Are Trait-Based Predictions of Partial Migration?**<br>
UCAS Data Science · Fall 2026

## Xinhui Jin

I used ChatGPT and Codex to assist with methodological discussions, experimental design, data auditing and preprocessing, code development, model implementation, statistical evaluation, result visualisation, reproducibility checks and academic writing.

I reviewed the proposed experimental design and judged it suitable for our research questions. I personally read the analysis scripts, experimental results, interpretations and report draft. I discussed the findings with my collaborator. Automated checks supported my review by testing code, checking file integrity and comparing metrics calculated from the saved predictions.

## Kseniia Mamushkina

I used ChatGPT to assist with literature and dataset searches, research question formulation, methodological discussions, biological interpretation of results and English language editing. I personally reviewed all AI-generated suggestions, checked factual claims against the original publications, dataset documentation and experimental results, and revised or rejected suggestions where necessary.

## Checks and revisions

- **Data and analysis.** The [formal verification record](../reports/formal_experiments/v1/verification.md) documents a second run in the same environment and a separate implementation that checked source records and recomputed metrics from saved predictions. The [supplementary checks](../reports/supplementary_analyses/v1/verification.md) cover split assignments, metric calculations and a replay of seed 1001. The replay checks determinism within the project.
- **Numerical reporting.** During report preparation, an automated comparison checked 16 sample counts, 48 original performance and interval values and 32 mean model scores against the handover tables at the displayed precision. The [public verifier](../scripts/verify_public.py) checks the published aggregate scores and the README results tables. Aggregate checks cannot establish how each individual record was labelled.
- **Scientific interpretation.** The presentation and report distinguish the original Skylark 20% Analysis A gain of 13.38% from the 9.24% mean over 100 additional partitions. The repeated range describes split sensitivity. The discussion also distinguishes upstream centring of Red Kite tarsus from raw measurements and limits conclusions to retrospective classification.
- **Figures.** The presentation’s sex-specific percentages and sample sizes came from the frozen Analysis A sample. Illustrative counts proposed during layout discussions were replaced with the recorded counts. The published confusion matrices use the original partition.
