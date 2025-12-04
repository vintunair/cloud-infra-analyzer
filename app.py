import json
import os
from pathlib import Path

from analyzer import analyze_infrastructure, analyze_infrastructure_repository


def collect_iac_files(root: Path) -> dict:
    """
    Walk a directory and collect IaC files into {relative_path: contents}.
    """
    exts = {".tf", ".tfvars", ".yml", ".yaml", ".json"}
    files = {}

    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            if Path(name).suffix.lower() in exts:
                full_path = Path(dirpath) / name
                rel_path = full_path.relative_to(root)
                files[str(rel_path)] = full_path.read_text(encoding="utf-8")

    return files


def main() -> None:
    """
    CLI entrypoint.

    Examples:
        # single file
        python app.py examples/sample_terraform.tf terraform

        # whole repo/directory
        python app.py ./infra terraform --repo
    """
    import argparse

    parser = argparse.ArgumentParser(
        description="AI Cloud Infra Explainer & Risk Analyzer"
    )
    parser.add_argument(
        "path",
        type=str,
        help="Path to IaC file or directory",
    )
    parser.add_argument(
        "iac_type",
        type=str,
        nargs="?",
        default="terraform",
        help="IaC type label (e.g. terraform, cloudformation)",
    )
    parser.add_argument(
        "--repo",
        action="store_true",
        help="Treat path as a repository/directory and analyze all IaC files inside.",
    )

    args = parser.parse_args()

    target = Path(args.path)
    if not target.exists():
        print(f"Path not found: {target}")
        raise SystemExit(1)

    if args.repo and target.is_dir():
        print(f"Collecting IaC files under {target} ...")
        files = collect_iac_files(target)
        if not files:
            print("No IaC files found (.tf, .tfvars, .yml, .yaml, .json).")
            raise SystemExit(1)

        print(f"Found {len(files)} files. Analyzing repository...")
        result = analyze_infrastructure_repository(files, iac_type=args.iac_type)

        output_path = target / "repo_analysis.json"
        output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Done. Repo analysis written to {output_path}")

    elif target.is_file():
        print("Analyzing single file...")
        code = target.read_text(encoding="utf-8")
        result = analyze_infrastructure(code, iac_type=args.iac_type)

        output_path = target.with_suffix(target.suffix + ".analysis.json")
        output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Done. File analysis written to {output_path}")
    else:
        print("If you want to analyze a directory, use --repo.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
