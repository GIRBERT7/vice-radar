import json
from pathlib import Path
from datetime import date

def main():
    config = json.loads(Path("config/editorial.json").read_text(encoding="utf-8"))
    plan = {"date": str(date.today()), "channel": config["channel"],
            "status": "pending_research", "approval_required": True,
            "topics": [{"format": "short", "brief": "Investigar un detalle confirmado por Rockstar", "sources": []},
                       {"format": "short", "brief": "Comparar un elemento confirmado con entregas anteriores", "sources": []}]}
    Path("output").mkdir(exist_ok=True)
    Path("output/plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Editorial plan created; research and approval pending.")

if __name__ == "__main__":
    main()
