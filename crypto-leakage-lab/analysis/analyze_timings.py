import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy import stats


def analyse_dataset(filename, title):
    data = pd.read_csv(
        filename,
        header=None,
        names=["secret_class", "time_ns"]
    )

    class_0 = data[data["secret_class"] == 0]["time_ns"].to_numpy()
    class_1 = data[data["secret_class"] == 1]["time_ns"].to_numpy()

    if len(class_0) == 0 or len(class_1) == 0:
        raise ValueError(f"{filename}: one of the classes is empty")

    mean_0 = np.mean(class_0)
    mean_1 = np.mean(class_1)

    difference = mean_1 - mean_0

    # Welch's independent-samples t-test
    test = stats.ttest_ind(
        class_1,
        class_0,
        equal_var=False
    )

    # 95% confidence interval for the difference in means
    var_0 = np.var(class_0, ddof=1)
    var_1 = np.var(class_1, ddof=1)

    se = np.sqrt(
        var_0 / len(class_0) +
        var_1 / len(class_1)
    )

    df = (
        (var_0 / len(class_0) + var_1 / len(class_1)) ** 2
        /
        (
            (var_0 / len(class_0)) ** 2 / (len(class_0) - 1)
            +
            (var_1 / len(class_1)) ** 2 / (len(class_1) - 1)
        )
    )

    margin = stats.t.ppf(0.975, df) * se

    ci_low = difference - margin
    ci_high = difference + margin

    # ROC AUC: probability that a random Class 1
    # measurement exceeds a random Class 0 measurement.
    u_stat = stats.mannwhitneyu(
        class_1,
        class_0,
        alternative="greater"
    ).statistic

    auc = u_stat / (len(class_1) * len(class_0))

    print("\n" + "=" * 55)
    print(title)
    print("=" * 55)

    print(f"Class 0 samples: {len(class_0)}")
    print(f"Class 1 samples: {len(class_1)}")

    print("\nClass 0:")
    print(f"  Mean:   {mean_0:.2f} ns")
    print(f"  Median: {np.median(class_0):.2f} ns")
    print(f"  Std:    {np.std(class_0, ddof=1):.2f} ns")

    print("\nClass 1:")
    print(f"  Mean:   {mean_1:.2f} ns")
    print(f"  Median: {np.median(class_1):.2f} ns")
    print(f"  Std:    {np.std(class_1, ddof=1):.2f} ns")

    print("\nComparison:")
    print(f"  Mean difference (1 - 0): {difference:.2f} ns")
    print(f"  95% CI: [{ci_low:.2f}, {ci_high:.2f}] ns")
    print(f"  Welch t-statistic: {test.statistic:.4f}")
    print(f"  Welch p-value:     {test.pvalue:.6g}")
    print(f"  ROC AUC:           {auc:.4f}")

    return class_0, class_1


leaky_0, leaky_1 = analyse_dataset(
    "results/leaky.csv",
    "LEAKY EXPERIMENT"
)

control_0, control_1 = analyse_dataset(
    "results/control.csv",
    "CONTROL EXPERIMENT"
)


# Plot the timing distributions
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

axes[0].hist(leaky_0, bins=50, alpha=0.6, label="Class 0")
axes[0].hist(leaky_1, bins=50, alpha=0.6, label="Class 1")
axes[0].set_title("Leaky experiment")
axes[0].set_xlabel("Execution time (ns)")
axes[0].set_ylabel("Frequency")
axes[0].legend()

axes[1].hist(control_0, bins=50, alpha=0.6, label="Class 0")
axes[1].hist(control_1, bins=50, alpha=0.6, label="Class 1")
axes[1].set_title("Control experiment")
axes[1].set_xlabel("Execution time (ns)")
axes[1].set_ylabel("Frequency")
axes[1].legend()

plt.tight_layout()
plt.savefig("results/plots/timing_distributions.png", dpi=150)
plt.show()
