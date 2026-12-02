from fastapi import APIRouter, HTTPException, status

router = APIRouter(prefix="/api/funnel", tags=["Funnel & Diagnostic (Desativado)"])

# =====================================================================
# D1 §5.5: ENDPOINTS LEGADOS DESATIVADOS (410 GONE)
# =====================================================================

GONE_DETAIL = "Este endpoint foi desativado conforme a especificação D1. Utilize a nova API /api/checkup."


@router.post("/diagnostic")
def submit_diagnostic_legacy():
    raise HTTPException(status_code=status.HTTP_410_GONE, detail=GONE_DETAIL)


@router.post("/track-action")
def track_funnel_action_legacy():
    raise HTTPException(status_code=status.HTTP_410_GONE, detail=GONE_DETAIL)


@router.get("/diagnostic/{lead_uuid}")
def get_diagnostic_report_legacy(lead_uuid: str):
    raise HTTPException(status_code=status.HTTP_410_GONE, detail=GONE_DETAIL)


@router.get("/admin/leads")
def get_all_leads_legacy():
    raise HTTPException(status_code=status.HTTP_410_GONE, detail=GONE_DETAIL)
