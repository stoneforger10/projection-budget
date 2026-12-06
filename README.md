# ProjectionBudget

ProjectionBudget finds the highest-value set of fields that satisfies a minimum group size in a categorical dataset. Deploy with a pinned GitHub JSON path and SHA-256. Each source declares two to six fields, their category vocabularies, and two to twelve prose rows.

Anyone can call `compile()`. The leader and validators independently fetch the full source, verify its bytes, and assign a category to every field in every row. Validators compare the exact source and normalized matrix. If any category is unresolved, compilation leaves the dataset pending.

For each possible field subset, the contract stores the size of its smallest equivalence class in a packed 256-bit index. `recommend(minimum, values)` checks every indexed subset and returns the maximum sum of the supplied positive field values. Ties choose the lowest mask in source field order. The result includes selected fields and group sizes. `get_dataset()` exposes the pinned evidence and categories.

The fictional fixture describes gallery objects. Group sizes describe the exact source rows and the chosen categories. The dataset and categories are publicly inspectable.

```sh
pip install -r requirements-dev.txt
genvm-lint check contracts/ProjectionBudget.py
python -m pytest tests -q
```

[StudioNet verification](LIVE_PROOFS.md) · [Submission text](SUBMISSION.md)
