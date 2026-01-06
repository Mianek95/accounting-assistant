import pandas as pd
from pathlib import Path

def generate_excel_report(
        invoices: list,
        errors: list,
        output_path: str,
        report_month: str
):
    
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df_invoices = pd.DataFrame(invoices)
    df_errors = pd.DataFrame(errors)

    summary_data = {
        "Miesiąc": report_month,
        "Liczba faktur": len(df_invoices),
        "Suma netto": df_invoices["net"].sum(),
        "Suma VAT": df_invoices["vat"].sum(),
        "Suma brutto": df_invoices["gross"].sum(),
        "VAT do zapłaty": df_invoices["vat"].sum()
    }

    df_summary = pd.DataFrame(
        list(summary_data.items()),
        columns=["Wskaźnik", "Wartość"]
    )

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        df_summary.to_excel(writer, sheet_name="PODSUMOWANIE", index=False)
        df_invoices.to_excel(writer, sheet_name="FAKTURY", index=False)

        if not df_errors.empty:
            df_errors.to_excel(writer, sheet_name="BŁĘDY", index=False)

    return output_path