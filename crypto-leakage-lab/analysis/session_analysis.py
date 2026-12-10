from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA_DIR = Path("results/baseline")


def analyze_file(path):
    data = pd.read_csv(
        path,
        header=None,
        names=["class", "time_ns"]
    )

    class0 = data.loc[data["class"] == 0, "time_ns"].to_numpy()
    class1 = data.loc[data["class"] == 1, "time_ns"].to_numpy()

    mean0 = np.mean(class0)
    mean1 = np.mean(class1)

    difference = mean1 - mean0

    # Welch's independent-samples t-test
    test = stats.ttest_ind(
        class1,
        class0,
        equal_var=False
    )

    # Welch confidence interval for mean1 - mean0
    var0 = np.var(class0, ddof=1)
    var1 = np.var(class1, ddof=1)

    se = np.sqrt(
        var0 / len(class0) +
        var1 / len(class1)
    )

    df_num = (
        var0 / len(class0) +
        var1 / len(class1)
    ) ** 2

    df_den = (
        (var0 / len(class0)) ** 2 / (len(class0) - 1)
        +
        (var1 / len(class1)) ** 2 / (len(class1) - 1)
    )

    degrees_freedom = df_num / df_den

    critical = stats.t.ppf(
        0.975,
        degrees_freedom
    )

    ci_low = difference - critical * se
    ci_high = difference + critical * se

    # AUC: probability that a random Class 1
    # observation is slower than a random Class 0.
    auc_test = stats.mannwhitneyu(
        class1,
        class0,
        alternative="greater"
    )

    auc = auc_test.statistic / (len(class1) * len(class0))

    return {
        "n0": len(class0),
        "n1": len(class1),
        "mean0": mean0,
        "mean1": mean1,
        "difference": difference,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "std0": np.std(class0, ddof=1),
        "std1": np.std(class1, ddof=1),
        "t": test.statistic,
        "p": test.pvalue,
        "auc": auc,
    }


for mode in ["leaky", "control"]:
    print("\n" + "=" * 75)
    print(f"{mode.upper()} EXPERIMENT")
    print("=" * 75)

    for session in range(1, 5):
        path = DATA_DIR / f"{mode}_session{session}.csv"
        result = analyze_file(path)

        print(f"\nSession {session}")
        print(f"  Samples:       {result['n0']} / {result['n1']}")
        print(f"  Mean Class 0:  {result['mean0']:.2f} ns")
        print(f"  Mean Class 1:  {result['mean1']:.2f} ns")
        print(f"  Difference:    {result['difference']:.2f} ns")
        print(
            f"  95% CI:        "
            f"[{result['ci_low']:.2f}, {result['ci_high']:.2f}] ns"
        )
        print(f"  Std Class 0:   {result['std0']:.2f} ns")
        print(f"  Std Class 1:   {result['std1']:.2f} ns")
        print(f"  Welch t:       {result['t']:.4f}")
        print(f"  p-value:       {result['p']:.6g}")
        print(f"  ROC AUC:       {result['auc']:.4f}")
