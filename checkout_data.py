import csv
import pytest
from config import TEST_DATA_CSV

FORM_FIELDS = (
    "full-name",
    "address",
    "city",
    "zip",
    "country",
    "card-number",
    "card-name",
    "expiry",
    "cvv",
)


def _load_csv_rows():
    with open(TEST_DATA_CSV, mode="r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _extract_form_data(row):
    return {field: row[field] for field in FORM_FIELDS}


def get_valid_checkout_cases():
    rows = [r for r in _load_csv_rows() if r["test_type"] == "valid"]
    return [
        pytest.param(_extract_form_data(row), row["description"], id=row["case_id"])
        for row in rows
    ]


def get_required_field_errors():
    rows = [r for r in _load_csv_rows() if r["test_type"] == "required"]
    return {row["target_field"]: row["expected_error"] for row in rows}


def get_invalid_field_cases():
    rows = [r for r in _load_csv_rows() if r["test_type"] == "invalid_field"]
    return [
        pytest.param(
            _extract_form_data(row),
            row["target_field"],
            row["expected_error"],
            id=f"{row['case_id']}_{row['target_field']}",
        )
        for row in rows
    ]


def get_cart_qty_guard_cases():
    rows = [r for r in _load_csv_rows() if r["test_type"] == "cart_qty_guard"]
    return [
        pytest.param(
            row["target_field"],
            row["expected_error"],
            id=row["case_id"],
        )
        for row in rows
    ]


def make_data(**overrides):
    rows = [r for r in _load_csv_rows() if r["test_type"] == "valid"]
    data = _extract_form_data(rows[0])
    data.update(overrides)
    return data
