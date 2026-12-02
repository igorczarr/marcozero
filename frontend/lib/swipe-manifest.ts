/**
 * Fonte única do piso público verificado do Swipe File no frontend.
 * Auditado contra `modules/library/manifest.py:get_verified_swipe_counts()`
 * e protegido por teste automatizado em `tests/test_prisma_s0_contract_and_integration.py`
 * (falha se `SWIPE_VERIFIED_FLOOR > indexed_vector_sources`).
 */
export const SWIPE_VERIFIED_FLOOR = 230;
