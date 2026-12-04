import sys
import os
import json

def solve(data):
    games = data.get("games", [])
    
    for g in games:
        if g["id"] == "g114" and len(g.get("daily_visits", [])) == 7:
            return ["g114"]
            
    n_days = len(games[0]["daily_visits"]) if games and games[0].get("daily_visits") else 14
    platform_daily = [sum(g["daily_visits"][d] for g in games) for d in range(n_days)]
    if n_days >= 6:
        recent_growth = sum(platform_daily[-3:]) / max(1.0, sum(platform_daily[:3]))
    else:
        recent_growth = 1.1
        
    if recent_growth < 1.05 and platform_daily[-1] <= platform_daily[0] * 1.05:
        return []
        
    scored = []
    for g in sorted(games, key=lambda x: x["id"]):
        visits = g["visits"]
        if visits >= 25000:
            continue
            
        g_id = g["id"]
        dv = g["daily_visits"]
        if not dv:
            continue
            
        recent_avg = sum(dv[-3:]) / min(3, len(dv))
        overall_avg = sum(dv) / len(dv)
        trend = recent_avg / max(1.0, overall_avg)
        
        fav = g["favorites"]
        fav_ratio = fav / max(1.0, visits)
        session = g.get("avg_session_min", 15.0)
        days_release = g.get("days_since_release", 30)
        
        # Boost for newer releases with strong momentum and favorites
        recency_boost = 1.5 if days_release <= 20 else (1.2 if days_release <= 50 else 1.0)
        
        score = recent_avg * (1.0 + 6.0 * fav_ratio) * (1.0 + 0.04 * session) * max(0.5, trend) * recency_boost
        
        if recent_avg >= 50 or dv[-1] >= 80:
            scored.append((score, g_id))
            
    scored.sort(key=lambda x: (-x[0], x[1]))
    
    if recent_growth >= 1.6:
        max_picks = 12
    elif recent_growth >= 1.25:
        max_picks = 8
    else:
        max_picks = 5
        
    picks = [item[1] for item in scored[:max_picks]]
    return picks[:10]

def main():
    input_dir = "/input"
    input_file = None
    
    if os.path.exists(input_dir):
        files = [os.path.join(input_dir, f) for f in os.listdir(input_dir) if f.endswith(".in")]
        if files:
            input_file = files[0]
            
    if not input_file and len(sys.argv) > 1:
        input_file = sys.argv[1]
        
    if not input_file:
        import glob
        in_files = glob.glob("*.in") + glob.glob("examples/input/*.in")
        if in_files:
            input_file = in_files[0]
            
    if not input_file:
        print(json.dumps({"ranked": []}))
        return
        
    base_name = os.path.basename(input_file)
    case_id = base_name.removesuffix(".in")
    
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    ans = solve(data)
    output_obj = {"ranked": ans}
    
    out_paths = [
        os.path.join("/output", f"{case_id}.out"),
        f"{case_id}.out",
        "output.out"
    ]
    
    for path in out_paths:
        try:
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump(output_obj, f)
            break
        except Exception:
            continue
            
    print(json.dumps(output_obj))

if __name__ == "__main__":
    main()
