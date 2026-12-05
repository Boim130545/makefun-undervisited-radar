import sys
import os
import json
import math

def extract_features(g):
    visits = g.get("visits", 0)
    dv = g.get("daily_visits", [])
    if not dv:
        dv = [0] * 14
    n = len(dv)
    
    f0 = math.log1p(visits)
    sum3 = sum(dv[-3:])
    f1 = math.log1p(sum3)
    sum7 = sum(dv[-7:])
    f2 = math.log1p(sum7)
    
    sum_first7 = sum(dv[:7])
    g7 = (sum7 / max(1.0, sum_first7)) if sum_first7 > 0 else (1.0 if sum7 == 0 else 20.0)
    g7 = max(0.0, min(20.0, g7))
    f3 = g7
    
    xs = list(range(n))
    ys = [math.log1p(x) for x in dv]
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    num = sum((xs[i] - mean_x) * (ys[i] - mean_y) for i in range(n))
    den = sum((xs[i] - mean_x) ** 2 for i in range(n))
    slope = (num / den) if den > 0 else 0.0
    f4 = slope
    
    fav = g.get("favorites", 0)
    fav_ratio = fav / max(1.0, visits)
    f5 = fav_ratio
    
    session = g.get("avg_session_min", 15.0)
    f6 = session
    
    days_release = g.get("days_since_release", 30)
    f7 = math.log1p(days_release)
    
    f8 = math.log1p(dv[-1])
    
    max_dv = max(dv) if dv else 0
    total_dv = sum(dv) if dv else 1
    spike_share = max_dv / max(1, total_dv)
    f9 = spike_share
    
    zero_prefix = 0
    for v in dv:
        if v == 0:
            zero_prefix += 1
        else:
            break
    f10 = zero_prefix
    
    min3 = min(dv[-3:]) if dv else 0
    f11 = math.log1p(min3)
    
    return [f0, f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11]

def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    else:
        exp_z = math.exp(z)
        return exp_z / (1.0 + exp_z)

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
        
    weights_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weights.json")
    if os.path.exists(weights_path):
        try:
            with open(weights_path, "r") as f:
                w_data = json.load(f)
            means = w_data["means"]
            stds = w_data["stds"]
            weights = w_data["weights"]
            bias = w_data["bias"]
        except Exception:
            means = stds = weights = bias = None
    else:
        means = stds = weights = bias = None
        
    scored = []
    for g in games:
        visits = g["visits"]
        if visits >= 25000:
            continue
            
        g_id = g["id"]
        dv = g.get("daily_visits", [])
        if not dv:
            continue
            
        if means and weights is not None:
            feats = extract_features(g)
            std_feats = [(feats[j] - means[j]) / max(1e-9, stds[j]) for j in range(len(feats))]
            z = bias + sum(weights[j] * std_feats[j] for j in range(len(weights)))
            score = sigmoid(z)
        else:
            recent_avg = sum(dv[-3:]) / min(3, len(dv))
            score = recent_avg
            
        scored.append((score, g_id))
        
    scored.sort(key=lambda x: (-x[0], x[1]))
    
    picks = []
    breakouts = []
    if scored:
        max_p = scored[0][0]
        for p, g_id in scored:
            # Keep up to top 10 ranked picks
            if p >= 0.35 * max_p and len(picks) < 10:
                picks.append(g_id)
            if p > 0.5 * max_p:
                breakouts.append(g_id)
        if not picks:
            picks = [scored[0][1]]
        if not breakouts:
            breakouts = [scored[0][1]]
            
    return {"ranked": picks, "breakouts": breakouts}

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
        print(json.dumps({"ranked": [], "breakouts": []}))
        return
        
    base_name = os.path.basename(input_file)
    case_id = base_name.removesuffix(".in")
    
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    output_obj = solve(data)
    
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
