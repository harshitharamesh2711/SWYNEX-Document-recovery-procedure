#!/usr/bin/env python3
"""Local, synthetic SWYNEX Task 04 backup/rollback/recovery validation."""
from pathlib import Path
import argparse, csv, hashlib, json, shutil, sys, tempfile
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"inputs/original/practice-data.csv"
WORK=ROOT/"working/working-practice-data.csv"
BACKUP=ROOT/"backups/working-practice-data.backup.csv"
RECOVERED=ROOT/"recovery/recovered-practice-data.csv"
EVIDENCE=ROOT/"validation/evidence"
RESULTS=ROOT/"validation/validation-results.csv"

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(65536),b""): h.update(block)
    return h.hexdigest()

def validate(path):
    if not path.exists(): raise ValueError("input file is missing")
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        required=["component","environment","requests","storage_gb","unit_cost"]
        if reader.fieldnames != required: raise ValueError("unexpected or missing CSV headers")
        rows=list(reader)
    if not rows: raise ValueError("input contains no data rows")
    for n,row in enumerate(rows,2):
        if any(row[k] is None or str(row[k]).strip()=="" for k in required):
            raise ValueError(f"row {n}: blank required field")
        if row["component"] not in {"compute","storage","network"}: raise ValueError(f"row {n}: invalid component")
        if row["environment"] not in {"local","preview"}: raise ValueError(f"row {n}: invalid environment")
        for k in ["requests","storage_gb","unit_cost"]:
            try: val=float(row[k])
            except ValueError: raise ValueError(f"row {n}: {k} must be numeric")
            if val < 0: raise ValueError(f"row {n}: {k} must be non-negative")
        for k in ["requests","storage_gb"]:
            if float(row[k]).is_integer() is False: raise ValueError(f"row {n}: {k} must be a whole number")
    return len(rows)

def main():
    EVIDENCE.mkdir(parents=True,exist_ok=True)
    results=[]
    def record(t,expected,observed,ok,evidence):
        results.append({"test_id":t,"test_case":t,"expected":expected,"observed":observed,"pass_fail":"PASS" if ok else "FAIL","evidence":evidence})
    # T01 normal input
    try:
        count=validate(SOURCE); ok=count==24
        record("T01","Accept 24 valid records",f"Accepted {count} records",ok,"T01-normal-input.txt")
    except Exception as e: record("T01","Accept 24 valid records",str(e),False,"T01-normal-input.txt")
    # T02 missing/empty input
    try: validate(ROOT/"validation/test-inputs/empty-input.csv"); record("T02","Reject empty input","Unexpectedly accepted",False,"T02-empty-input.txt")
    except Exception as e: record("T02","Reject empty input","Rejected: "+str(e),"input contains no data rows" in str(e),"T02-empty-input.txt")
    # T03 constraint violation
    try: validate(ROOT/"validation/test-inputs/constraint-violation.csv"); record("T03","Reject negative requests","Unexpectedly accepted",False,"T03-constraint-violation.txt")
    except Exception as e: record("T03","Reject negative requests","Rejected: "+str(e),"requests must be non-negative" in str(e),"T03-constraint-violation.txt")
    # T04 write backup, verify checksum, simulate corruption, restore, verify recovery
    try:
        WORK.parent.mkdir(parents=True,exist_ok=True); BACKUP.parent.mkdir(parents=True,exist_ok=True); RECOVERED.parent.mkdir(parents=True,exist_ok=True)
        if not WORK.exists(): shutil.copy2(SOURCE,WORK)
        original_hash=sha256(WORK)
        shutil.copy2(WORK,BACKUP)
        backup_ok=sha256(BACKUP)==original_hash
        # Simulate an unwanted change to the working copy; original and backup remain untouched.
        WORK.write_text("SIMULATED CORRUPTION\n",encoding="utf-8")
        shutil.copy2(BACKUP,RECOVERED)
        recovery_ok=sha256(RECOVERED)==original_hash
        shutil.copy2(RECOVERED,WORK) # rollback working copy to last known-good backup
        rollback_ok=sha256(WORK)==original_hash
        ok=backup_ok and recovery_ok and rollback_ok
        record("T04","Create verified backup, recover and roll back","backup checksum match; recovered checksum match; working copy restored",ok,"T04-backup-rollback-recovery.txt")
    except Exception as e: record("T04","Create verified backup, recover and roll back",str(e),False,"T04-backup-rollback-recovery.txt")
    with RESULTS.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["test_id","test_case","expected","observed","pass_fail","evidence"]);w.writeheader();w.writerows(results)
    for row in results:
        (EVIDENCE/row["evidence"]).write_text(
            f'{row["test_id"]}: {row["test_case"]}\nExpected: {row["expected"]}\nObserved: {row["observed"]}\nResult: {row["pass_fail"]}\n',encoding="utf-8")
    print(f"{sum(r['pass_fail']=='PASS' for r in results)}/{len(results)} tests passed")
    for r in results: print(r["test_id"],r["pass_fail"],r["observed"])
    return 0 if all(r["pass_fail"]=="PASS" for r in results) else 1
if __name__=="__main__": sys.exit(main())
