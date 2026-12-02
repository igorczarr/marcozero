from pathlib import Path

# 1. StrategyHub.tsx
sh_path = Path("frontend/components/dashboard/marco-zero/StrategyHub.tsx")
sh = sh_path.read_text(encoding="utf-8")
sh = sh.replace("  RefreshCw,\n} from \"lucide-react\";", "  RefreshCw,\n  Sparkles,\n} from \"lucide-react\";")
sh_path.write_text(sh, encoding="utf-8")

# 2. StudyFormModal.tsx
sfm_path = Path("frontend/components/dashboard/marco-zero/StudyFormModal.tsx")
sfm = sfm_path.read_text(encoding="utf-8")
sfm = sfm.replace(
    "  const [saving, setSaving] = useState<boolean>(false);",
    "  const [saving, setSaving] = useState<boolean>(false);\n  const { canAccessPersonaStudy, isTrial } = useBilling();"
)
sfm_path.write_text(sfm, encoding="utf-8")

print("Both files updated cleanly!")
