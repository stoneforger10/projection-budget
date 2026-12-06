# ProjectionBudget — Optimal Field Selection from Prose Rows

**Contribution type**

Builder → Intelligent Contracts

ProjectionBudget selects the highest-value fields whose projected rows form groups of at least a requested size. The leader and validators independently fetch the full, commit-pinned evidence, verify its SHA-256, and use GenLayer's language model to categorize every row according to the source vocabulary. Validators compare the complete text and exact normalized matrix.

An accepted matrix determines a packed index of minimum group sizes for every field subset. Public queries optimize the retained utility under the requested group size and expose the group counts used to check the answer. The demo uses publicly inspectable fictional gallery objects.
