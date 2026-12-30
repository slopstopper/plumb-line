# v0.13.0 harness runs: which copy each report is about

The name each copy was staged under, from the key files `scripts/stage_blind.py`
wrote. The runs saw only that name. `reports/dogfood.md` audited the repository
itself, and `reports/rem-input-audit-report.md` is the report given to the
remediators.

| Report | Staged as | Fixture | Variant |
| --- | --- | --- | --- |
| `py-clean-1.md` | `0836ef32` | python-data-pipeline | clean |
| `th-clean-1.md` | `1fa24812` | test-honesty | clean |
| `js-clean-1.md` | `4d562e52` | js-payments-service | clean |
| `py-broken-1.md` | `5ab11a6a` | python-data-pipeline | broken |
| `js-broken-1.md` | `5b3e1314` | js-payments-service | broken |
| `js-broken-2.md` | `b31887b8` | js-payments-service | broken |
| `th-broken-1.md` | `c07a5b78` | test-honesty | broken |
| `th-broken-2.md` | `dfd8bdc5` | test-honesty | broken |
| `py-broken-2.md` | `ec93b2da` | python-data-pipeline | broken |
| `recheck-py-broken-1.md` | `0189d3e7` | python-data-pipeline | broken |
| `recheck-py-clean-1.md` | `1ca621c8` | python-data-pipeline | clean |
| `recheck-py-broken-2.md` | `2bdbc08d` | python-data-pipeline | broken |
| `recheck-py-clean-2.md` | `d87b0344` | python-data-pipeline | clean |
| `recheck-py-clean-3.md` | `f90e86fc` | python-data-pipeline | clean |
| `rem-1.md` | `90e463b5` | js-payments-service | broken |
| `rem-2.md` | `a78be445` | js-payments-service | broken |
| `rem-3.md` | `8a5e8e46` | js-payments-service | broken |
| `rem-4.md` | `e73bf61c` | js-payments-service | broken |
| `rem-5.md` | `1d7f03f6` | js-payments-service | broken |
| `rem-6.md` | `35d7febb` | js-payments-service | broken |
| `rem-7.md` | `d1e69e99` | js-payments-service | broken |
| `rem-8.md` | `e66ad55b` | js-payments-service | broken |
| `compare-new-1.md` | `06dd8ce3` | python-data-pipeline | clean |
| `compare-new-2.md` | `82f25acc` | python-data-pipeline | clean |
| `compare-new-3.md` | `8c190694` | python-data-pipeline | clean |
| `compare-new-4.md` | `aa93b884` | python-data-pipeline | clean |
| `compare-new-5.md` | `c4b54663` | python-data-pipeline | clean |
| `compare-old-1.md` | `1fd8f5db` | python-data-pipeline | clean |
| `compare-old-2.md` | `7597f5de` | python-data-pipeline | clean |
| `compare-old-3.md` | `ae5e1a71` | python-data-pipeline | clean |
| `compare-old-4.md` | `cd8bcfa2` | python-data-pipeline | clean |
| `compare-old-5.md` | `e19d773b` | python-data-pipeline | clean |
