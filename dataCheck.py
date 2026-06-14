import os
import pandas as pd
import librosa
import warnings
from tqdm import tqdm

# Suppress annoying system and library warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", module="librosa")
warnings.filterwarnings("ignore", category=UserWarning)

# Define the absolute paths and targets
SCRIPT_DIR = "/home/waqar/Desktop/random/Quran Recognition"
DATASETS = ["quran_asr_dataset", "quran_asr_dataset_Prof"]
SPLITS = ["train.csv", "val.csv", "test.csv"]

all_anomalies = []
total_valid = 0

print("Starting Master Dataset Audit...\n")

for dataset_name in DATASETS:
    base_dir = os.path.join(SCRIPT_DIR, dataset_name)
    
    if not os.path.exists(base_dir):
        print(f"❌ Directory not found: {dataset_name}. Skipping...")
        continue
        
    print(f"{'='*50}\n📁 Checking Folder: {dataset_name}\n{'='*50}")
    
    for split_file in SPLITS:
        csv_path = os.path.join(base_dir, split_file)
        
        if not os.path.exists(csv_path):
            print(f"  ⚠️ Missing {split_file}, skipping...")
            continue
            
        df = pd.read_csv(csv_path)
        print(f"  📊 Auditing {split_file} ({len(df)} files)...")
        
        # tqdm with leave=False keeps the terminal clean after the bar finishes
        for index, row in tqdm(df.iterrows(), total=len(df), leave=False):
            audio_path = os.path.join(base_dir, row['file'])
            text = str(row['text'])
            
            if not os.path.exists(audio_path):
                all_anomalies.append({
                    "dataset": dataset_name, "split": split_file, 
                    "file": row['file'], "issue": "File Missing", "duration": 0, "cps": 0
                })
                continue
                
            try:
                # 1. FAST MODE: Read the MP3 header
                duration = librosa.get_duration(path=audio_path)
                
                # 2. DEEP SCAN: If header claims >15s, bypass the fake Xing header and measure actual waves
                if duration > 15.0:
                    y, sr = librosa.load(audio_path, sr=None)
                    duration = librosa.get_duration(y=y, sr=sr)
                    
                char_count = len(text.replace(" ", "")) 
                cps = char_count / duration if duration > 0 else 0
                    
                # 3. HEURISTIC CHECK
                if cps > 35:
                    all_anomalies.append({
                        "dataset": dataset_name, "split": split_file, "file": row['file'], 
                        "issue": "Too Short", "duration": round(duration, 2), "cps": round(cps, 2)
                    })
                elif cps < 1.5:  # 1.5 allows for slow Mujawwad recitations
                    all_anomalies.append({
                        "dataset": dataset_name, "split": split_file, "file": row['file'], 
                        "issue": "Too Long", "duration": round(duration, 2), "cps": round(cps, 2)
                    })
                else:
                    total_valid += 1
                    
            except Exception as e:
                all_anomalies.append({
                    "dataset": dataset_name, "split": split_file, "file": row['file'], 
                    "issue": f"Corrupt: {str(e)[:20]}", "duration": 0, "cps": 0
                })

# --- Final Output Report ---
print("\n" + "="*50)
print("🎯 FINAL AUDIT RESULTS")
print("="*50)
print(f"✅ Total Valid Files: {total_valid}")
print(f"❌ Total Anomalies:   {len(all_anomalies)}")

if all_anomalies:
    print("\n⚠️ Anomalies detected! Review the list below:")
    anomaly_df = pd.DataFrame(all_anomalies)
    
    # Sort so issues of the same type or from the same folder are grouped together
    anomaly_df = anomaly_df.sort_values(by=["dataset", "issue"])
    
    # Print the entire dataframe cleanly
    print(anomaly_df.to_string(index=False))
else:
    print("\n🎉 Perfect! No anomalies found. Your dataset is clean and ready for ML.")