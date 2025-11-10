from __future__ import annotations

import numpy as np
import pandas as pd


def decide_actions_from_proba(
    proba: pd.DataFrame,
    classes: list[int],
    min_conf: float = 0.55,
    abstain_margin: float = 0.05,
) -> pd.Series:
    """Map class probabilities to actions {-1,0,1} with an abstention policy.

    - Choose argmax class if its probability >= min_conf AND margin to second-best >= abstain_margin.
    - Otherwise return 0 (hold).
    - Expects classes to be some permutation of [-1, 0, 1]. Missing class columns are filled with 0 prob.
    """
    # Ensure all three class columns exist in order [-1,0,1]
    want = [-1, 0, 1]
    df = pd.DataFrame(index=proba.index)
    for c in want:
        if c in classes:
            df[c] = proba.loc[:, c]
        else:
            df[c] = 0.0

    # Argmax and margin
    vals = df.values
    argmax = np.argmax(vals, axis=1)
    maxp = vals[np.arange(len(vals)), argmax]

    # Get second best
    sorted_idx = np.argsort(-vals, axis=1)
    second = vals[np.arange(len(vals)), sorted_idx[:, 1]]
    margin = maxp - second

    choice = np.array([want[i] for i in argmax])
    hold_mask = (maxp < min_conf) | (margin < abstain_margin)
    choice[hold_mask] = 0
    return pd.Series(choice, index=proba.index)

