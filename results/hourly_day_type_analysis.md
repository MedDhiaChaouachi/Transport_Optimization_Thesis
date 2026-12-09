# Hourly Traffic Intensity by Day Type

## Method

The analysis used 45,941,664 traffic observations from 2022-06-01 to 2024-10-31. For each date and hour, traffic intensity was first averaged across all available sensor observations. The hourly values were then averaged across dates within each day type, giving each date equal weight. The dataset's explicit Holiday labels were retained; all other dates were classified as Working day, Saturday, or Sunday from the calendar weekday, after verifying that the stored weekday agreed with the date. This correction was needed because 120 date labels in the source file disagreed with the calendar-based category. The shaded area in the individual figures represents the interquartile range (25th–75th percentiles) of daily hourly means; it describes date-to-date variability and is not a confidence interval.

## Results

Across the 24-hour day, the highest average daily traffic intensity was observed on working day (406.05 dataset units), whereas the lowest was observed on holiday (262.12 dataset units).
- **Holiday:** the hourly mean peaked at 14:00 (410.77) and reached its minimum at 05:00 (94.18). The mean daily intensity was 262.12 (-35.4% relative to working days); 32 dates were represented.
- **Working day:** the hourly mean peaked at 09:00 (609.86) and reached its minimum at 04:00 (67.12). The mean daily intensity was 406.05 (the working-day reference); 602 dates were represented.
- **Saturday:** the hourly mean peaked at 13:00 (509.17) and reached its minimum at 05:00 (127.95). The mean daily intensity was 330.53 (-18.6% relative to working days); 124 dates were represented.
- **Sunday:** the hourly mean peaked at 14:00 (454.57) and reached its minimum at 05:00 (131.48). The mean daily intensity was 294.50 (-27.5% relative to working days); 126 dates were represented.

## Thesis-ready interpretation

Figure X compares the mean hourly traffic-intensity profiles for holidays, working days, Saturdays, and Sundays. Traffic intensity decreases overnight and rises during the morning. The working-day profile has the strongest peak at 09:00 (609.86); its mean daily intensity (406.05) exceeds the Saturday, Sunday, and holiday averages by 18.6%, 27.5%, and 35.4%, respectively. The Saturday profile peaks at 13:00 (509.17), whereas the Sunday and holiday profiles peak at 14:00 (454.57) and 14:00 (410.77), respectively. Across the four groups, the mean daily intensity is highest on working day and lowest on holiday. The shaded bands show date-to-date variability within each group.

These results are descriptive and should not be interpreted as evidence that day type alone causes the observed differences. Traffic intensity may also vary with season, weather, sensor coverage, and individual events. The interquartile bands represent dispersion across dates rather than statistical confidence intervals; inferential claims would require an appropriate statistical test that accounts for repeated observations and temporal dependence.

The source day-type labels required correction: 120 dates were reclassified using the calendar weekday. Consequently, the figures use the corrected calendar-based categories rather than the unverified Saturday/working-day labels in the raw file. Holiday dates retain the dataset's Holiday label; they were not independently matched against a public-holiday calendar.

## Figure captions

**Figure X(a–d).** Mean hourly traffic intensity on holidays, working days, Saturdays, and Sundays. The solid line represents the mean across dates at each hour; the shaded band represents the 25th–75th percentile range of daily hourly means.

**Figure Y.** Comparison of mean hourly traffic intensity across the four day types. Each curve represents the mean of date-level hourly means.
