"""Run the three Syntecxhub Week 1 projects on a sales CSV or Excel file."""

from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from timeit import repeat

import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
REQUIRED_COLUMNS = {"sale_id", "order_date", "region", "quantity", "unit_price"}
MIN_SALE_AMOUNT = 200


def read_table(path, **options):
    """Read a CSV or the first worksheet of an XLSX file."""
    extension = path.suffix.lower()
    if extension == ".csv":
        return pd.read_csv(path, **options)
    if extension == ".xlsx":
        return pd.read_excel(path, **options)
    raise ValueError(f"Expected a .csv or .xlsx input, received {path.name!r}.")


def clean_sales(input_path, output_dir):
    """Project 3: standardize the sales data and log each cleaning operation."""
    sales = read_table(input_path, dtype="string")
    sales.columns = (
        sales.columns.str.strip().str.lower().str.replace(r"\W+", "_", regex=True)
        .str.strip("_")
    )
    if sales.columns.has_duplicates:
        raise ValueError("Two source columns have the same standardized name.")
    missing_columns = REQUIRED_COLUMNS - set(sales.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing_columns))}.")

    sales = sales.apply(lambda column: column.str.strip()).replace("", pd.NA)
    initial_missing = sales[sorted(REQUIRED_COLUMNS)].isna().sum()
    sales["region"] = sales["region"].str.title()
    dates = pd.to_datetime(sales["order_date"], format="mixed", dayfirst=True, errors="coerce")
    quantity = pd.to_numeric(sales["quantity"], errors="coerce")
    quantity = quantity.where(quantity.ge(1) & quantity.mod(1).eq(0))
    price_text = sales["unit_price"].str.replace(r"[$,]", "", regex=True)
    price = pd.to_numeric(price_text, errors="coerce")
    price = price.where(price.ge(0) & np.isfinite(price))

    log = [f"Input rows: {len(sales)}", "Standardized headers to lowercase snake_case."]
    log.append("Missing values before parsing: " + ", ".join(
        f"{column}={count}" for column, count in initial_missing.items()
    ))
    for column, parsed in (("order_date", dates), ("quantity", quantity), ("unit_price", price)):
        invalid = (sales[column].notna() & parsed.isna()).sum()
        log.append(f"Converted {column}; {invalid} invalid nonblank value(s) became missing.")
        sales[column] = parsed

    parsed_rows = len(sales)
    sales = sales.dropna(subset=["sale_id", "order_date", "quantity"])
    log.append(f"Dropped rows missing a sale ID, valid date or positive whole quantity: {parsed_rows - len(sales)}")
    rows_before_duplicates = len(sales)
    sales = sales.drop_duplicates().copy()
    log.append(f"Removed duplicate rows: {rows_before_duplicates - len(sales)}")
    if sales.empty:
        raise ValueError("No sales remain after checking required fields.")

    missing_prices = sales["unit_price"].isna().sum()
    if missing_prices:
        typical_price = sales["unit_price"].median()
        if pd.isna(typical_price):
            raise ValueError("At least one retained sale needs a valid unit price for median imputation.")
        sales["unit_price"] = sales["unit_price"].fillna(typical_price)
        log.append(f"Imputed {missing_prices} missing unit prices using the median ({typical_price:.2f}).")
    else:
        log.append("Unit prices imputed: 0")
    log.append(f"Filled missing regions with 'Unknown': {sales['region'].isna().sum()}")
    sales["region"] = sales["region"].fillna("Unknown")
    sales["quantity"] = sales["quantity"].astype("int64")
    sales["unit_price"] = sales["unit_price"].astype("float64")

    cleaned_path = output_dir / "cleaned_sales.csv"
    sales.to_csv(cleaned_path, index=False, date_format="%Y-%m-%d")
    log.append(f"Cleaned rows: {len(sales)}")
    log_text = "\n".join(log) + "\n"
    (output_dir / "cleaning_log.txt").write_text(log_text, encoding="utf-8")
    return cleaned_path, log_text


