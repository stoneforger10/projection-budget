import hashlib
import json
import re
import sys
from itertools import combinations, product
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "fixtures/collection.json").read_bytes()
PATH = "stoneforger10/projection-budget/" + "a" * 40 + "/fixtures/collection.json"
DIGEST = hashlib.sha256(SOURCE).hexdigest()
FIELDS = ["COLOR", "SIZE", "ZONE"]
ROWS = [["BLUE", "SMALL", "NORTH"], ["BLUE", "SMALL", "SOUTH"],
        ["RED", "LARGE", "NORTH"], ["RED", "LARGE", "SOUTH"]]


@pytest.fixture
def dataset(direct_deploy):
    contract = direct_deploy(str(ROOT / "contracts/ProjectionBudget.py"), PATH, DIGEST)
    return contract, sys.modules[type(contract._instance).__module__]


def mock(vm, rows=ROWS, *, changed=False):
    vm.clear_mocks()
    vm.mock_web(re.escape("https://raw.githubusercontent.com/" + PATH) + "$", {
        "method": "GET", "response": {
            "status": 200, "headers": {}, "body": SOURCE + (b" " if changed else b""),
        },
    })
    vm.mock_llm(".*PROJECTION BUDGET CATEGORIZATION.*", json.dumps({
        "rows": {str(index): dict(zip(FIELDS, row)) for index, row in enumerate(rows)},
    }))


def test_projection_changes_with_group_requirement(dataset, direct_vm):
    contract, _ = dataset
    mock(direct_vm)
    assert contract.compile() == DIGEST
    assert direct_vm.run_validator()
    assert contract.get_dataset()["source"].encode() == SOURCE
    assert contract.recommend(2, "[3,4,5]") == {
        "status": "READY", "fields": ["COLOR", "SIZE"], "mask": 3, "utility": 7,
        "minimum_group_size": 2, "group_sizes": [2, 2],
    }
    assert contract.recommend(1, "[3,4,5]")["mask"] == 7
    assert contract.recommend(3, "[3,4,5]")["mask"] == 0
    assert contract.recommend(5, "[3,4,5]") == {"status": "NO_FEASIBLE_PROJECTION"}
    direct_vm.clear_mocks()
    assert contract.compile() == DIGEST


def test_validator_requires_exact_matrix_and_source(dataset, direct_vm):
    contract, _ = dataset
    mock(direct_vm)
    contract.compile()
    mock(direct_vm, [["RED", "SMALL", "NORTH"], *ROWS[1:]])
    assert not direct_vm.run_validator()
    mock(direct_vm, changed=True)
    assert not direct_vm.run_validator()


def test_unknown_category_leaves_dataset_pending(dataset, direct_vm):
    contract, _ = dataset
    mock(direct_vm, [[None, "SMALL", "NORTH"], *ROWS[1:]])
    with direct_vm.expect_revert("Dataset categories unresolved"):
        contract.compile()
    assert contract.get_dataset()["status"] == "PENDING"


def test_packed_index_matches_exhaustive_projection(dataset):
    _, module = dataset
    values = [2, 3, 4]
    subsets = [columns for length in range(4) for columns in combinations(range(3), length)]
    rows = list(product((0, 1), repeat=3))
    for matrix in product(rows, repeat=3):
        packed = module.compile_index(matrix)
        for limit in range(1, 5):
            feasible = []
            for columns in subsets:
                keys = [tuple(row[index] for index in columns) for row in matrix]
                mask = sum(1 << index for index in columns)
                if min(keys.count(key) for key in keys) >= limit:
                    feasible.append((sum(values[index] for index in columns), -mask))
            expected = max(feasible) if feasible else None
            assert module.choose_projection(packed, limit, values) == (
                (-expected[1], expected[0]) if expected is not None else (None, -1)
            )
    packed = module.compile_index([["A"] * 6] * 12)
    assert packed >> 252 == 12
    assert packed.bit_length() == 256
