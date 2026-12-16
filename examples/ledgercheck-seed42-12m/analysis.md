# ledgercheck analysis

All rights reserved. You may view the code and run it to evaluate it. Commercial use needs a paid license from Mehmet Tuzunkan: https://www.linkedin.com/in/mstuzunkan

Decision support only, not legal, tax, accounting or assurance advice. No guarantee of compliance, and no guarantee that all errors or duplicate payments are found. False positives and misses are expected; the measured rates are shown.

Every line is an item to check. It is not a finding of fraud or error. A rare_poster line only says that a user id posts rarely.

## Possible duplicate payments

44 possible duplicate payments, 27,609.45 at stake (the amount of each later payment). Largest amounts first.

| Amount | Vendor | Earlier paid | Later paid | Earlier invoice | Later invoice | Earlier amount | Rule | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3,548.68 | Redwood Plastics Co | 2025-03-05 | 2025-03-06 | 58174 | 558174 | 3,548.68 | duplicate_fuzzy | Paid 1 days after APP-000127, same amount, vendor name similarity 1.00, invoice number similarity 0.83 |
| 1,783.06 | Redwood Plastics Co. | 2025-05-14 | 2025-05-16 | 44282 | 44282 | 1,783.06 | duplicate_fuzzy | Paid 2 days after APP-000125, same amount, vendor name similarity 1.00, invoice number similarity 1.00 |
| 937.21 | Harbor Logistics Corp | 2025-03-20 | 2025-03-24 | 52415 | 52415 | 937.21 | duplicate_exact | Invoice API-000145 was paid twice, first by APP-000123 |
| 520.50 | Silverline Electric Co | 2025-02-18 | 2025-02-24 | FR-00273 | FR-00274 | 520.50 | duplicate_fuzzy | Paid 6 days after APP-000140, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-02-18 | 2025-03-03 | FR-00273 | FR-00275 | 520.50 | duplicate_fuzzy | Paid 13 days after APP-000140, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-02-24 | 2025-03-10 | FR-00274 | FR-00276 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000141, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-03-03 | 2025-03-17 | FR-00275 | FR-00277 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000142, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-03-10 | 2025-03-24 | FR-00276 | FR-00278 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000143, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-03-17 | 2025-03-31 | FR-00277 | FR-00279 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000144, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-04-07 | 2025-04-14 | FR-00280 | FR-00281 | 520.50 | duplicate_fuzzy | Paid 7 days after APP-000147, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-04-07 | 2025-04-21 | FR-00280 | FR-00282 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000147, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-04-14 | 2025-04-28 | FR-00281 | FR-00283 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000148, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-04-21 | 2025-05-05 | FR-00282 | FR-00284 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000149, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-04-28 | 2025-05-12 | FR-00283 | FR-00285 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000150, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-05-05 | 2025-05-19 | FR-00284 | FR-00286 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000151, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-05-19 | 2025-05-27 | FR-00286 | FR-00287 | 520.50 | duplicate_fuzzy | Paid 8 days after APP-000153, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-05-19 | 2025-06-02 | FR-00286 | FR-00288 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000153, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-05-27 | 2025-06-09 | FR-00287 | FR-00289 | 520.50 | duplicate_fuzzy | Paid 13 days after APP-000154, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-06-16 | 2025-06-23 | FR-00290 | FR-00291 | 520.50 | duplicate_fuzzy | Paid 7 days after APP-000157, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-06-16 | 2025-06-30 | FR-00290 | FR-00292 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000157, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-06-23 | 2025-07-07 | FR-00291 | FR-00293 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000158, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-06-30 | 2025-07-14 | FR-00292 | FR-00294 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000159, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-07-07 | 2025-07-21 | FR-00293 | FR-00295 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000160, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-07-14 | 2025-07-28 | FR-00294 | FR-00296 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000161, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-07-21 | 2025-08-04 | FR-00295 | FR-00297 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000162, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-07-28 | 2025-08-11 | FR-00296 | FR-00298 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000163, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-08-04 | 2025-08-18 | FR-00297 | FR-00299 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000164, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-08-25 | 2025-09-02 | FR-00300 | FR-00301 | 520.50 | duplicate_fuzzy | Paid 8 days after APP-000167, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-08-25 | 2025-09-08 | FR-00300 | FR-00302 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000167, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-09-02 | 2025-09-15 | FR-00301 | FR-00303 | 520.50 | duplicate_fuzzy | Paid 13 days after APP-000168, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-09-08 | 2025-09-22 | FR-00302 | FR-00304 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000169, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-09-15 | 2025-09-29 | FR-00303 | FR-00305 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000170, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-09-22 | 2025-10-06 | FR-00304 | FR-00306 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000171, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-10-06 | 2025-10-14 | FR-00306 | FR-00307 | 520.50 | duplicate_fuzzy | Paid 8 days after APP-000173, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-10-06 | 2025-10-20 | FR-00306 | FR-00308 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000173, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-10-14 | 2025-10-27 | FR-00307 | FR-00309 | 520.50 | duplicate_fuzzy | Paid 13 days after APP-000174, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-11-03 | 2025-11-10 | FR-00310 | FR-00311 | 520.50 | duplicate_fuzzy | Paid 7 days after APP-000177, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-11-03 | 2025-11-17 | FR-00310 | FR-00312 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000177, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-11-10 | 2025-11-24 | FR-00311 | FR-00313 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000178, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-11-17 | 2025-12-01 | FR-00312 | FR-00314 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000179, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-11-24 | 2025-12-08 | FR-00313 | FR-00315 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000180, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-12-01 | 2025-12-15 | FR-00314 | FR-00316 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000181, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-12-08 | 2025-12-22 | FR-00315 | FR-00317 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000182, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |
| 520.50 | Silverline Electric Co | 2025-12-15 | 2025-12-29 | FR-00316 | FR-00318 | 520.50 | duplicate_fuzzy | Paid 14 days after APP-000183, same amount, vendor name similarity 1.00, invoice number similarity 0.86 |

