# F372: does Connecticut's open-data site hold files that were loaded twice?

Written December 27, 2026, before the scan (one file was known: State Real Property, `meyk-xprb`).

An audit, not a forecast, so no claims. Rules fixed before looking:
1. Every file of type "dataset" on data.ct.gov. First the number of rows per load time, then the full content of every file with 20 to 60,000 rows.
2. A record counts as repeated only if EVERY public column is the same. System columns are left out.
3. Repeats can be right (a list of visits without a number, for example). A file is called "loaded twice" only if whole loads repeat: at least 90% of one load's records are in another load, record by record.
4. For each such file: what total comes out wrong, by how much, since when (load time given by the site itself).
5. A second count by a helper who sees only the question.
6. State what was found as an error in a file. Nothing here says that money was paid wrongly.

**Change to rule 2, December 27, 2026, before the full contents were read:** the second count of the known file showed that map points move a little between two loads (new address lookup), so "every column the same" would have found 1 repeat instead of 6,813. Map columns are therefore left out of the comparison. Files whose loads have exactly the same number of rows are looked at by hand as well.
