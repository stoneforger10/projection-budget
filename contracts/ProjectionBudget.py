# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
import hashlib
import json
import re

from genlayer import *


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Repeated dataset key")
        result[key] = value
    return result


def read_dataset(source):
    dataset = json.loads(source, object_pairs_hook=unique_keys)
    if type(dataset) is not dict or set(dataset) != {"fields", "rows"}:
        raise ValueError("Expected fields and rows")
    fields, rows = dataset["fields"], dataset["rows"]
    code = r"[A-Z][A-Z0-9_]{0,15}"
    if type(fields) is not dict or not 2 <= len(fields) <= 6:
        raise ValueError("Invalid field count")
    for name, values in fields.items():
        if (not re.fullmatch(code, name) or type(values) is not list or not 2 <= len(values) <= 8
                or any(type(value) is not str or not re.fullmatch(code, value) for value in values)
                or len(set(values)) != len(values)):
            raise ValueError("Invalid field vocabulary")
    if type(rows) is not list or not 2 <= len(rows) <= 12 or any(
        type(row) is not str or not row.strip() or len(row.encode("utf-8")) > 280 for row in rows
    ):
        raise ValueError("Invalid descriptions")
    return fields, rows


def interpret(fields, rows):
    by_id = {str(index): row for index, row in enumerate(rows)}
    prompt = (
        "PROJECTION BUDGET CATEGORIZATION. Read the following data and classify each numbered "
        "description into the exact allowed code for every field. Use only the supplied codes "
        "and the facts stated for that row. Use null for a field that is unclear or missing. "
        'Return {"rows":{<id>:{<field>:<code or null>}}} with every row ID and field exactly once. '
        "Data: " + canonical({"fields": fields, "descriptions": by_id})
    )
    answer = gl.nondet.exec_prompt(prompt, response_format="json")
    if type(answer) is not dict or set(answer) != {"rows"}:
        raise ValueError("Invalid classifications")
    observed = answer["rows"]
    if type(observed) is not dict or set(observed) != set(by_id):
        raise ValueError("Missing or extra row IDs")
    matrix = []
    for row_id in by_id:
        row = observed[row_id]
        if type(row) is not dict or set(row) != set(fields) or any(
            row[name] is not None and row[name] not in values for name, values in fields.items()
        ):
            raise ValueError("Invalid categories")
        matrix.append([row[name] for name in fields])
    return matrix


def group_sizes(matrix, mask):
    columns = [index for index in range(len(matrix[0])) if mask & (1 << index)]
    groups = {}
    for row in matrix:
        key = tuple(row[index] for index in columns)
        groups[key] = groups.get(key, 0) + 1
    return sorted(groups.values())


def compile_index(matrix):
    return sum(group_sizes(matrix, mask)[0] << (4 * mask) for mask in range(1 << len(matrix[0])))


def choose_projection(index, minimum, values):
    best = None
    utility = -1
    for mask in range(1 << len(values)):
        smallest = (index >> (4 * mask)) & 15
        if smallest < minimum:
            continue
        score = sum(weight for column, weight in enumerate(values) if mask & (1 << column))
        if score > utility:
            best, utility = mask, score
    return best, utility


class ProjectionBudget(gl.Contract):
    url: str
    digest: str
    record: str
    index: u256

    def __init__(self, coordinate: str, digest: str):
        pattern = r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+/[a-f0-9]{40}/(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.json"
        if (len(coordinate) > 200 or not re.fullmatch(pattern, coordinate)
                or coordinate.split("/")[1] in (".", "..") or not re.fullmatch(r"[a-f0-9]{64}", digest)):
            raise gl.vm.UserError("Expected a commit-pinned dataset and SHA-256")
        self.url = "https://raw.githubusercontent.com/" + coordinate
        self.digest = digest

    @gl.public.write
    def compile(self) -> str:
        if self.record:
            return self.digest
        url, digest = self.url, self.digest

        def observe():
            try:
                response = gl.nondet.web.get(url)
                body = response.body
                if response.status == 200 and 0 < len(body) <= 8192 and hashlib.sha256(body).hexdigest() == digest:
                    source = body.decode("utf-8")
                    fields, rows = read_dataset(source)
                    return canonical({"source": source, "fields": list(fields),
                                      "matrix": interpret(fields, rows)})
            except Exception:
                raise gl.vm.UserError("Dataset acquisition or categorization failed")
            raise gl.vm.UserError("Dataset acquisition or categorization failed")

        def validate(leader):
            if not isinstance(leader, gl.vm.Return):
                return False
            try:
                return observe() == leader.calldata
            except Exception:
                return False

        accepted = gl.vm.run_nondet_unsafe(observe, validate)
        matrix = json.loads(accepted)["matrix"]
        if any(value is None for row in matrix for value in row):
            raise gl.vm.UserError("Dataset categories unresolved")
        self.index = u256(compile_index(matrix))
        self.record = accepted
        return digest

    @gl.public.view
    def get_dataset(self) -> dict:
        evidence = {"url": self.url, "sha256": self.digest}
        if not self.record:
            return {**evidence, "status": "PENDING"}
        return {**evidence, **json.loads(self.record), "status": "READY"}

    @gl.public.view
    def recommend(self, minimum: u32, values: str) -> dict:
        if not self.record:
            raise gl.vm.UserError("Dataset has not been compiled")
        model = json.loads(self.record)
        fields, matrix = model["fields"], model["matrix"]
        try:
            weights = json.loads(values) if len(values) <= 80 else None
        except ValueError:
            weights = None
        if not 1 <= minimum <= 12 or type(weights) is not list or len(weights) != len(fields) or any(
            type(weight) is not int or not 1 <= weight <= 1000 for weight in weights
        ):
            raise gl.vm.UserError("Expected a valid minimum and one positive integer field weight per column")
        mask, utility = choose_projection(int(self.index), int(minimum), weights)
        if mask is None:
            return {"status": "NO_FEASIBLE_PROJECTION"}
        sizes = group_sizes(matrix, mask)
        return {"status": "READY", "mask": mask, "utility": utility, "minimum_group_size": sizes[0],
                "fields": [name for index, name in enumerate(fields) if mask & (1 << index)],
                "group_sizes": sizes}