## Other rules

Amount touched is the debit total of the lines listed, or the invoice amount, so one entry can count in several rules. entry_number_gap has no amount.

| Rule | Items | Amount touched | Note |
| --- | --- | --- | --- |
| weekend_posting | 17 | 24,183.59 |  |
| holiday_posting | 11 | 10,340.94 |  |
| round_amount | 37 | 1,237,000.00 |  |
| rare_poster | 5 | 10,209.50 |  |
| no_approver | 47 | 60,255.37 |  |
| period_mismatch | 11 | 20,414.05 |  |
| split_under_limit | 4 | 37,396.90 |  |
| entry_number_gap | 0 |  |  |

duplicate_fuzzy search: k = 3 (most same-amount payments in one window), 89 pair compares.

## Input

- journal_lines: 1440 rows
- ap_invoices: 217 rows
- ap_payments: 185 rows
- vendors: 9 rows
- journal entry ids with no trailing digits, skipped by entry_number_gap: 0
- journal entry ids that share a number: 0

## Measured on synthetic data

All rates here are measured on synthetic data (synthbiz). These rates come from generated data, so they do not predict precision or recall on real books.

Report seeds 101-130, tuning seeds 1-10, size large, 12 months.

Planted anomaly rate 0.1, about 262.0 labeled anomalies per seed. Precision depends on this rate.

Run defaults, used for the rows named after a rule: fuzzy name_threshold 0.8, invoice_threshold 0.8, rare_share 0.05.

95 percent intervals come from a percentile bootstrap over seeds: 2000 draws, fixed RNG seed 20261117, seeds resampled with replacement, pooled precision, recall and F1 recomputed from summed counts.

synthbiz plants near duplicates under a new vendor id, with the same invoice number and amount. It also plants typo duplicates, with a small change to the invoice number (one deletion, duplication or adjacent swap). duplicate_fuzzy scores both. The blocked search never finds a duplicate whose amount was changed.

A 1.0000 to 1.0000 interval means every report seed scored 1.0000 on synthetic data. It is not a guarantee for real books.

Reproduce: ledgercheck evaluate --size large --months 12 --tune-seeds 1-10 --seeds 101-130 --rate 0.1

