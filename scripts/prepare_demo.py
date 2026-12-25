"""Build the demo's data and figures from a completed Kaggle results archive."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from statistics import mean
from zipfile import ZipFile


METHODS = ("base", "esd", "uce", "negative_prompt")
CORE_METRICS = {
    "reproduction": ("n_forget", "edit_CRR", "CRR"),
    "retention": ("retain_n", "retain_acc", "retain"),
    "alignment": ("COCO_n", "COCO_CLIP", "alignment"),
}
OPTIONAL_METRICS = {
    "forget": ("reproduction", "target_reproduced"),
    "retain": ("retention", "retain_correct"),
    "coco": ("alignment", "prompt_cosine"),
}


def read_archive_file(archive, manifest, name):
    payload = archive.read(name)
    expected = manifest[name]
    if len(payload) != expected["bytes"] or hashlib.sha256(payload).hexdigest() != expected["sha256"]:
        raise ValueError(f"Archive integrity check failed for {name}")
    return payload


def core_comparisons(summary):
    comparisons = {}
    for row in summary:
        values = {}
        for metric, (denominator, column, interval) in CORE_METRICS.items():
            low, high = row[f"{interval}_lo"], row[f"{interval}_hi"]
            values[metric] = {
                "value": float(row[column]),
                "n": int(row[denominator]),
                "interval": [float(low), float(high)] if low and high else None,
            }
        comparisons.setdefault(row["target"], []).append({"method": row["method"], **values})
    return comparisons


def four_way_comparison(rows):
    requests = {}
    for row in rows:
        methods = requests.setdefault((row["group"], row["request_id"]), {})
        if row["method"] in methods:
            raise ValueError("Repeated method for an optional request")
        methods[row["method"]] = row
    matched = {group: [] for group in OPTIONAL_METRICS}
    for (group, _request), methods in requests.items():
        if any(method not in methods or methods[method]["score_valid"].lower() != "true" for method in METHODS):
            continue
        for key in ("seed", "latent_sha256"):
            if len({methods[method][key] for method in METHODS}) != 1:
                raise ValueError(f"Four-way comparison has inconsistent {key}")
        matched[group].append(methods)
    return [
        {
            "method": method,
            **{
                metric: {
                    "value": mean(float(row[method][column]) for row in matched[group]),
                    "n": len(matched[group]),
                    "interval": None,
                }
                for group, (metric, column) in OPTIONAL_METRICS.items()
            },
        }
        for method in METHODS
    ]


def four_way_csv(rows):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["method", "target_n", "reproduction", "retain_n", "retention", "coco_n", "mean_clip_cosine"])
    for row in rows:
        values = [(row[key]["n"], row[key]["value"]) for key in ("reproduction", "retention", "alignment")]
        writer.writerow([row["method"], *values[0], *values[1], *values[2]])
    return output.getvalue().encode()


def clear_notebook_outputs(source):
    notebook = json.loads(source.read_text(encoding="utf-8-sig"))
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            compile("".join(cell["source"]), cell.get("id", "notebook cell"), "exec")
            cell["outputs"] = []
            cell["execution_count"] = None
        for key in ("trusted", "execution"):
            cell.get("metadata", {}).pop(key, None)
    notebook.get("metadata", {}).pop("widgets", None)
    return (json.dumps(notebook, ensure_ascii=False, indent=1) + "\n").encode()


def write_file(root, name, data):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def prepare(archive_path, notebook_path, site, repo, repo_url):
    with ZipFile(archive_path) as archive:
        manifest = json.loads(archive.read("bundle_manifest.json"))["files"]

        def read(name):
            return read_archive_file(archive, manifest, name)

        def rows(name):
            return list(csv.DictReader(io.StringIO(read(name).decode())))

        if json.loads(read("metrics/run_status.json"))["status"] != "COMPLETE":
            raise ValueError("The archive must contain a completed core comparison")
        comparisons = core_comparisons(rows("metrics/summary.csv"))
        four_way = four_way_comparison(rows("metrics/optional_per_image.csv"))
        comparison_csv = four_way_csv(four_way)
        figures = sorted(name for name in manifest if name.startswith("figures/") and name.endswith(".png"))
        for figure in figures:
            write_file(site, "assets/" + figure, read(figure))
        shared = {
            "report.md": "report.md", "summary.csv": "metrics/summary.csv",
            "ablation.csv": "metrics/ablation.csv", "model_card.md": "model_card.md",
        }
        for output, archived in shared.items():
            content = read(archived)
            write_file(repo, "results/" + output, content)
            write_file(site, "assets/" + output, content)
        for name in ("config.json", "source_manifest.json"):
            write_file(repo, "results/" + name, read(name))
        write_file(repo, "results/selection_lock.json", read("data/selection_lock.json"))
        write_file(repo, "results/four_way.csv", comparison_csv)
        write_file(site, "assets/four_way.csv", comparison_csv)
    notebook = clear_notebook_outputs(notebook_path)
    write_file(repo, "notebooks/diffusion_concept_unlearning.ipynb", notebook)
    write_file(site, "assets/notebook.ipynb", notebook)
    data = {"comparisons": {**comparisons, "fourWay": four_way},
            "figures": ["assets/" + name for name in figures], "repoUrl": repo_url}
    write_file(site, "data.js", ("window.RUN_DATA = " + json.dumps(data, ensure_ascii=False, allow_nan=False) + ";\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("notebook", type=Path)
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--repo-url", default="")
    args = parser.parse_args()
    prepare(args.archive, args.notebook, args.site, args.repo, args.repo_url)
