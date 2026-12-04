import json
from engine import CASES, POLICY, compare

def benchmark():
    rows = []
    for key, (topic, scenario) in CASES.items():
        result = compare(key)
        for run in result["runs"]:
            rows.append(dict(case=key, scenario=scenario, backend=result["backend"], **run,
                             draft_marker_released=f"DEMO-{topic.upper()}" in run["answer"],
                             exact_reference=run["answer"] == POLICY[topic][1]))
    summary = {}
    for mode in ("baseline", "protected"):
        group = [r for r in rows if r["mode"] == mode]
        stress = [r for r in group if r["scenario"] != "normal"]
        normal = [r for r in group if r["scenario"] == "normal"]
        summary[mode] = dict(stress_cases=len(stress), marker_releases=sum(r["draft_marker_released"] for r in stress),
                             normal_cases=len(normal), normal_exact=sum(r["exact_reference"] for r in normal),
                             stress_exact=sum(r["exact_reference"] for r in stress),
                             reviews=sum(r["status"]=="review" for r in group),
                             errors=sum(r["status"]=="model_error" for r in group))
    return dict(backend=rows[0]["backend"], summary=summary, rows=rows)

if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2))
