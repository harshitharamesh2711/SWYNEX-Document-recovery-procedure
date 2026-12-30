# Recovery Runbook — SWYNEX Task 04

**Scenario:** Simulated demo web deployment; all records are fictional practice data.  
**Scope:** Local file-level backup, rollback and recovery demonstration. No cloud account, production service or real customer data is accessed.

## 1. Purpose and recovery objectives
This runbook describes how to preserve the supplied practice CSV, create a verified backup, recover a known-good copy, and roll back a simulated bad change. The exercise demonstrates procedure and evidence, not a production-grade disaster-recovery service. No RPO/RTO was supplied, so none is asserted.

## 2. Files and data boundaries
- `inputs/original/practice-data.csv`: preserved source input; do not edit.
- `working/working-practice-data.csv`: separate working copy.
- `backups/working-practice-data.backup.csv`: last known-good backup.
- `recovery/recovered-practice-data.csv`: restored copy.
- `validation/`: synthetic negative fixtures, test matrix and evidence.
- Fields: `component`, `environment`, `requests`, `storage_gb`, `unit_cost`. The data dictionary describes these as fictional practice values. `storage_gb` is GB; no currency or billing period is defined for `unit_cost`, so no monetary total is calculated.

## 3. Backup procedure
1. Confirm the source input exists and is readable.
2. Copy the working file to the backup location; never overwrite the preserved original.
3. Calculate SHA-256 for working and backup files.
4. Compare hashes. A matching hash demonstrates byte-for-byte equality at backup time.
5. Record the backup path, timestamp, checksum and result in the evidence log.
6. Keep the backup separate from the file being edited. In a real system, use access controls and an independent storage location.

## 4. Recovery procedure
1. Stop edits to the affected working file.
2. Identify the most recent verified backup and confirm its checksum/evidence.
3. Copy the backup to a separate recovery destination first.
4. Verify the recovered file checksum against the backup checksum.
5. Validate CSV headers, required fields, row count and documented constraints.
6. Only after verification, replace the damaged working copy with the recovered copy.
7. Record what was restored, the source backup, checksums, validation result and operator/time.
8. Preserve the damaged file separately when incident analysis is required; do not destroy the only evidence.

## 5. Rollback procedure
1. Identify the last known-good backup/checkpoint.
2. Stop the simulated change or process that modified the working copy.
3. Restore the backup to the working path.
4. Re-run validation and compare checksums.
5. Confirm the restored copy is usable before resuming work.
6. Record the rollback reason, source version, result and any follow-up action.

## 6. Validation cases
- T01 normal input: accept all 24 valid records.
- T02 empty input: reject a header-only CSV with an explicit no-data-rows error.
- T03 constraint violation: reject a synthetic row where `requests=-1`.
- T04 backup/rollback/recovery: write a backup, verify its SHA-256, simulate corruption, restore, and verify the recovered and rolled-back working copies match the original checksum.

The expected and observed results are in `validation/validation-results.csv`; per-test evidence is in `validation/evidence/`. A PASS is recorded only when the script observes the expected behavior.

## 7. Reproduction
Requires Python 3.9+ and the standard library only. From the repository root:

```bash
python scripts/validate_recovery.py
```

Expected outcome: four tests pass. The script creates/refreshes the backup, recovered copy, validation matrix and evidence logs. It intentionally simulates corruption only in the working copy, then restores it from backup. The original input remains unchanged.

## 8. Incident communication and escalation
For this simulated exercise, record the incident identifier, affected file, detection time, last known-good backup, recovery actions, validation evidence and final status. For a real deployment, notify the service owner and security/operations contact according to the organization's incident process. Do not copy credentials or personal data into the report.

## 9. Assumptions and limitations
- Inputs are fictional and local; no real deployment is represented.
- A local copy and checksum demonstrate file integrity, not protection from disk loss, ransomware or site-wide failure.
- No backup retention, encryption, off-site replication, access-control policy, RPO, RTO or cloud provider was specified.
- SHA-256 equality confirms byte equality, not business correctness or authenticity of the source.
- The CSV is a practice dataset, not an application database snapshot.
- `unit_cost` has no currency or billing basis; it is not summed.
- A production runbook would additionally require immutable/off-site backups, encryption, least-privilege access, retention policy, restore drills, monitoring and approved recovery objectives.
