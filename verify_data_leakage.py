"""
SIFT: Static Data Leakage Verification

Checks whether held-out application-library associations
appear in training samples or dependency contexts.

This script does not modify datasets, train models,
or update model parameters.
"""

import argparse
import json
from pathlib import Path
from collections import defaultdict


ROOT = Path(__file__).resolve().parents[1]


def read_json_records(file_path):
    """Read newline-delimited JSON records."""

    with open(file_path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            if not line:
                continue

            try:
                yield json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON in {file_path}, "
                    f"line {line_number}"
                ) from error


def load_test_data(test_path, rm):
    """Collect held-out dependencies for each application."""

    held_out = defaultdict(set)

    report = {
        "test_records": 0,
        "test_applications": 0,
        "repeated_test_application_records": 0,
        "observed_removed_overlap_records": 0,
        "incorrect_mask_size_records": 0,
    }

    for record in read_json_records(test_path):

        app_id = record["app_id"]

        observed = set(record["tpl_list"])
        removed = set(record["removed_tpl_list"])

        report["test_records"] += 1

        if app_id in held_out:
            report["repeated_test_application_records"] += 1

        if observed.intersection(removed):
            report["observed_removed_overlap_records"] += 1

        if len(removed) != rm:
            report["incorrect_mask_size_records"] += 1

        held_out[app_id].update(removed)

    report["test_applications"] = len(held_out)

    if report["test_records"] == 0:
        raise ValueError(f"Empty testing dataset: {test_path}")

    return held_out, report


def verify_fold(training_dir, testing_dir, fold, rms,
                require_disjoint_apps=False):
    """Verify training and testing separation for one fold."""

    training_path = training_dir / f"training_{fold}.json"

    if not training_path.is_file():
        raise FileNotFoundError(training_path)

    held_out_by_rm = {}
    reports = {}
    overlapping_apps = {}

    for rm in rms:

        testing_path = (
            testing_dir / f"testing_{fold}_{rm}.json"
        )

        if not testing_path.is_file():
            raise FileNotFoundError(testing_path)

        held_out, report = load_test_data(testing_path, rm)

        held_out_by_rm[rm] = held_out
        overlapping_apps[rm] = set()

        report.update({
            "fold": fold,
            "removed_dependencies": rm,
            "training_file": training_path.name,
            "testing_file": testing_path.name,
            "training_records": 0,
            "training_applications": 0,
            "overlapping_application_ids": 0,
            "held_out_positive_training_records": 0,
            "held_out_negative_training_records": 0,
            "held_out_training_context_records": 0,
        })

        reports[rm] = report

    training_apps = set()
    training_records = 0

    # Read the training partition once per fold.
    for record in read_json_records(training_path):

        app_id = record["app_id"]
        target_tpl = record["target_tpl"]
        context = set(record["tpl_list"])
        label = record["label"]

        if label not in (0, 1):
            raise ValueError(
                f"Invalid training label in fold {fold}: {label}"
            )

        training_records += 1
        training_apps.add(app_id)

        for rm in rms:

            held_out = held_out_by_rm[rm]

            if app_id not in held_out:
                continue

            overlapping_apps[rm].add(app_id)

            removed = held_out[app_id]
            report = reports[rm]

            # Check positive and negative training samples.
            if target_tpl in removed:

                if label == 1:
                    report[
                        "held_out_positive_training_records"
                    ] += 1

                elif label == 0:
                    report[
                        "held_out_negative_training_records"
                    ] += 1

            # Check whether held-out dependencies appear
            # in training dependency contexts.
            if context.intersection(removed):
                report[
                    "held_out_training_context_records"
                ] += 1

    if training_records == 0:
        raise ValueError(f"Empty training dataset: {training_path}")

    results = []

    for rm in rms:

        report = reports[rm]

        report["training_records"] = training_records

        report["training_applications"] = len(training_apps)

        report["overlapping_application_ids"] = len(
            overlapping_apps[rm]
        )

        violations = (
            report["held_out_positive_training_records"]
            + report["held_out_negative_training_records"]
            + report["held_out_training_context_records"]
            + report["observed_removed_overlap_records"]
            + report["incorrect_mask_size_records"]
        )

        report["edge_checks_passed"] = violations == 0

        report["application_disjointness_passed"] = (
            report["overlapping_application_ids"] == 0
        )

        passed = report["edge_checks_passed"]

        if require_disjoint_apps:
            passed = (
                passed
                and report["application_disjointness_passed"]
            )

        report["status"] = "PASS" if passed else "FAIL"

        results.append(report)

    return results


def main():

    parser = argparse.ArgumentParser(
        description="Verify SIFT dataset partitions for leakage."
    )

    parser.add_argument(
        "--training-dir",
        type=Path,
        default=ROOT / "training data"
    )

    parser.add_argument(
        "--testing-dir",
        type=Path,
        default=ROOT / "testing data"
    )

    parser.add_argument(
        "--folds",
        default="0,1,2,3,4"
    )

    parser.add_argument(
        "--rms",
        default="1,3,5"
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results" / "data_leakage_report.json"
    )

    parser.add_argument(
        "--require-disjoint-apps",
        action="store_true",
        help="Require non-overlapping training and testing app IDs."
    )

    args = parser.parse_args()

    folds = [int(fold) for fold in args.folds.split(",")]
    rms = [int(rm) for rm in args.rms.split(",")]

    all_reports = []

    print("=" * 65)
    print("SIFT DATA LEAKAGE VERIFICATION")
    print("=" * 65)

    for fold in folds:

        results = verify_fold(
            args.training_dir,
            args.testing_dir,
            fold,
            rms,
            args.require_disjoint_apps
        )

        for report in results:

            all_reports.append(report)

            print(
                f"\nFold {report['fold']} | "
                f"rm={report['removed_dependencies']}"
            )

            for key, value in report.items():
                print(f"  {key}: {value}")

    all_passed = all(
        report["status"] == "PASS"
        for report in all_reports
    )

    final_report = {
        "folds": folds,
        "masking_settings": rms,
        "require_disjoint_apps": args.require_disjoint_apps,
        "total_configurations": len(all_reports),
        "overall_status": "PASS" if all_passed else "FAIL",
        "results": all_reports,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as file:
        json.dump(final_report, file, indent=4)

    print("\n" + "=" * 65)

    print(
        "Overall status:",
        final_report["overall_status"]
    )

    print(f"Report saved to: {args.output}")

    print("=" * 65)

    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
