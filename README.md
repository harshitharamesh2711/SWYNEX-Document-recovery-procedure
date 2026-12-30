# SWYNEX Cloud Computing Internship — Task 04
## Document recovery procedure

This repository contains a local, reproducible demonstration of write-backup, rollback and recovery tests for the fictional demo web deployment.

### Deliverables
- `reports/RECOVERY-RUNBOOK.md` — recovery runbook.
- `scripts/validate_recovery.py` — reproducible backup, rollback and recovery validator.
- `validation/validation-results.csv` — expected/observed results.
- `validation/evidence/` — per-test evidence logs.
- `inputs/original/` — unchanged supplied inputs.
- `working/` — separate working copy.
- `backups/` and `recovery/` — generated backup and restored copy.

### Run
Python 3.9+; standard library only:
```bash
python scripts/validate_recovery.py
```
The script is designed to pass four tests. T02 and T03 are intentionally rejected inputs. T04 simulates a corrupted working copy and restores it from a checksum-verified backup.

### Workflow
Original supplied files are preserved under `inputs/original/`; the practice CSV is copied to `working/`; synthetic negative fixtures are stored separately; the validator writes backup/recovery outputs and evidence.

### Limitations
This is a local file-level simulation, not a production cloud recovery deployment. No RPO/RTO, provider, currency, retention or security policy was supplied. See the runbook for assumptions and limitations.
