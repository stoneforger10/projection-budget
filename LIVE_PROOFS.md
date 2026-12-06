# StudioNet verification

- [Deployed contract](https://explorer-studio.genlayer.com/address/0x2Fc0D97FF47d32eE8b798f740527E6A0eD607603)
- [Exact deployed source](https://github.com/stoneforger10/projection-budget/blob/1387b83226e95551f1cfc9bbb2868d61debb2061/contracts/ProjectionBudget.py)
- [Evidence, projection results, and receipts](PROOFS.json)

The deployment and dataset compilation finalized with validator majority agreement. The deployed source matched GitHub, and the stored dataset matched the pinned file and the expected categorical matrix.

| Operation | Receipt | Agree votes |
| --- | --- | ---: |
| Deployment | [StudioNet transaction](https://explorer-studio.genlayer.com/transactions/0xd81e165157bd71b25ad2af4bde95d659a3fe1aa32939aa3b19dfae7a77277ddb) | 3 |
| Compile dataset | [StudioNet transaction](https://explorer-studio.genlayer.com/transactions/0xb87a770c843f240bf2e68359be3f46d532737d227c4e34bd7511586e123423dd) | 3 |

The queries assign values of 3, 4, and 5 to COLOR, SIZE, and ZONE respectively.

| Minimum required group size | Selected fields | Utility | Group sizes |
| ---: | --- | ---: | --- |
| 1 | COLOR, SIZE, ZONE | 12 | 1, 1, 1, 1 |
| 2 | COLOR, SIZE | 7 | 2, 2 |
| 3 | Empty set | 0 | 4 |

Run `npm ci` and `node scripts/live.mjs --verify-only` to recheck the receipts and queries.