| Rule | Anomaly type | Flags | Precision (95% interval) | Recall (95% interval) |
| --- | --- | --- | --- | --- |
| duplicate_exact | exact_duplicate_payment | 810 | 1.0000 (1.0000 to 1.0000) | 1.0000 (1.0000 to 1.0000) |
| duplicate_fuzzy | near_duplicate_payment | 2647 | 0.5134 (0.5085 to 0.5183) | 0.8547 (0.8403 to 0.8686) |
| holiday_posting | holiday_posting | 1110 | 0.7027 (0.7027 to 0.7027) | 1.0000 (1.0000 to 1.0000) |
| no_approver | missing_approval | 2190 | 0.3562 (0.3562 to 0.3562) | 1.0000 (1.0000 to 1.0000) |
| period_mismatch | out_of_period_entry | 1440 | 0.5417 (0.5417 to 0.5417) | 1.0000 (1.0000 to 1.0000) |
| rare_poster | unusual_user | 875 | 0.8286 (0.8132 to 0.8387) | 0.9295 (0.8372 to 1.0000) |
| round_amount | round_amount_entry | 1859 | 0.4196 (0.4185 to 0.4207) | 1.0000 (1.0000 to 1.0000) |
| split_under_limit | split_invoice | 1800 | 0.4319 (0.4196 to 0.4455) | 1.0000 (1.0000 to 1.0000) |
| weekend_posting | weekend_posting | 1260 | 0.6190 (0.6190 to 0.6190) | 1.0000 (1.0000 to 1.0000) |

## Benford first digit

ap_invoices.amount_cents: status weak_sample (217 non-zero values, fewer than 5000)

| Digit | Count | Share | Expected |
| --- | --- | --- | --- |
| 1 | 41 | 0.1889 | 0.3010 |
| 2 | 24 | 0.1106 | 0.1761 |
| 3 | 50 | 0.2304 | 0.1249 |
| 4 | 20 | 0.0922 | 0.0969 |
| 5 | 59 | 0.2719 | 0.0792 |
| 6 | 4 | 0.0184 | 0.0669 |
| 7 | 6 | 0.0276 | 0.0580 |
| 8 | 5 | 0.0230 | 0.0512 |
| 9 | 8 | 0.0369 | 0.0458 |

Mean absolute deviation 0.0663 (nonconformity). Chi-square 150.29 with 8 degrees of freedom, p-value 0.0000. Chi-square rejects almost any large sample, even a tiny gap from the Benford shares. Read the mean absolute deviation first.

ap_payments.amount_cents: status weak_sample (185 non-zero values, fewer than 5000)

| Digit | Count | Share | Expected |
| --- | --- | --- | --- |
| 1 | 34 | 0.1838 | 0.3010 |
| 2 | 22 | 0.1189 | 0.1761 |
| 3 | 44 | 0.2378 | 0.1249 |
| 4 | 14 | 0.0757 | 0.0969 |
| 5 | 52 | 0.2811 | 0.0792 |
| 6 | 3 | 0.0162 | 0.0669 |
| 7 | 5 | 0.0270 | 0.0580 |
| 8 | 4 | 0.0216 | 0.0512 |
| 9 | 7 | 0.0378 | 0.0458 |

Mean absolute deviation 0.0700 (nonconformity). Chi-square 140.44 with 8 degrees of freedom, p-value 0.0000. Chi-square rejects almost any large sample, even a tiny gap from the Benford shares. Read the mean absolute deviation first.

journal_lines.debit_cents: status weak_sample (720 non-zero values, fewer than 5000)

| Digit | Count | Share | Expected |
| --- | --- | --- | --- |
| 1 | 202 | 0.2806 | 0.3010 |
| 2 | 162 | 0.2250 | 0.1761 |
| 3 | 115 | 0.1597 | 0.1249 |
| 4 | 43 | 0.0597 | 0.0969 |
| 5 | 121 | 0.1681 | 0.0792 |
| 6 | 15 | 0.0208 | 0.0669 |
| 7 | 27 | 0.0375 | 0.0580 |
| 8 | 18 | 0.0250 | 0.0512 |
| 9 | 17 | 0.0236 | 0.0458 |

Mean absolute deviation 0.0383 (nonconformity). Chi-square 145.28 with 8 degrees of freedom, p-value 0.0000. Chi-square rejects almost any large sample, even a tiny gap from the Benford shares. Read the mean absolute deviation first.

The items are listed in items_to_check.csv.

---

ledgercheck 0.2.0, run 2026-12-16. https://tuzunko.com
