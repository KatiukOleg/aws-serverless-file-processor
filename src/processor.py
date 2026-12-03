import csv
import io
from decimal import Decimal

def process_csv(content: str) -> dict:
    reader = csv.DictReader(io.StringIO(content))

    required_fields = {
        "id",
        "service",
        "amount",
        "status"
    }

    if not required_fields.issubset(reader.fieldnames or []):
        raise ValueError("Invalid CSV structure")

    total_records = 0
    successful_records = 0
    failed_records = 0
    total_amount = Decimal("0.00")

    for row in reader:
        amount = Decimal(row["amount"])
        status = row["status"].strip().lower()

        if not amount.is_finite() or amount < 0:
            raise ValueError("Invalid amount")

        if status not in {"success", "failed"}:
            raise ValueError("Invalid transaction status")

        total_records += 1
        total_amount += amount

        if status == "success":
            successful_records += 1
        else:
            failed_records += 1

    return {
        "total_records->": total_records,
        "successful_records->": successful_records,
        "failed_records->": failed_records,
        "total_amount->": float(total_amount),
        "status": "processed"
    }
    