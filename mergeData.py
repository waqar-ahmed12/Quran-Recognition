import pandas as pd
import shutil
from pathlib import Path

# Define your directory paths
ds1_path = Path("quran_asr_dataset")
ds2_path = Path("quran_asr_dataset_Prof")
merged_path = Path("merged_quran_dataset")

# Create the new merged audio directory
merged_audio_path = merged_path / "audio"
merged_audio_path.mkdir(parents=True, exist_ok=True)

csv_names = ["train.csv", "test.csv", "val.csv"]

for csv_name in csv_names:
    print(f"Merging {csv_name}...")

    # Load datasets
    df1 = pd.read_csv(ds1_path / csv_name, encoding='utf-8')
    df2 = pd.read_csv(ds2_path / csv_name, encoding='utf-8')

    # Concatenate both dataframes
    merged_df = pd.concat([df1, df2], ignore_index=True)
    
    # Drop duplicates keeping the first occurrence 
    # (so if a file is in both, it only appears once in the CSV)
    initial_count = len(merged_df)
    merged_df.drop_duplicates(subset=['file'], keep='first', inplace=True)
    final_count = len(merged_df)
    print(f"  - Dropped {initial_count - final_count} duplicate CSV entries.")

    # Save the merged CSV
    merged_df.to_csv(merged_path / csv_name, index=False, encoding='utf-8')

    # Copy audio files referenced in the merged dataframe
    for _, row in merged_df.iterrows():
        file_rel_path = row['file']  # e.g., 'audio/filename.mp3'
        dst = merged_path / file_rel_path
        
        # If the file is already in the merged folder, skip it completely
        if dst.exists():
            continue
            
        # Check which dataset has the file and copy it
        src1 = ds1_path / file_rel_path
        src2 = ds2_path / file_rel_path
        
        if src1.exists():
            shutil.copy2(src1, dst)
        elif src2.exists():
            shutil.copy2(src2, dst)
        else:
            print(f"  ! Warning: {file_rel_path} not found in either dataset directory.")

print("\nMerging complete! Your deduplicated dataset is in 'merged_quran_dataset'.")