def explore_numpy(sales, output_dir):
    """Project 1: apply array operations and time the same calculation two ways."""
    quantities = np.array(sales["quantity"], dtype=np.int64)
    prices = sales["unit_price"].to_numpy(dtype=np.float64)
    revenue = np.round(quantities * prices, 2)
    scenario_factors = np.array([1.0, 0.90])
    scenarios = np.round(revenue.reshape(-1, 1) * scenario_factors, 2)
    normal_total, discounted_total = scenarios.sum(axis=0)

    print("\nPROJECT 1 / NumPy Data Explorer")
    print(f"First line total: {revenue[0]:.2f}")
    print(f"First three line totals: {revenue[:3]}")
    print(f"Scenario array shape: {scenarios.shape}")
    print(f"Totals by scenario: {normal_total:.2f} regular, {discounted_total:.2f} discounted")
    print(f"Mean: {revenue.mean():.2f} | Median: {np.median(revenue):.2f} | Population SD: {revenue.std():.2f}")

    array_path = output_dir / "sales_amounts.npy"
    np.save(array_path, revenue, allow_pickle=False)
    restored = np.load(array_path, allow_pickle=False)
    np.testing.assert_array_equal(restored, revenue)
    print(f"Saved and reloaded {restored.size} values from {array_path.name}.")

    values = np.arange(100_000, dtype=np.float64)
    python_values = values.tolist()

    def numpy_sum_of_squares():
        return np.square(values).sum()

    def python_sum_of_squares():
        return sum(value * value for value in python_values)

    np.testing.assert_allclose(numpy_sum_of_squares(), python_sum_of_squares(), rtol=1e-12)
    runs = 20
    numpy_ms = median(repeat(numpy_sum_of_squares, repeat=5, number=runs)) * 1000 / runs
    python_ms = median(repeat(python_sum_of_squares, repeat=5, number=runs)) * 1000 / runs
    print(f"Sum of squares of 100,000 values: NumPy {numpy_ms:.3f} ms, Python list {python_ms:.3f} ms per run.")
    print(f"NumPy speedup on this run: {python_ms / numpy_ms:.1f}x")


def analyze_pandas(sales, output_dir):
    """Project 2: inspect, summarize, select, filter and export sales."""
    sales = sales.assign(sales_amount=(sales["quantity"] * sales["unit_price"]).round(2))
    numeric_columns = ["quantity", "unit_price", "sales_amount"]
    summary = sales[numeric_columns].agg(["mean", "median", "min", "max", "count"]).T
    summary["count"] = summary["count"].astype("int64")
    selected_columns = ["sale_id", "order_date", "region", "sales_amount"]
    sample_slice = sales[selected_columns].iloc[1:4]
    filtered = sales.loc[sales["sales_amount"].ge(MIN_SALE_AMOUNT), selected_columns]

    print("\nPROJECT 2 / Pandas CSV reader and basic analysis")
    print("First five rows:\n" + sales.head().to_string(index=False))
    print("Last five rows:\n" + sales.tail().to_string(index=False))
    print("Column types:\n" + sales.dtypes.to_string())
    print("Summary statistics:\n" + summary.round(2).to_string())
    print("Rows 2 through 4, selected columns:\n" + sample_slice.to_string(index=False))
    print(f"Rows with sales_amount >= {MIN_SALE_AMOUNT}: {len(filtered)}")

    filtered.to_csv(output_dir / "filtered_sales.csv", index=False, date_format="%Y-%m-%d")
    excel_rows = filtered.assign(order_date=filtered["order_date"].dt.date)
    with pd.ExcelWriter(output_dir / "filtered_sales.xlsx", engine="openpyxl") as writer:
        excel_rows.to_excel(writer, sheet_name="Filtered sales", index=False, freeze_panes=(1, 0))
        sheet = writer.sheets["Filtered sales"]
        for cells in sheet.columns:
            sheet.column_dimensions[cells[0].column_letter].width = max(
                len(str(cell.value)) for cell in cells
            ) + 3
        for date_cell in sheet["B"][1:]:
            date_cell.number_format = "yyyy-mm-dd"
        for amount_cell in sheet["D"][1:]:
            amount_cell.number_format = "#,##0.00"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, default=PROJECT_DIR / "sample_sales.csv")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_DIR / "outputs")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    try:
        cleaned_path, cleaning_log = clean_sales(args.input, args.output_dir)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Error: {error}\n")

    sales = read_table(cleaned_path, dtype={"sale_id": "string"}, parse_dates=["order_date"])
    explore_numpy(sales, args.output_dir)
    analyze_pandas(sales, args.output_dir)
    print("\nPROJECT 3 / Data cleaning utility")
    print(cleaning_log, end="")
    print(f"\nOutput folder: {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
