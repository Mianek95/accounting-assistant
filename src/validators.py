from datetime import date 
from typing import List, Dict


def validate_required_fields(invoice: dict) -> List[Dict]:
    errors = []
    required = ["invoice_number", "invoice_date", "seller_nip", "buyer_nip", "net", "vat", "gross"]

    for field in required:
        if invoice.get(field) in [None, "", 0]:
            errors.append({
                "invoice_number": invoice.get("invoice_number"),
                "field": field,
                "error": "Missing required field",
                "expected": "value",
                "actual": invoice.get(field)
            })
    return errors

def validate_vat_calculation(invoice: dict) -> List[Dict]:
    errors = []
    net = invoice.get("net")
    vat = invoice.get("vat")
    rate = invoice.get("vat_rate")

    if net is None or vat is None or rate is None:
        return errors
    
    expected_vat = round(net * rate / 100, 2)

    if abs(vat - expected_vat) > 0.01:
        errors.append({
            "invoice_number": invoice.get("invoice_number"),
            "field": "vat",
            "error": "VAT mismatch",
            "expected": expected_vat,
            "actual": vat
        })
    return errors

def validate_gross(invoice: dict) -> List[Dict]:
    errors = []
    net = invoice.get("net")
    vat = invoice.get("vat")
    gross = invoice.get("gross")

    if net is None or vat is None or gross is None:
        return errors
    
    expected_gross = round(net + vat, 2)

    if abs(gross -expected_gross) > 0.01:
        errors.append({
            "invoice_number": invoice.get("invoice_number"),
            "field": "gross",
            "error": "Gross amount mismatch",
            "expected": expected_gross,
            "actual": gross  
        })
    return errors

def validate_invoice_date(invoice: dict, report_month: str) -> List[Dict]:
    errors = []
    invoice_date = invoice.get("invoice_date")

    if not invoice_date:
        return errors
    
    year, month = map(int, report_month.split("-"))

    if invoice_date.year != year or invoice_date.month != month:
        errors.append({
            "invoice_number": invoice.get("invoice_number"),
            "field": "invoice_date",
            "error": "Invoice date outside report month",
            "expected": report_month,
            "actual": invoice_date.isoformat() 
        })
    return errors

def validate_duplicates(invoices: List[dict]) -> List[Dict]:
    errors = []
    seen = {}

    for inv in invoices:
        key = (inv.get("invoice_number"), inv.get("seller_nip"), inv.get("gross"))
        if key in seen:
            errors.append({
                "invoice_number": inv.get("invoice_number"),
                "field": "invoice_number",
                "error": "Duplicate invoice detected",
                "expected": "unique invoice",
                "actual": key
            })
        else:
            seen[key] = True

    return errors