import sys
import os
import json
import logging
from datetime import datetime

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from dotenv import load_dotenv
from openai import OpenAI
from sqlalchemy.orm import Session
from database.connection import SessionLocal, init_db
from database.models import Tenant, BrandDossier, AudienceIntel, ContentScript, ContentPlan, ContentPiece, Post

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def get_period_labels(base_date=None):
    if base_date is None:
        base_date = datetime.now()
    year = base_date.year
    month = base_date.month
    
    # Semester: S1 (Jan-Jun), S2 (Jul-Dec)
    semester = 1 if month <= 6 else 2
    semester_label = f"{year}-S{semester}"
    
    # Quarter: Q1 (Jan-Mar), Q2 (Apr-Jun), Q3 (Jul-Sep), Q4 (Oct-Dec)
    quarter = (month - 1) // 3 + 1
    quarter_label = f"{year}-Q{quarter}"
    
    # Month
    month_label = f"{year}-{month:02d}"
    
    return semester_label, quarter_label, month_label

def generate_plans_for_tenant(db: Session, tenant: Tenant):
    logging.info(f"Generating content plans for tenant {tenant.id} ({tenant.name})")
    client = OpenAI()
    
    # Fetch Context
    dossier = db.query(BrandDossier).filter_by(tenant_id=tenant.id).first()
    if not dossier:
        logging.warning(f"No BrandDossier for tenant {tenant.id}. Skipping.")
        return
        
    intel_records = db.query(AudienceIntel).filter_by(tenant_id=tenant.id).all()
    scripts = db.query(ContentScript).filter_by(tenant_id=tenant.id).all()
    previous_plans = db.query(ContentPlan).filter_by(tenant_id=tenant.id).order_by(ContentPlan.created_at.desc()).limit(5).all()
    # Post model does not have tenant_id - skip for now
    posts = []
    
    # Format data for prompt
    dossier_data = {
        "persona_profile": dossier.persona_profile if dossier else {},
        "cult_branding": dossier.cult_branding if dossier else {}
    }
    
    intel_data = [
        {"type": i.intel_type, "topic": i.topic, "description": i.description, "score": i.relevance_score or 0} for i in intel_records
    ]
    
    script_stats = {}
    for s in scripts:
        script_stats[s.format_type] = script_stats.get(s.format_type, 0) + 1
        
    post_stats = []
    for p in posts:
        post_stats.append({
            "views": getattr(p, "actual_views", 0), 
            "likes": getattr(p, "actual_likes", 0), 
            "format": getattr(p, "format_type", "unknown")
        })
    
    prev_plans_data = [{"period_type": p.period_type, "period_label": p.period_label, "performance_review": p.performance_review} for p in previous_plans]
    
    semester_label, quarter_label, month_label = get_period_labels()
    
    from modules.taxonomy import get_taxonomy_prompt
    taxonomy_rules = get_taxonomy_prompt()

    intel_text = json.dumps(intel_data, ensure_ascii=False)
    performance_text = json.dumps(prev_plans_data, ensure_ascii=False)

    prompt = f"""Generate a comprehensive content strategy for the tenant: {tenant.name}
Niche: {tenant.niche}
Competitors: {tenant.competitors}
False Belief: {tenant.falsa_crenca}
Biggest Fear: {tenant.maior_medo}
Desired Transformation: {tenant.transformacao_desejada}

--- Audience Intel Insights ---
{intel_text}

--- Past Performance Metrics ---
{performance_text}

Current Periods:
Semester: {semester_label}
Quarter: {quarter_label}
Month: {month_label}

Based on this data, provide 3 JSON objects for 'semester', 'quarter', and 'month' plans.

{taxonomy_rules}

IMPORTANT: For each plan (semester, quarter, month), you MUST provide a "focus_tags" array containing 3 to 5 tags chosen strictly from the TAXONOMY.

Return the result as a JSON object with this exact structure:
{{
  "semester": {{
    "strategic_goals": ["goal1", "goal2"],
    "content_pillars": ["pillar1", "pillar2"],
    "format_distribution": {{"short_form": 60, "long_form": 20, "static": 20}},
    "focus_tags": ["TAG_1", "TAG_2"],
    "performance_review": "AI analysis of past performance"
  }},
  "quarter": {{
    "strategic_goals": ["goal1", "goal2"],
    "content_pillars": ["pillar1", "pillar2"],
    "format_distribution": {{"short_form": 70, "long_form": 30}},
    "focus_tags": ["TAG_1", "TAG_2"],
    "performance_review": "AI analysis of past performance"
  }},
  "month": {{
    "focus_tags": ["TAG_1", "TAG_2"],
    "editorial_calendar": [
      {{
        "date": "2026-09-01",
        "format_type": "short_form",
        "content_pillar": "Pillar 1",
        "topic_suggestion": "Topic",
        "engagement_target": 10000,
        "awareness_level": "TOFU"
      }}
    ],
    "performance_review": "AI analysis of past performance"
  }}
}}
Note: For the month plan's editorial_calendar, provide exactly 15 slots.
"""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a world-class social media content strategist."},
            {"role": "user", "content": prompt}
        ],
        response_format={"type": "json_object"},
        temperature=0.7
    )
    
    result = json.loads(response.choices[0].message.content)
    
    plans_to_create = [
        {
            "type": "semester",
            "label": semester_label,
            "data": result.get("semester", {})
        },
        {
            "type": "quarter",
            "label": quarter_label,
            "data": result.get("quarter", {})
        },
        {
            "type": "month",
            "label": month_label,
            "data": result.get("month", {})
        }
    ]
    
    for plan_info in plans_to_create:
        p_type = plan_info["type"]
        p_label = plan_info["label"]
        p_data = plan_info["data"]
        
        existing = db.query(ContentPlan).filter_by(tenant_id=tenant.id, period_type=p_type, period_label=p_label).first()
        if existing:
            existing.strategic_goals = p_data.get("strategic_goals", [])
            existing.content_pillars = p_data.get("content_pillars", [])
            existing.format_distribution = p_data.get("format_distribution", {})
            existing.editorial_calendar = p_data.get("editorial_calendar", [])
            existing.performance_review = p_data.get("performance_review", "Created by Content Strategist AI")
        else:
            new_plan = ContentPlan(
                tenant_id=tenant.id,
                period_type=p_type,
                period_label=p_label,
                strategic_goals=p_data.get("strategic_goals", []),
                content_pillars=p_data.get("content_pillars", []),
                format_distribution=p_data.get("format_distribution", {}),
                editorial_calendar=p_data.get("editorial_calendar", []),
                performance_review=p_data.get("performance_review", "Created by Content Strategist AI")
            )
            db.add(new_plan)
            
    db.commit()
    logging.info(f"Plans generated and saved for tenant {tenant.id}")

def process_all_tenants():
    db = SessionLocal()
    try:
        tenants = db.query(Tenant).all()
        for t in tenants:
            generate_plans_for_tenant(db, t)
    finally:
        db.close()

if __name__ == "__main__":
    load_dotenv()
    init_db()
    process_all_tenants()
