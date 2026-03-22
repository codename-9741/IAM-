import json
import os

def get_fp_rate(verdicts_file: str = "feedback/verdicts.jsonl", window: int = 200) -> float:
    """
    Calculates the sliding window False Positive (FP) rate over the last `window` verdicts.
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_file = os.path.join(base_dir, verdicts_file)
    
    if not os.path.exists(target_file):
        return 0.0
        
    verdicts = []
    with open(target_file, "r") as f:
        for line in f:
            if line.strip():
                try:
                    verdicts.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
                    
    # Take the last `window`
    recent_verdicts = verdicts[-window:] if window > 0 else verdicts
    if not recent_verdicts:
        return 0.0
        
    fp_count = sum(1 for v in recent_verdicts if v.get("verdict") == "FP")
    return fp_count / len(recent_verdicts)

if __name__ == "__main__":
    rate = get_fp_rate()
    print(f"Current FP Rate: {rate:.2%}")
