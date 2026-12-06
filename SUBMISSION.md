# ProjectionBudget — Optimal Field Selection from Prose Rows

**Contribution type**

Builder → Intelligent Contracts

ProjectionBudget selects the highest-value fields whose projected rows form groups of at least a requested size. The leader and validators independently fetch the full, commit-pinned evidence, verify its SHA-256, and use GenLayer's language model to categorize every row according to the source vocabulary. Validators compare the complete text and exact normalized matrix.

An accepted matrix determines a packed index of minimum group sizes for every field subset. Public queries optimize the retained utility under the requested group size and expose the group counts used to check the answer. The demo uses publicly inspectable fictional gallery objects.

The deployment and compilation finalized on StudioNet with validator majority agreement. With a minimum group size of two, the returned projection keeps COLOR and SIZE, yielding two groups of two and utility seven. The live checks verified every category and the optimum for three thresholds. All four direct tests passed, including exhaustive checks across 512 small datasets.

- [Repository](https://github.com/stoneforger10/projection-budget)
- [StudioNet contract](https://explorer-studio.genlayer.com/address/0x2Fc0D97FF47d32eE8b798f740527E6A0eD607603)
- [Live proof and receipts](LIVE_PROOFS.md)
