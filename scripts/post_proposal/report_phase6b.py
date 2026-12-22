"""Build the supplementary report from the verified pooled scores. No refitting."""
import json
from .phase6b import ROOT, CV, NAMES, check, guard, read, v
from .verify_phase6b import load_maps

LABELS = {"adult_alive": "Red Kite", "adult_spring": "American Kestrel",
          "rule20": "Skylark 20%", "rule25": "Skylark 25%"}
CASES = [(r, a) for r in LABELS for a in "AB"]


def verified_data():
    guard()
    log = load_maps()
    audit = json.loads((ROOT/"verification.json").read_text())
    check(audit["status"] == "PASS" and not log["failures"], "Verify first")
    for file, digest in audit["files"].items():
        check(v.sha(file) == digest, "Changed " + file)
    for seed, digest in log["completed"].items():
        check(v.sha(CV/"internal"/f"seed_{seed}.npz") == digest, "Corrupt checkpoint")
    ref = read(ROOT/"classification_metrics/v1_scores.csv")
    rep = read(CV/"scores.csv")
    dist = read(ROOT/"tables/split_sensitivity.csv")
    check(len(rep) == 6000 and len(ref) == 60 and dist.n.eq(100).all(), "Coverage")
    for df in (ref, rep):
        base = df[df.model == "Prevalence"]
        check(base.balanced_accuracy.eq(.5).all() and df.ties.eq(0).all(), "Threshold details")
        check(((base.migrant_recall == 1) == (base.rule == "adult_alive")).all()
              and (base.migrant_recall + base.resident_recall).eq(1).all(), "Baseline classes")
    samples = read(v.F/"samples.csv")
    years = samples[samples.analysis == "B"]
    left, right = [years[years.rule == rule].set_index(["bird", "year"]).y for rule in ("rule20", "rule25")]
    additional = right[~right.index.isin(left.index)]
    more_birds = set(additional.index.get_level_values(0))
    check(len(left) == 106 and right.loc[left.index].equals(left) and len(additional) == len(more_birds) == 14
          and additional.sum() == 6 and not more_birds.intersection(left.index.get_level_values(0)),
          "Skylark overlap")
    return (ref.set_index(["rule", "analysis", "weight", "model"]).sort_index(),
            dist.set_index(["rule", "analysis", "weight", "model", "metric"]).sort_index())


def table(header, rows):
    def line(row):
        return "| " + " | ".join(map(str, row)) + " |"
    return "\n".join([line(header), line(["---"] + ["---:"]*(len(header)-1)), *map(line, rows)])


def pp(value):
    return f"{100*value:+.2f}" if abs(value) > 1e-12 else "0.00"


