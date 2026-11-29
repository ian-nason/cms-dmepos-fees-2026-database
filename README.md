# CMS DMEPOS Fee Schedules 2026

Complete recognized CSV products in all four official 2026 quarterly archives: DMEPOS rates, former CBA rates, national mail-order diabetic testing supplies, former CBA ZIP crosswalks, rural ZIP lists, and January PEN rates. 2026 only; no earlier-year completeness claim.

**144,797 product rows in 21 tables.** Rates are payment schedules, not observed utilization or spending, and do not establish individual coverage. Quarter and revision context matters; never sum different schedules, modifiers, geographic rates or quarters. Wide CSV state columns preserve rural/nonrural and source distinctions. TXT and XLSX alternatives are retained in source ZIPs but are not counted as additional tables. Headers are trimmed and empty/duplicate header positions receive explicit names; original headers and every source record, preamble, note and blank row are preserved in provenance and _source_rows. Third-party HCPCS/CPT descriptions and notices remain subject to their source terms.

[Official CMS source](https://www.cms.gov/medicare/payment/fee-schedules/dmepos/dmepos-fee-schedule). Original ZIPs, immutable SHA256 manifests and full validation records accompany this release. Independent CSV parsing was compared with all database cells; every source CSV record is reconstructible from _source_rows. Companion workbooks/PDFs are retained but not automatically counted as distinct data. Source table boundaries remain explicit. Technical metadata/audit tables are excluded from catalog counts.

```python
import datapond
con = datapond.connect('cms-dmepos-fees-2026')
try:
    con.execute("SET threads=1; SET memory_limit='128MiB'; SET max_temp_directory_size='0B'")
    print(con.execute('SELECT * FROM fees_dme26_a_a646dff868c0_1 LIMIT 5').fetchall())
finally:
    con.close()
```

```r
library(datapond)
con <- dp_connect('cms-dmepos-fees-2026')
tryCatch({
  DBI::dbExecute(con, "SET threads=1")
  DBI::dbExecute(con, "SET memory_limit='128MiB'")
  DBI::dbExecute(con, "SET max_temp_directory_size='0B'")
  print(DBI::dbGetQuery(con, "SELECT * FROM fees_dme26_a_a646dff868c0_1 LIMIT 5"))
}, finally=dp_disconnect(con))
```

Public-client tests are recorded at publication. Queries return bounded samples; remote scans can still occur. Preserve CMS attribution and original third-party notices; no blanket CC0 claim. No patient-level restricted claims or employer data were used.

| Table | Official CSV member | Rows |
|---|---|---:|
| `fees_dme26_a_a646dff868c0_1` | Former CBA Fee schedule File- JAN2026.csv | 617 |
| `fees_dme26_a_a646dff868c0_2` | Former CBA National Mail-Order DTS Fee Schedule- JAN2026.csv | 8 |
| `fees_dme26_a_a646dff868c0_3` | Former CBA ZIP Code File- JAN2026.csv | 16124 |
| `fees_dme26_a_a646dff868c0_4` | DMEPOS26_JAN.csv | 3515 |
| `fees_dme26_a_a646dff868c0_5` | DME Rural ZIP Code Quarter 1 2026.csv | 15911 |
| `fees_dme26_a_a646dff868c0_6` | DMEPEN26_JAN.csv | 50 |
| `fees_dme26_b_b866d4cd6cb8_1` | Former CBA Fee Schedule File - APR2026.csv | 617 |
| `fees_dme26_b_b866d4cd6cb8_2` | Former CBA National Mail-Order DTS Fee Schedule- APR2026.csv | 8 |
| `fees_dme26_b_b866d4cd6cb8_3` | Former CBA ZIP Code File - APR2026.csv | 16124 |
| `fees_dme26_b_b866d4cd6cb8_4` | DME Rural Zip Code Quarter 2 2026.csv | 15909 |
| `fees_dme26_b_b866d4cd6cb8_5` | DMEPOS_APR.csv | 3531 |
| `fees_dme26_c_057b00beb8bd_1` | DMEPOS_JUL.csv | 3531 |
| `fees_dme26_c_057b00beb8bd_2` | Former CBA Fee Schedule File - JUL2026.csv | 617 |
| `fees_dme26_c_057b00beb8bd_3` | Former CBA National Mail-Order DTS Fee Schedule - JUL2026.csv | 8 |
| `fees_dme26_c_057b00beb8bd_4` | Former CBA ZIP Code File  - JUL2026.csv | 16124 |
| `fees_dme26_c_057b00beb8bd_5` | DME Rural Zip Code Quarter 3 2026.csv | 15909 |
| `fees_dme26_d_257a6a8b5aa5_1` | Former CBA National Mail-Order DTS Fee Schedule - OCT2026.csv | 8 |
| `fees_dme26_d_257a6a8b5aa5_2` | Former CBA ZIP Code File - OCT2026.csv | 16124 |
| `fees_dme26_d_257a6a8b5aa5_3` | DMEPOS_OCT.csv | 3538 |
| `fees_dme26_d_257a6a8b5aa5_4` | DME Rural Zip Code Quarter 4 2026.csv | 15907 |
| `fees_dme26_d_257a6a8b5aa5_5` | Former CBA Fee Schedule File - OCT2026.csv | 617 |

The build uses one thread, bounded memory/spill and a 5 GiB reserve in the cloud workspace. Original source archives are retained. Reproduction uses the included builders and frozen inventories in the documented original workspace layout; no builder publishes. BACKLOG.json records remaining scope.

Immutable release: https://huggingface.co/datasets/Nason/cms-dmepos-fees-2026-database/tree/720da3609e28262d493933e81726fe63de058e81


### Standalone source checkout

Install requirements.txt and run the family-specific build_*.py script from this checkout. Frozen source inventories resolve beside the script. build.py supplies shared helpers; its utilization plan is required only when running utilization builds. Program archives are built by build_program.py followed by build_program_archive.py. Builders refresh from the inventoried official URLs; for exact past releases use the retained immutable source archives and verify source-lock hashes. The published database and original source archives are unchanged by this source-layout repair.
