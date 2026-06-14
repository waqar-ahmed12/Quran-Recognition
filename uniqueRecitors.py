import pandas as pd
import os

# Define the folder where your CSVs are located
data_dir = "quran_asr_dataset"
files = ['train.csv', 'val.csv', 'test.csv']

# Build the full paths: e.g., 'quran_asr_dataset/train.csv'
data_frames = []
for f in files:
    full_path = os.path.join(data_dir, f)
    if os.path.exists(full_path):
        print(f"Loading {full_path}...")
        data_frames.append(pd.read_csv(full_path))
    else:
        print(f"⚠️ Warning: Could not find {full_path}")

# Only concatenate if we found at least one file
if data_frames:
    df_all = pd.concat(data_frames)
    
    # Extract reciter name from the 'file' column
    # Format: audio/ReciterName_001001.mp3 -> extracts ReciterName
    df_all['reciter'] = df_all['file'].str.extract(r'audio/(.*)_')
    
    unique_reciters = df_all['reciter'].unique()
    
    print("\n" + "="*30)
    print(f"Total Unique Reciters: {len(unique_reciters)}")
    print("="*30)
    for r in sorted(unique_reciters):
        print(f" - {r}")
else:
    print("❌ Error: No CSV files were found. Check your folder structure!")