"""Build a DuckDB database from the country indicator datasets in samples/data."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = PROJECT_ROOT / "samples" / "data"
DEFAULT_DATABASE = PROJECT_ROOT / "db" / "country_metrics.duckdb"


def _read_frame(path: Path, **kwargs: Any) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Arquivo de dados não encontrado: {path}")
    frame = (
        pd.read_csv(path, encoding="utf-8-sig", **kwargs)
        if path.suffix.lower() == ".csv"
        else pd.read_excel(path, **kwargs)
    )
    frame = frame.dropna(axis="columns", how="all")
    frame.columns = [str(column).strip() for column in frame.columns]
    return frame


def _clean_code(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().str.upper().replace("", pd.NA)


def _is_iso3(series: pd.Series) -> pd.Series:
    return _clean_code(series).str.fullmatch(r"[A-Z]{3}", na=False)


def _country_name(
    code: str, country_names: dict[str, str], source_name: object
) -> str | None:
    name = country_names.get(code)
    if pd.isna(name):
        name = source_name
    return str(name).strip() if pd.notna(name) else None


def _country_rows(
    frame: pd.DataFrame,
    code_column: str,
    name_column: str,
    known_country_codes: set[str],
) -> pd.DataFrame:
    frame[code_column] = _clean_code(frame[code_column])
    frame[name_column] = (
        frame[name_column].astype("string").str.strip().replace("", pd.NA)
    )
    has_country_identity = frame[name_column].notna() | frame[code_column].isin(
        known_country_codes
    )
    return frame.loc[_is_iso3(frame[code_column]) & has_country_identity].copy()


def _indicator_code(source: str, label: str) -> str:
    slug = re.sub(r"[^A-Z0-9]+", "_", label.strip().upper()).strip("_")
    return f"{source}_{slug}"


def _prepare_country_tables(
    country_metadata: pd.DataFrame,
    source_tables: dict[str, pd.DataFrame],
) -> pd.DataFrame:
    countries = country_metadata.rename(
        columns={
            "Country Code": "country_code",
            "TableName": "country_name",
            "Region": "region",
            "IncomeGroup": "income_group",
            "SpecialNotes": "special_notes",
        }
    )
    countries = countries[
        ["country_code", "country_name", "region", "income_group", "special_notes"]
    ].copy()
    countries["country_code"] = _clean_code(countries["country_code"])
    countries = countries.loc[_is_iso3(countries["country_code"])]
    countries = countries.drop_duplicates("country_code", keep="first").set_index(
        "country_code"
    )

    code_and_name_columns = {
        "oxford_indices": ("country_code", "country_name"),
        "cpi_2025": ("ISO3", "Country / Territory"),
        "cpi_historical": ("ISO3", "Country / Territory"),
        "gtmi_groups": ("Code", "Economy"),
        "gtmi_data": ("Code", "Economy"),
    }
    for table_name, (code_column, name_column) in code_and_name_columns.items():
        frame = source_tables[table_name]
        if code_column not in frame or name_column not in frame:
            continue
        codes = _clean_code(frame[code_column])
        names = frame[name_column].astype("string").str.strip().replace("", pd.NA)
        for code, name in zip(codes, names):
            if pd.isna(code):
                continue
            if code not in countries.index:
                if pd.isna(name):
                    continue
                countries.loc[code] = {
                    "country_name": name,
                    "region": pd.NA,
                    "income_group": pd.NA,
                    "special_notes": pd.NA,
                }
            elif pd.isna(countries.at[code, "country_name"]) and pd.notna(name):
                countries.at[code, "country_name"] = name

    countries["entity_class"] = "aggregate_or_unclassified"
    countries.loc[
        countries["region"].notna() | countries["income_group"].notna(),
        "entity_class",
    ] = "country_or_territory"
    countries.index.name = "country_code"
    return countries.reset_index()


def _make_metric_rows(
    frame: pd.DataFrame,
    *,
    source: str,
    code_column: str,
    name_column: str,
    year_column: str | None,
    excluded_columns: set[str],
    country_names: dict[str, str],
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    metrics: list[dict[str, Any]] = []
    indicators: list[dict[str, str]] = []
    codes = _clean_code(frame[code_column])
    names = frame[name_column].astype("string").str.strip().replace("", pd.NA)
    years = (
        pd.to_numeric(frame[year_column], errors="coerce")
        if year_column is not None
        else pd.Series(pd.NA, index=frame.index, dtype="Int64")
    )

    for column in frame.columns:
        if column in excluded_columns:
            continue
        values = pd.to_numeric(frame[column], errors="coerce")
        if values.notna().sum() == 0:
            continue

        code = _indicator_code(source, column)
        indicators.append(
            {"indicator_code": code, "indicator_name": column, "source": source}
        )
        has_country_identity = names.notna() | codes.isin(country_names)
        valid_metrics = values.notna() & _is_iso3(codes) & has_country_identity
        for index in frame.index[valid_metrics]:
            country_code = str(codes.at[index])
            year_value = years.at[index]
            metrics.append(
                {
                    "country_code": country_code,
                    "country_name": _country_name(
                        country_code, country_names, names.at[index]
                    ),
                    "year": int(year_value) if pd.notna(year_value) else None,
                    "source": source,
                    "indicator_code": code,
                    "indicator_name": column,
                    "value": float(values.at[index]),
                }
            )
    return metrics, indicators


def _make_wgi_table(
    wgi_wide: pd.DataFrame, indicator_metadata: pd.DataFrame
) -> pd.DataFrame:
    identity_columns = [
        "Country Name",
        "Country Code",
        "Indicator Name",
        "Indicator Code",
    ]
    year_columns = [column for column in wgi_wide.columns if column.isdigit()]
    wgi = wgi_wide.melt(
        id_vars=identity_columns,
        value_vars=year_columns,
        var_name="year",
        value_name="value",
    )
    wgi["Country Code"] = _clean_code(wgi["Country Code"])
    wgi["Country Name"] = (
        wgi["Country Name"].astype("string").str.strip().replace("", pd.NA)
    )
    wgi["year"] = pd.to_numeric(wgi["year"], errors="raise").astype("int64")
    wgi["value"] = pd.to_numeric(wgi["value"], errors="coerce")
    wgi["Indicator Code"] = wgi["Indicator Code"].astype("string").str.strip()
    wgi["Indicator Name"] = wgi["Indicator Name"].astype("string").str.strip()
    wgi = wgi.loc[_is_iso3(wgi["Country Code"]) & wgi["Country Name"].notna()].dropna(
        subset=["Indicator Code", "value"]
    )

    metadata_names = dict(
        zip(indicator_metadata["INDICATOR_CODE"], indicator_metadata["INDICATOR_NAME"])
    )
    wgi["Indicator Name"] = (
        wgi["Indicator Code"].map(metadata_names).fillna(wgi["Indicator Name"])
    )
    return wgi.reset_index(drop=True)


def build_database(data_dir: Path, database_path: Path) -> None:
    oxford = _read_frame(data_dir / "indices_oxford.csv")
    country_metadata = _read_frame(data_dir / "metadata_country_wgi.csv")
    indicator_metadata = _read_frame(data_dir / "metadata_indicator_wgi.csv")
    wgi_wide = _read_frame(data_dir / "wgi_api.csv", skiprows=4)
    cpi_2025 = _read_frame(
        data_dir / "cpi2025_result.xlsx", sheet_name="CPI2025", header=3
    )
    cpi_historical = _read_frame(
        data_dir / "cpi2025_result.xlsx", sheet_name="CPI Historical", header=3
    )
    gtmi_groups = _read_frame(
        data_dir / "gmindex_research.xlsx", sheet_name="GTMI_Groups"
    )
    gtmi_data = _read_frame(data_dir / "gmindex_research.xlsx", sheet_name="GTMI_Data")

    known_country_codes = set(
        _clean_code(country_metadata["Country Code"]).dropna().astype(str)
    )
    oxford = _country_rows(oxford, "country_code", "country_name", known_country_codes)
    cpi_2025 = _country_rows(
        cpi_2025, "ISO3", "Country / Territory", known_country_codes
    )
    cpi_historical = _country_rows(
        cpi_historical, "ISO3", "Country / Territory", known_country_codes
    )
    gtmi_groups = _country_rows(gtmi_groups, "Code", "Economy", known_country_codes)
    gtmi_data = _country_rows(gtmi_data, "Code", "Economy", known_country_codes)

    wgi = _make_wgi_table(wgi_wide, indicator_metadata)
    source_tables = {
        "oxford_indices": oxford,
        "wgi_indicators": wgi,
        "cpi_2025": cpi_2025.dropna(subset=["ISO3"]),
        "cpi_historical": cpi_historical.dropna(subset=["ISO3"]),
        "gtmi_groups": gtmi_groups.dropna(subset=["Code"]),
        "gtmi_data": gtmi_data.dropna(subset=["Code"]),
    }
    countries = _prepare_country_tables(country_metadata, source_tables)
    country_names = dict(zip(countries["country_code"], countries["country_name"]))

    metric_rows: list[dict[str, Any]] = []
    indicator_rows: list[dict[str, str]] = []
    metric_sources = (
        (
            source_tables["oxford_indices"],
            "OXFORD",
            "country_code",
            "country_name",
            None,
            {"country_code", "country_name"},
        ),
        (
            source_tables["cpi_historical"],
            "CPI",
            "ISO3",
            "Country / Territory",
            "Year",
            {"ISO3", "Country / Territory", "Region", "Year"},
        ),
        (
            source_tables["gtmi_groups"],
            "GTMI",
            "Code",
            "Economy",
            "Year",
            {"Code", "Economy", "Year"},
        ),
        (
            source_tables["gtmi_data"],
            "GTMI_DATA",
            "Code",
            "Economy",
            "Year",
            {"Code", "Economy", "Year"},
        ),
    )
    for (
        frame,
        source,
        code_column,
        name_column,
        year_column,
        excluded,
    ) in metric_sources:
        rows, indicators = _make_metric_rows(
            frame,
            source=source,
            code_column=code_column,
            name_column=name_column,
            year_column=year_column,
            excluded_columns=excluded,
            country_names=country_names,
        )
        metric_rows.extend(rows)
        indicator_rows.extend(indicators)

    wgi_indicator_names = dict(zip(wgi["Indicator Code"], wgi["Indicator Name"]))
    for indicator_code, indicator_name in wgi_indicator_names.items():
        indicator_rows.append(
            {
                "indicator_code": _indicator_code("WGI", str(indicator_code)),
                "indicator_name": str(indicator_name),
                "source": "WGI",
            }
        )
    for (
        source_country_name,
        country_code_value,
        indicator_name_value,
        raw_indicator_code_value,
        year_value,
        metric_value,
    ) in wgi.itertuples(index=False, name=None):
        country_code = str(country_code_value)
        raw_indicator_code = str(raw_indicator_code_value)
        indicator_name = str(indicator_name_value)
        metric_rows.append(
            {
                "country_code": country_code,
                "country_name": _country_name(
                    country_code, country_names, source_country_name
                ),
                "year": int(year_value),
                "source": "WGI",
                "indicator_code": _indicator_code("WGI", raw_indicator_code),
                "indicator_name": indicator_name,
                "value": float(metric_value),
            }
        )

    indicators = pd.DataFrame(indicator_rows).drop_duplicates("indicator_code")
    metrics = pd.DataFrame(
        metric_rows,
        columns=[
            "country_code",
            "country_name",
            "year",
            "source",
            "indicator_code",
            "indicator_name",
            "value",
        ],
    )

    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(database_path))
    try:
        connection.execute("BEGIN TRANSACTION")
        tables = {
            "countries": countries,
            "indicators": indicators,
            "country_metrics": metrics,
            "country_metadata_wgi": country_metadata,
            "indicator_metadata_wgi": indicator_metadata,
            **source_tables,
        }
        for table_name, frame in tables.items():
            registered_name = f"input_{table_name}"
            connection.register(registered_name, frame)
            connection.execute(
                f'CREATE OR REPLACE TABLE "{table_name}" AS '
                f'SELECT * FROM "{registered_name}"'
            )
            connection.unregister(registered_name)
        connection.execute("""
            CREATE OR REPLACE TABLE country_metrics_wide AS
            PIVOT country_metrics
            ON indicator_code
            USING any_value(value)
            GROUP BY country_code, country_name, year
            """)
        connection.execute("COMMIT")
    except Exception:
        connection.execute("ROLLBACK")
        raise
    finally:
        connection.close()

    print(f"Banco criado: {database_path}")
    print(f"Países/códigos: {len(countries):,}")
    print(f"Indicadores: {len(indicators):,}")
    print(f"Observações métricas: {len(metrics):,}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Integra métricas de países em tabelas DuckDB correlacionáveis."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help=f"Pasta de entrada (padrão: {DEFAULT_DATA_DIR})",
    )
    parser.add_argument(
        "--database",
        type=Path,
        default=DEFAULT_DATABASE,
        help=f"Arquivo DuckDB de saída (padrão: {DEFAULT_DATABASE})",
    )
    args = parser.parse_args()
    build_database(args.data_dir, args.database)


if __name__ == "__main__":
    main()