def write_report():
    ref, dist = verified_data()
    skills, models, decisions, counts, repeated, records = [], [], [], [], [], []
    for r, a in CASES:
        label = f"{LABELS[r]} {a}"
        k = (r, a, "bird")
        z = ref.loc[k+("LR-Both",)]
        base = ref.loc[k+("Prevalence",)]
        d = dist.loc[k+("LR-Both",)]
        b = d.loc["bss"]
        skills.append([label, f"{int(z.birds)} / {int(z.records)}", f"{b.reference:+.2%}",
                       f"{b['mean']:+.2%}", f"{b['median']:+.2%}", f"{b.sd*100:.2f}",
                       f"{b.p025:+.2%} to {b.p975:+.2%}", int(b.positive), f"{b.reference_percentile:.0f}"])
        means = [f"{dist.loc[k+(m, 'bss'), 'mean']:+.2%}" for m in NAMES[1:]]
        rf = dist.loc[k+("RF", "rf_gain")]
        models.append([label, *means, f"{rf['mean']:+.5f}", int(rf.above_zero_tol)])
        decisions.append([label, f"{base.accuracy:.2%}", f"{z.accuracy:.2%}", pp(z.delta_accuracy),
                          f"{z.balanced_accuracy:.2%}", pp(z.delta_balanced_accuracy),
                          f"{z.migrant_recall:.2%}", f"{z.resident_recall:.2%}"])
        def fraction(x, n):
            return f"{int(x)}/{int(n)}"
        if a == "A":
            counts.append([LABELS[r], fraction(base.tp+base.tn, base.records),
                           fraction(z.tp+z.tn, z.records), fraction(z.tp, z.tp+z.fn),
                           fraction(z.tn, z.tn+z.fp), int(z.fn), int(z.fp)])
        else:
            rec = dist.loc[(r, a, "record", "LR-Both")]
            records.append([LABELS[r], f"{b['mean']:+.2%}", f"{rec.loc['bss', 'mean']:+.2%}",
                            f"{d.loc['accuracy', 'mean']:.2%}", f"{rec.loc['accuracy', 'mean']:.2%}",
                            f"{d.loc['balanced_accuracy', 'mean']:.2%}",
                            f"{rec.loc['balanced_accuracy', 'mean']:.2%}"])
        row = [label]
        for name in ("accuracy", "balanced_accuracy"):
            delta = d.loc["delta_"+name]
            row.extend([f"{d.loc[name,'mean']:.2%}", pp(delta["mean"]),
                        f"{pp(delta.p025)} to {pp(delta.p975)}",
                        f"{int(delta.above_zero_tol)} / {int(delta.ties_zero)} / {int(100-delta.above_zero_tol-delta.ties_zero)}"])
        repeated.append(row)

    report = f"""# How much did the original split matter?

**Partial migration · Phase 6B · Supplement to formal v1 · 20 December 2026**

The clearest gain from sex and size was in Eurasian Skylarks under the 20% assignment rule. For the first eligible record per bird, the combined logistic model beat training prevalence in **96 of 100** new partitions. Mean Brier skill was **9.24%**, compared with **13.38%** on the original partition. The gain persisted across most splits. Its original magnitude was unusually high.

The frozen v1 comparison remains primary. We specified these two supplementary checks after reviewing v1. Both use the same birds, labels, features and model settings. They address retrospective classification of recorded winter status for previously unseen birds within each study.

## 1. Sensitivity to fold assignment

We shuffled and stratified the birds into three folds 100 times per population using seeds 1001–1100. Each bird supplied its first eligible complete adult record in **A**. We transferred those folds to all its eligible years in **B**, giving each bird equal total evaluation weight. All models shared a partition. We refitted the predictors and estimated prevalence on training folds only. Within each repetition we pooled held-out predictions once before computing scores. The original split (seed 204) was scored separately.

The Brier score (BS) averages squared probability errors. Brier skill (BSS) is 1 − model BS / training-prevalence BS. Positive skill means lower error. The table compares sex plus structural size (LR-Both) with that baseline. SD is in percentage points. “Positive” counts the 100 new partitions with BSS above zero. “v1 rank” gives the original empirical percentile among them, with half credit for ties.

{table(["Study and unit", "Birds / rows", "v1", "Mean", "Median", "SD", "2.5th to 97.5th", "Positive", "v1 rank"], skills)}

![Original and repeated Brier skill for the combined model](figures/01_split_sensitivity.png)

- **Red Kite.** Both means were slightly below zero and gains changed sign frequently. There was little consistent benefit from combining these traits.
- **American Kestrel.** Both original estimates were slightly negative. Mean gains across splits were positive and below 1%. The direction of the original comparison is sensitive to the partition.
- **Eurasian Skylark.** Under the 20% rule, the original BSS reached the 99th percentile in A and the 95th in B. In A, four partitions produced no gain. The 25% rule also gave positive skill in 94 of 100 partitions for each analysis. Mean gains were smaller under 25%. The gap between the rules fell from 9.17 to 4.55 percentage points in A and from 6.48 to 3.70 in B when comparing the original estimates with the repeat means.

**What changed between the skylark rules?** All 106 shared bird-years retained their definite label. The 25% sample added 14 birds, six assigned Migrant and eight Resident. Each rule has its own training and validation sets. Differences combine eligibility, composition and fitting. They cannot identify a causal threshold effect or establish which assignment rule is biologically more accurate.

### All fixed predictors

Mean BSS across partitions is relative to training prevalence, whose own BSS is zero. The last two columns compare the fixed random forest (RF) directly with LR-Both. Positive BS differences favor RF.

{table(["Study and unit", "LR-Sex", "LR-Size", "LR-Both", "RF", "Mean BS(LR-Both) − BS(RF)", "RF wins / 100"], models)}

The forest had higher mean squared probability error than LR-Both in every row. In Red Kites sex alone had a higher mean BSS than the combined model. In kestrels wing length alone had a higher mean BSS. These comparisons describe the fixed candidates. We kept LR-Both as the focal model.

## 2. What did a probability cutoff of 0.5 classify correctly?

We read the stored v1 held-out probabilities directly. A migrant probability of at least 0.5 predicts Migrant. The same cutoff applies to the training-fold prevalence. It predicted Migrant for every kite and Resident for the other studies in the original and repeated analyses. Its balanced accuracy was therefore 50% throughout. Accuracy counts correct decisions with the stated weights. Balanced accuracy (BA) averages migrant and resident recall equally. Differences (Δ) are model minus baseline in percentage points, computed before rounding.

### Original v1 predictions, one bird at a time

{table(["Study", "Baseline correct", "LR-Both correct", "Migrants correct", "Residents correct", "Missed migrants", "Missed residents"], counts)}

![Observed and predicted study labels for the first eligible record](figures/03_confusion_matrices.png)

For Skylark 20% the model correctly classified ten more birds overall than the baseline. It identified 17 migrants and misclassified seven residents. It still missed 16 of the 33 assigned migrants. The kite model predicted Migrant for all 180 birds. Its 66.67% accuracy masks zero resident recall. The kestrel model correctly identified only 11 of 125 migrants.

### Original v1 accuracy and class recall

{table(["Study and unit", "Baseline accuracy", "Accuracy", "Δ accuracy", "BA", "Δ BA", "Migrant recall", "Resident recall"], decisions)}

B accuracy averages each bird's fraction of correctly classified years. B recalls use inverse observation counts within each class, with each observation carrying 1 divided by that bird's total eligible years. A multi-year bird can contribute to both classes. Only A gives a simple count of correctly classified birds.

### Sensitivity of classification to the partition

The table gives mean LR-Both rates, mean paired gains and the 2.5th to 97.5th percentiles of the gains in percentage points. W / T / L counts wins, ties and losses against training prevalence across the 100 new partitions. A gap within 1e−12 on the fraction scale counts as a tie.

{table(["Study and unit", "Accuracy", "Δ", "Δ range", "W / T / L", "BA", "Δ", "Δ range", "W / T / L"], repeated)}

![Paired gains in accuracy and balanced accuracy](figures/02_classification_gains.png)

Under both skylark assignment rules, BA exceeded 50% in every repetition in A and B. In the 20% sample, the original B accuracy and BA each exceeded all 100 repeated values. Accuracy, BA and BSS answer different questions. A probability can move closer to the label without crossing 0.5, and a correct decision can still have a large probability error.

### Does equal weight per year change the picture?

The following B means use the same predictions twice. Bird weighting gives each bird equal influence. Record weighting gives additional influence to birds with more observed years.

{table(["Study", "Bird BSS", "Record BSS", "Bird accuracy", "Record accuracy", "Bird BA", "Record BA"], records)}

For Skylark 25% the mean BSS rose from 5.46% to 8.30% with equal weight per year. This change in the target average illustrates why the primary B analysis keeps equal weight per bird.

## 3. Limits and reporting decision

- Keep the v1 results and paired bird-bootstrap intervals in the main analysis. Those intervals hold predictions fixed. The new percentiles describe variation from refitting on different partitions of the same birds. They provide no population confidence limits, independent replications or test of significance.
- Show the 100-split distribution beside the original point. Pair accuracy with BA and class-specific counts. Keep 0.5 as a descriptive cutoff. We did not optimize it or establish costs for classification errors.
- The kite outcome uses live GPS-derived states. Kestrel and skylark labels are isotope assignments. Size uses a sex- and ringer-centered kite tarsus, kestrel wing chord and skylark short tarsus. The original kite centering cannot be repeated within folds. Kite group separation relies on one source history per bird. New partitions leave these limitations intact.
- The defensible claim is limited to these eligible samples and their recorded labels. Biological differences between species, future migration and performance in other populations remain open.

For the full precision values see the [original predictions summarized by model](classification_metrics/v1_scores.csv), [confusion counts](classification_metrics/v1_confusion.csv), [per-repetition scores](repeated_cv/scores.csv) and [all split summaries](tables/split_sensitivity.csv). See the [supplementary plan](supplementary_protocol.md) and [verification](verification.md).
"""
    (ROOT/"supplementary_results.md").write_text(report, encoding="utf-8")
    print("PASS report generated from verified summaries, original scores and checked skylark overlap.")


if __name__ == "__main__":
    write_report()
