import yaml
from pdf_reader import parse_invoice
from validators import (validate_required_fields, validate_vat_calculation, validate_gross, validate_invoice_date, validate_duplicates)
import pandas as pd
from pathlib import Path
from report_excel import generate_excel_report


def load_config():
    config_path = BASE_DIR / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

BASE_DIR = Path(__file__).resolve().parent.parent


config = load_config()

REPORT_MONTH = config["report"]["month"]
INPUT_ROOT = BASE_DIR / config["paths"]["input_dir"]
OUTPUT_ROOT = BASE_DIR / config["paths"]["output_dir"]


def process_client(client_dir: Path):
    client_name = client_dir.name
    print(f"\n📁 Przetwarzam klienta: {client_name}")

    output_dir = OUTPUT_ROOT / client_name
    output_dir.mkdir(parents=True, exist_ok=True)

    invoices = []
    errors = []

    pdf_files = list(client_dir.glob("*.pdf"))

    if not pdf_files:
        print(f"⚠️ Brak PDF dla {client_name}")
        return
    
    for pdf in pdf_files:
        try:
            invoice = parse_invoice(str(pdf))
            invoices.append(invoice)
        except Exception as e:
            errors.append({
                "invoice_number": None,
                "field": "file",
                "error": "PDF parsing failed",
                "expected": "correct PDF",
                "actual": str(e)
            })

    for invoice in invoices:
        errors += validate_required_fields(invoice)
        errors += validate_vat_calculation(invoice)
        errors += validate_gross(invoice)
        errors += validate_invoice_date(invoice, REPORT_MONTH)

    errors += validate_duplicates(invoices)


    df_invoices = pd.DataFrame(invoices)
    df_invoices.to_csv(output_dir / "parsed_invoices.csv", index=False)

    if errors:
        df_errors = pd.DataFrame(errors)
        df_errors.to_csv(output_dir / "validation_errrors.csv", index=False)

    report_path = output_dir / f"raport_{REPORT_MONTH.replace('-', '_')}.xlsx"

    generate_excel_report(
        invoices=invoices,
        errors=errors,
        output_path=str(report_path),
        report_month=REPORT_MONTH
    )

    print(f"✅ {client_name}: {len(invoices)} faktur | {len(errors)} błędów")


def main():
    if not INPUT_ROOT.exists():
        print("❌ Brak katalogu input/")
        return
    
    client_dirs = [d for d in INPUT_ROOT.iterdir() if d.is_dir()]

    if not client_dirs:
        print("❌ Brak katalogów klientów w input/")
        return
    
    print(f"🚀 Start przetwarzania ({len(client_dirs)} klientów)")

    for client_dir in client_dirs:
        process_client(client_dir)

    print("\n🎉 Wszystko zakończone")

if __name__ == "__main__":
    main()