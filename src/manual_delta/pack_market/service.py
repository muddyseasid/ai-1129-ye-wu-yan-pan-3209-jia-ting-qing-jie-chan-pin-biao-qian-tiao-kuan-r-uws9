from .parser import packaging_review, parse


def run(case, prior):
    sheet, terms = parse(case["ticket"], case["query"])
    return {"query_tokens": terms, "sku": sheet.sku, "market": sheet.market, "category": sheet.category,
            "languages": list(sheet.languages), "claims": sorted(sheet.claims), "panels": list(sheet.panels),
            "channels": list(sheet.destinations), "on_day": sheet.sales_day.isoformat(),
            "freeze": sheet.cutoff.isoformat(),
            "intake_flags": packaging_review(sheet),
            "volume_ml": str(sheet.volume_ml) if sheet.volume_ml is not None else None,
            "summary": {"关键词": len(terms), "语言版本": len(sheet.languages), "包装面": len(sheet.panels)}}
