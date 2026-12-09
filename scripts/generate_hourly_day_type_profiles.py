"""Generate thesis-ready hourly traffic profiles by calendar day type."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


DAY_TYPES = ("Holiday", "Working day", "Saturday", "Sunday")
COLORS = {
    "Holiday": "#7A5195",
    "Working day": "#1F77B4",
    "Saturday": "#2A9D8F",
    "Sunday": "#E76F51",
}
LABELS = {
    "Holiday": "Holiday",
    "Working day": "Working day",
    "Saturday": "Saturday",
    "Sunday": "Sunday",
}
GROUP_COLUMNS = ["date", "day_type", "hour"]


def parse_args() -> argparse.Namespace:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        default=project_root / "data" / "final_transport_data.csv",
        help="Processed traffic CSV (default: data/final_transport_data.csv).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=project_root / "results",
        help="Directory for generated figures and analysis.",
    )
    parser.add_argument(
        "--chunksize",
        type=int,
        default=500_000,
        help="CSV rows read at a time; lower this if memory is limited.",
    )
    return parser.parse_args()


def collapse_partials(partials: list[pd.DataFrame]) -> pd.DataFrame:
    combined = pd.concat(partials, ignore_index=True)
    return (
        combined.groupby(GROUP_COLUMNS, as_index=False, observed=True)
        .agg(total=("total", "sum"), observations=("observations", "sum"))
    )


def collect_daily_means(
    data_path: Path, chunksize: int
) -> tuple[pd.DataFrame, pd.DataFrame, int, str, str]:
    if not data_path.is_file():
        raise FileNotFoundError(f"Traffic dataset not found: {data_path}")
    if chunksize < 1:
        raise ValueError("--chunksize must be a positive integer.")

    partials: list[pd.DataFrame] = []
    rows_read = 0
    observed_day_types: set[str] = set()
    date_labels: dict[str, tuple[str, int, str]] = {}
    start_date: str | None = None
    end_date: str | None = None

    reader = pd.read_csv(
        data_path,
        usecols=["date", "traffic_intensity", "day_type", "hour", "weekday"],
        dtype={"date": "string", "day_type": "string"},
        chunksize=chunksize,
    )

    for chunk_number, chunk in enumerate(reader, start=1):
        rows_read += len(chunk)
        intensity = pd.to_numeric(chunk["traffic_intensity"], errors="coerce")
        hours = pd.to_numeric(chunk["hour"], errors="coerce")
        stored_weekdays = pd.to_numeric(chunk["weekday"], errors="coerce")
        date_text = chunk["date"].str.slice(0, 10)
        dates = pd.to_datetime(date_text, format="%Y-%m-%d", errors="coerce")
        source_day_types = chunk["day_type"].str.strip()
        calendar_weekdays = dates.dt.dayofweek

        invalid = (
            intensity.isna()
            | hours.isna()
            | stored_weekdays.isna()
            | dates.isna()
            | source_day_types.isna()
            | ~hours.between(0, 23)
            | (hours % 1 != 0)
            | ~stored_weekdays.between(0, 6)
            | (stored_weekdays != calendar_weekdays)
        )
        if invalid.any():
            raise ValueError(
                f"Found {int(invalid.sum())} invalid date/hour/weekday/day-type/intensity "
                f"rows in CSV chunk {chunk_number}; no rows were silently dropped."
            )

        found_types = set(source_day_types.unique())
        unexpected = found_types.difference(DAY_TYPES)
        if unexpected:
            raise ValueError(
                "Unexpected day_type label(s) in the dataset: "
                + ", ".join(sorted(unexpected))
            )
        observed_day_types.update(found_types)

        chunk_dates = dates.dt.strftime("%Y-%m-%d")
        calendar_day_types = pd.Series(
            "Working day", index=chunk.index, dtype="string"
        )
        calendar_day_types.loc[calendar_weekdays == 5] = "Saturday"
        calendar_day_types.loc[calendar_weekdays == 6] = "Sunday"
        day_types = source_day_types.where(
            source_day_types == "Holiday", calendar_day_types
        )

        date_metadata = pd.DataFrame(
            {
                "date": chunk_dates,
                "source_day_type": source_day_types,
                "weekday": calendar_weekdays,
                "analysis_day_type": day_types,
            }
        ).drop_duplicates()
        if date_metadata["date"].duplicated().any():
            raise ValueError(
                f"Conflicting day-type labels occur on dates in CSV chunk {chunk_number}."
            )
        for date, source_type, weekday, analysis_type in date_metadata.itertuples(
            index=False, name=None
        ):
            metadata = (str(source_type), int(weekday), str(analysis_type))
            if date in date_labels and date_labels[date] != metadata:
                raise ValueError(f"Conflicting day-type data found for {date}.")
            date_labels[str(date)] = metadata

        chunk_start = chunk_dates.min()
        chunk_end = chunk_dates.max()
        start_date = min(start_date, chunk_start) if start_date else chunk_start
        end_date = max(end_date, chunk_end) if end_date else chunk_end

        daily_part = pd.DataFrame(
            {
                "date": chunk_dates,
                "day_type": day_types,
                "hour": hours.astype("int8"),
                "total": intensity,
                "observations": 1,
            }
        )
        partials.append(
            daily_part.groupby(GROUP_COLUMNS, as_index=False, observed=True)
            .agg(total=("total", "sum"), observations=("observations", "sum"))
        )

        if len(partials) >= 20:
            partials = [collapse_partials(partials)]

        if chunk_number % 10 == 0:
            print(f"Read {rows_read:,} rows...")

    if not partials:
        raise ValueError(f"No traffic observations were read from {data_path}.")

    daily = collapse_partials(partials)
    daily["daily_hour_mean"] = daily["total"] / daily["observations"]

    missing_types = set(DAY_TYPES).difference(observed_day_types)
    if missing_types:
        raise ValueError(
            "The dataset contains no records for: "
            + ", ".join(sorted(missing_types))
            + ". The four requested profiles cannot all be generated."
        )

    date_coverage = pd.DataFrame(
        [
            (date, source_type, weekday, analysis_type)
            for date, (source_type, weekday, analysis_type) in date_labels.items()
        ],
        columns=["date", "source_day_type", "weekday", "analysis_day_type"],
    ).sort_values("date")
    date_coverage["reclassified"] = (
        date_coverage["source_day_type"] != date_coverage["analysis_day_type"]
    )
    return daily, date_coverage, rows_read, start_date or "", end_date or ""


def summarize_hourly_profiles(daily: pd.DataFrame) -> pd.DataFrame:
    summary = (
        daily.groupby(["day_type", "hour"], observed=True)["daily_hour_mean"]
        .agg(
            mean="mean",
            median="median",
            q25=lambda values: values.quantile(0.25),
            q75=lambda values: values.quantile(0.75),
            std="std",
            n_days="count",
        )
        .reset_index()
    )
    return summary


def save_figures(summary: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    hours = list(range(24))

    for day_type in DAY_TYPES:
        profile = summary.loc[summary["day_type"] == day_type].set_index("hour")
        profile = profile.reindex(hours)
        if profile["mean"].isna().any():
            missing_hours = profile.index[profile["mean"].isna()].tolist()
            raise ValueError(
                f"{day_type} has no observations for hour(s): {missing_hours}"
            )

        peak_hour = int(profile["mean"].idxmax())
        figure, axis = plt.subplots(figsize=(8.5, 5.2))
        axis.fill_between(
            hours,
            profile["q25"].to_numpy(),
            profile["q75"].to_numpy(),
            color=COLORS[day_type],
            alpha=0.18,
            label="Interquartile range across dates",
        )
        axis.plot(
            hours,
            profile["mean"].to_numpy(),
            color=COLORS[day_type],
            linewidth=2.6,
            marker="o",
            markersize=4,
            label="Mean across dates",
        )
        axis.axvline(peak_hour, color="#555555", linestyle="--", linewidth=1)
        axis.set(
            title=f"Hourly Mean Traffic Intensity — {LABELS[day_type]}",
            xlabel="Hour of day",
            ylabel="Traffic intensity (dataset units)",
            xticks=range(0, 24, 2),
            xlim=(0, 23),
        )
        axis.grid(axis="y", alpha=0.25)
        axis.legend(frameon=False, loc="best")
        figure.tight_layout()
        figure.savefig(
            output_dir / f"hourly_traffic_{day_type.lower().replace(' ', '_')}.png",
            dpi=300,
            bbox_inches="tight",
        )
        plt.close(figure)

    figure, axis = plt.subplots(figsize=(10.5, 6.2))
    for day_type in DAY_TYPES:
        profile = summary.loc[summary["day_type"] == day_type].set_index("hour")
        profile = profile.reindex(hours)
        axis.plot(
            hours,
            profile["mean"].to_numpy(),
            color=COLORS[day_type],
            linewidth=2.4,
            marker="o",
            markersize=3.5,
            label=LABELS[day_type],
        )
    axis.set(
        title="Mean Hourly Traffic Intensity by Day Type",
        xlabel="Hour of day",
        ylabel="Traffic intensity (dataset units)",
        xticks=range(0, 24, 2),
        xlim=(0, 23),
    )
    axis.grid(axis="y", alpha=0.25)
    axis.legend(frameon=False, ncol=2)
    figure.tight_layout()
    figure.savefig(
        output_dir / "hourly_traffic_day_type_comparison.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(figure)


def write_analysis(
    summary: pd.DataFrame,
    daily: pd.DataFrame,
    date_coverage: pd.DataFrame,
    rows_read: int,
    start_date: str,
    end_date: str,
    output_dir: Path,
) -> None:
    daily_average = daily.groupby("day_type", observed=True)[
        "daily_hour_mean"
    ].mean()
    working_average = float(daily_average["Working day"])

    lines = [
        "# Hourly Traffic Intensity by Day Type",
        "",
        "## Method",
        "",
        (
            f"The analysis used {rows_read:,} traffic observations from "
            f"{start_date} to {end_date}. For each date and hour, traffic "
            "intensity was first averaged across all available sensor "
            "observations. The hourly values were then averaged across dates "
            "within each day type, giving each date equal weight. The dataset's "
            "explicit Holiday labels were retained; all other dates were "
            "classified as Working day, Saturday, or Sunday from the calendar "
            "weekday, after verifying that the stored weekday agreed with the "
            "date. This correction was needed because "
            f"{int(date_coverage['reclassified'].sum())} date labels in the "
            "source file disagreed with the calendar-based category. The shaded "
            "area in the individual figures represents the interquartile "
            "range (25th–75th percentiles) of daily hourly means; it describes "
            "date-to-date variability and is not a confidence interval."
        ),
        "",
        "## Results",
        "",
    ]

    ordered_average = daily_average.reindex(DAY_TYPES).sort_values(ascending=False)
    highest_type = str(ordered_average.index[0])
    lowest_type = str(ordered_average.index[-1])
    lines.append(
        (
            f"Across the 24-hour day, the highest average daily traffic "
            f"intensity was observed on {LABELS[highest_type].lower()} "
            f"({ordered_average.iloc[0]:.2f} dataset units), whereas the "
            f"lowest was observed on {LABELS[lowest_type].lower()} "
            f"({ordered_average.iloc[-1]:.2f} dataset units)."
        )
    )

    def peak_description(day_type: str) -> str:
        profile = summary.loc[summary["day_type"] == day_type]
        peak = profile.loc[profile["mean"].idxmax()]
        return f"{int(peak['hour']):02d}:00 ({peak['mean']:.2f})"

    working_change = {
        day_type: (
            (float(daily_average[day_type]) - working_average)
            / working_average
            * 100
        )
        for day_type in DAY_TYPES
        if day_type != "Working day"
    }

    for day_type in DAY_TYPES:
        profile = summary.loc[summary["day_type"] == day_type]
        peak = profile.loc[profile["mean"].idxmax()]
        trough = profile.loc[profile["mean"].idxmin()]
        percent_change = (
            (float(daily_average[day_type]) - working_average)
            / working_average
            * 100
        )
        if day_type == "Working day":
            comparison = "the working-day reference"
        else:
            comparison = f"{percent_change:+.1f}% relative to working days"
        day_count = int(daily.loc[daily["day_type"] == day_type, "date"].nunique())
        lines.append(
            (
                f"- **{LABELS[day_type]}:** the hourly mean peaked at "
                f"{int(peak['hour']):02d}:00 ({peak['mean']:.2f}) and reached "
                f"its minimum at {int(trough['hour']):02d}:00 "
                f"({trough['mean']:.2f}). The mean daily intensity was "
                f"{daily_average[day_type]:.2f} ({comparison}); "
                f"{day_count:,} dates were represented."
            )
        )

    lines.extend(
        [
            "",
            "## Thesis-ready interpretation",
            "",
            (
                "Figure X compares the mean hourly traffic-intensity profiles "
                "for holidays, working days, Saturdays, and Sundays. "
                "Traffic intensity decreases overnight and rises during the "
                "morning. The working-day profile has the strongest peak at "
                f"{peak_description('Working day')}; its mean daily intensity "
                f"({daily_average['Working day']:.2f}) exceeds the Saturday, "
                "Sunday, and holiday averages by "
                f"{-working_change['Saturday']:.1f}%, "
                f"{-working_change['Sunday']:.1f}%, and "
                f"{-working_change['Holiday']:.1f}%, respectively. The "
                "Saturday profile peaks at "
                f"{peak_description('Saturday')}, whereas the Sunday and "
                "holiday profiles peak at "
                f"{peak_description('Sunday')} and "
                f"{peak_description('Holiday')}, respectively. Across the "
                "four groups, the mean daily intensity is highest on "
                f"{LABELS[highest_type].lower()} and lowest on "
                f"{LABELS[lowest_type].lower()}. The shaded bands show "
                "date-to-date variability within each group."
            ),
            "",
            (
                "These results are descriptive and should not be interpreted "
                "as evidence that day type alone causes the observed "
                "differences. Traffic intensity may also vary with season, "
                "weather, sensor coverage, and individual events. The "
                "interquartile bands represent dispersion across dates rather "
                "than statistical confidence intervals; inferential claims "
                "would require an appropriate statistical test that accounts "
                "for repeated observations and temporal dependence."
            ),
            "",
            (
                "The source day-type labels required correction: "
                f"{int(date_coverage['reclassified'].sum())} dates were "
                "reclassified using the calendar weekday. Consequently, the "
                "figures use the corrected calendar-based categories rather "
                "than the unverified Saturday/working-day labels in the raw "
                "file. Holiday dates retain the dataset's Holiday label; "
                "they were not independently matched against a public-holiday "
                "calendar."
            ),
            "",
            "## Figure captions",
            "",
            (
                "**Figure X(a–d).** Mean hourly traffic intensity on "
                "holidays, working days, Saturdays, and Sundays. "
                "The solid line represents the mean across dates at each "
                "hour; the shaded band represents the 25th–75th percentile "
                "range of daily hourly means."
            ),
            "",
            (
                "**Figure Y.** Comparison of mean hourly traffic intensity "
                "across the four day types. Each curve represents the mean "
                "of date-level hourly means."
            ),
            "",
        ]
    )
    (output_dir / "hourly_day_type_analysis.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> None:
    args = parse_args()
    daily, date_coverage, rows_read, start_date, end_date = collect_daily_means(
        args.data, args.chunksize
    )
    summary = summarize_hourly_profiles(daily)
    save_figures(summary, args.output_dir)
    date_coverage.to_csv(
        args.output_dir / "hourly_traffic_day_type_date_coverage.csv", index=False
    )
    summary.to_csv(
        args.output_dir / "hourly_traffic_day_type_summary.csv", index=False
    )
    write_analysis(
        summary,
        daily,
        date_coverage,
        rows_read,
        start_date,
        end_date,
        args.output_dir,
    )
    print(f"Processed {rows_read:,} rows ({start_date} to {end_date}).")
    print(f"Saved four day-type figures and the comparison to {args.output_dir}.")
    print(f"Saved the hourly summary and thesis-ready analysis to {args.output_dir}.")
    print(
        summary.pivot(index="hour", columns="day_type", values="mean")
        .reindex(columns=DAY_TYPES)
        .round(2)
        .to_string()
    )


if __name__ == "__main__":
    main()
