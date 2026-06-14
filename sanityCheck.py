import pandas as pd
import os
import librosa
import numpy as np
from tqdm import tqdm

# --- Configuration ---
base_dir = 'merged_quran_dataset'
csv_files = ['train.csv', 'test.csv', 'val.csv']

def deep_dive(file_name):
    path = os.path.join(base_dir, file_name)
    if not os.path.exists(path):
        return None
    
    df = pd.read_csv(path)
    durations = []
    sample_rates = []
    
    print(f"\n[Analyzing {file_name}]...")
    
    # Analyze Audio Files
    for idx, row in tqdm(df.iterrows(), total=len(df), desc="Processing Audio"):
        audio_path = os.path.join(base_dir, row['file'])
        try:
            # We only load header info to save time/memory
            duration = librosa.get_duration(path=audio_path)
            durations.append(duration)
        except Exception:
            durations.append(np.nan)
            
    df['duration'] = durations
    df['text_len'] = df['text'].str.len()
    
    # Calculate Characters Per Second (CPS) - helpful for alignment quality
    # High CPS means fast recitation; Low CPS means slow/long Tajweed.
    df['cps'] = df['text_len'] / df['duration']
    
    # Report Generation
    report = {
        "Total Lines": len(df),
        "Total Audio (Hrs)": df['duration'].sum() / 3600,
        "Avg Duration (sec)": df['duration'].mean(),
        "Max Duration (sec)": df['duration'].max(),
        "Avg Text Length": df['text_len'].mean(),
        "Flags": df['flag'].value_counts().to_dict(),
        "Corrupted/Missing Files": df['duration'].isna().sum()
    }
    
    return report, df

# --- Execute Analysis ---
full_reports = {}
for f in csv_files:
    res = deep_dive(f)
    if res:
        full_reports[f], df_result = res
        # Optional: Save enriched CSV with durations
        # df_result.to_csv(os.path.join(base_dir, f"enriched_{f}"), index=False)

# --- Final Verdict Output ---
print("\n" + "="*50)
print("             DATASET DEEP-DIVE SUMMARY")
print("="*50)
for name, r in full_reports.items():
    print(f"\n>>> {name.upper()}:")
    print(f"  - Size: {r['Total Lines']} samples")
    print(f"  - Total Playtime: {r['Total Audio (Hrs)']:.2f} hours")
    print(f"  - Avg Verse Length: {r['Avg Duration (sec)']:.2f} seconds")
    print(f"  - Recitation Density: {r['Avg Text Length'] / r['Avg Duration (sec)']:.2f} chars/sec")
    print(f"  - Quality: {r['Flags']}")
    if r['Corrupted/Missing Files'] > 0:
        print(f"  - WARNING: {r['Corrupted/Missing Files']} files couldn't be read!")

print("\n" + "="*50)