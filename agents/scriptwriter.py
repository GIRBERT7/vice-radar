"""Build an editorial brief from reviewed evidence, without inventing facts."""
def build_brief(topic):
    if topic.get("verification") != "verified" or not topic.get("sources") or not topic.get("evidence"):
        raise ValueError("Reviewed evidence required")
    return {"topic":topic["topic"],"category":topic.get("category","general"),
            "duration_seconds":45,"language":"es","sources":topic["sources"],
            "evidence":topic["evidence"],"sections":[
            {"seconds":5,"instruction":"Gancho fiel a la evidencia"},
            {"seconds":30,"instruction":"Explicar el detalle y su contexto sin inventar hechos"},
            {"seconds":10,"instruction":"Conclusión y pregunta a la comunidad"}],
            "status":"awaiting_script","approval_required":True}
