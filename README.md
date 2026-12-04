# Syntecxhub Week 1 Data Science

Three Python projects from the Syntecxhub Data Science internship. The projects use a fictional sales dataset with 11 records to demonstrate data cleaning, NumPy array operations, and Pandas analysis.

| Assignment task | Project | Output |
| --- | --- | --- |
| 1 | [NumPy Data Explorer](#1-numpy-data-explorer) | [Saved NumPy array](outputs/sales_amounts.npy) |
| 2 | [Pandas CSV Reader and Basic Analysis](#2-pandas-csv-reader-and-basic-analysis) | [Filtered CSV](outputs/filtered_sales.csv) and [Excel workbook](outputs/filtered_sales.xlsx) |
| 3 | [Data Cleaning Utility](#3-data-cleaning-utility) | [Cleaned CSV](outputs/cleaned_sales.csv) and [cleaning log](outputs/cleaning_log.txt) |

## Run the projects

Run these commands from the repository folder. Tested with Python 3.13.

```powershell
python -m pip install -r requirements.txt
python week_1.py
```

The script reads [`sample_sales.csv`](sample_sales.csv), runs the cleaning utility first, and uses the eight cleaned records for both analyses. It prints the results in the terminal and saves the files to `outputs/`. To use your own `.csv` or `.xlsx` file, pass an input path and an output folder.

```powershell
python week_1.py my_sales.xlsx --output-dir my_results
```

The CSV or first Excel worksheet must provide `Sale ID`, `Order Date`, `Region`, `Quantity`, and `Unit Price`. Use `YYYY-MM-DD` or `DD/MM/YYYY` for dates stored as text and a decimal point for prices.

## 1. NumPy Data Explorer

### Assignment tasks

- Create, index, and slice NumPy arrays.
- Perform mathematical, axis-wise, and statistical operations.
- Use reshaping and broadcasting.
- Save and reload a NumPy array.
- Compare performance with a standard Python list.

### Solution and results

The script multiplies quantity and unit price arrays to calculate each sale amount. It indexes the first amount (`240.00`) and slices the first three (`240.00`, `240.00`, `1,200.00`). Reshaping the eight amounts into one column and broadcasting the regular and discount factors creates an `8 × 2` array. Summing with `axis=0` gives one total per scenario.

| Result | Value |
| --- | ---: |
| Regular-price total | 2,752.50 |
| Total after a 10% discount | 2,477.25 |
| Mean sale amount | 344.06 |
| Median sale amount | 220.00 |
| Population standard deviation | 331.14 |

The script saves the eight amounts to [`sales_amounts.npy`](outputs/sales_amounts.npy) and checks that reloading reproduces the original array. It also benchmarks the same sum-of-squares calculation on 100,000 pre-created values. One local run measured **0.079 ms** per call for NumPy and **7.053 ms** for the Python list. Timings vary by machine and workload.

## 2. Pandas CSV Reader and Basic Analysis

### Assignment tasks

- Read CSV or Excel into a DataFrame and inspect its first rows, last rows, and column types.
- Calculate the mean, median, minimum, maximum, and count.
- Filter rows, select columns, and slice a subset.
- Export the filtered results to CSV and Excel.

### Solution and results

The script displays `head()`, `tail()`, and `dtypes`, then calculates summary statistics for the numeric columns. It selects four columns and uses `iloc[1:4]` to show the second through fourth records. Filtering for sale amounts of **200 or more** returns five sales. The [CSV](outputs/filtered_sales.csv) and [Excel](outputs/filtered_sales.xlsx) exports contain the same five records.

| Measure | Mean | Median | Min | Max | Count |
| --- | ---: | ---: | ---: | ---: | ---: |
| Quantity | 2.75 | 2.50 | 1 | 5 | 8 |
| Unit price | 217.50 | 77.50 | 50.00 | 1,200.00 | 8 |
| Sale amount | 344.06 | 220.00 | 150.00 | 1,200.00 | 8 |

## 3. Data Cleaning Utility

### Assignment tasks

- Detect missing values and handle them by dropping, filling, or imputing them.
- Convert dates and numbers to the correct types.
- Remove duplicate rows and standardize column names.
- Save the cleaned dataset and a brief cleaning log.

### Solution and results

The utility trims whitespace, converts headers to `snake_case`, parses dates, and converts quantities and unit prices to numbers. It drops records with a missing sale ID, invalid date, or invalid quantity, then removes duplicate rows. It fills missing regions with `Unknown` and imputes missing or invalid prices using the median of the valid retained prices.

| Cleaning action | Records |
| --- | ---: |
| Input records | 11 |
| Dropped for an invalid date or quantity | 2 |
| Duplicate removed | 1 |
| Missing region filled | 1 |
| Prices imputed at 77.50 | 2 |
| Retained in the cleaned dataset | **8** |

The [cleaned dataset](outputs/cleaned_sales.csv) and [cleaning log](outputs/cleaning_log.txt) are included with the [Python source](week_1.py) and [dependencies](requirements.txt).

*Assignment source · Syntecxhub Data Science Week 1 Task brief, pages 5–7.*
