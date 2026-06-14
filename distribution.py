# import pandas as pd
# import matplotlib.pyplot as plt
# import seaborn as sns
# import re
# from pathlib import Path

# # 1. Path Configuration
# merged_path = Path("merged_quran_dataset")
# csv_files = ["train.csv", "test.csv", "val.csv"]

# def parse_metadata(filepath):
#     """
#     Extracts speaker name and verse ID.
#     Format: 'audio/Fares_Abbad_64kbps_001005.mp3' 
#     Returns: ('Fares_Abbad', '001:005')
#     """
#     filename = Path(filepath).name
#     # Regex to capture Speaker and the 6-digit SurahAyah code
#     match = re.search(r'^(.*?)(?:_\d+kbps)?_(\d{3})(\d{3})\.mp3$', filename)
#     if match:
#         speaker = match.group(1)
#         verse_id = f"{match.group(2)}:{match.group(3)}"
#         return speaker, verse_id
#     return "Unknown", "Unknown"

# # 2. Load Data
# dfs = []
# for csv in csv_files:
#     p = merged_path / csv
#     if p.exists():
#         temp_df = pd.read_csv(p, encoding='utf-8')
#         temp_df['split'] = csv.split('.')[0]
#         dfs.append(temp_df)

# df = pd.concat(dfs, ignore_index=True)

# # 3. Apply Metadata Extraction
# df[['speaker', 'verse']] = df['file'].apply(lambda x: pd.Series(parse_metadata(x)))

# # 4. Visualization
# sns.set_theme(style="darkgrid")
# fig, axes = plt.subplots(2, 2, figsize=(20, 14))

# # Plot 1: Flag Distribution (Quality)
# sns.countplot(data=df, x='flag', ax=axes[0, 0], palette='viridis')
# axes[0, 0].set_title('Samples per Quality Flag', fontsize=16)

# # Plot 2: Speaker Distribution (Top 20)
# top_speakers = df['speaker'].value_counts().head(20)
# sns.barplot(x=top_speakers.values, y=top_speakers.index, ax=axes[0, 1], palette='magma')
# axes[0, 1].set_title('Top 20 Speakers (Cleaned Names)', fontsize=16)

# # Plot 3: Verse Distribution (Top 20 most recorded verses)
# # This shows which verses have the most multi-speaker coverage
# top_verses = df['verse'].value_counts().head(20)
# sns.barplot(x=top_verses.values, y=top_verses.index, ax=axes[1, 0], color='teal')
# axes[1, 0].set_title('Top 20 Verses by Recording Count', fontsize=16)
# axes[1, 0].set_xlabel('Number of Speakers')

# # Plot 4: Split Balance
# sns.countplot(data=df, x='split', ax=axes[1, 1], palette='Set2')
# axes[1, 1].set_title('Train / Test / Val Split Balance', fontsize=16)

# plt.tight_layout()
# plt.show()

# # Print Summary
# print(f"Total Merged Samples: {len(df)}")
# print(f"Unique Speakers:      {df['speaker'].nunique()}")
# print(f"Unique Verses:        {df['verse'].nunique()}")

import pandas as pd
import re
from pathlib import Path

# Path to your merged folder
merged_path = Path("merged_quran_dataset")
csv_files = ["train.csv", "test.csv", "val.csv"]

def extract_verse_info(filepath):
    # Extracts Surah and Ayah from the last 6 digits (e.g., 001003 -> Surah 1, Ayah 3)
    match = re.search(r'(\d{3})(\d{3})\.mp3$', str(filepath))
    if match:
        return f"S{int(match.group(1))}:A{int(match.group(2))}"
    return "Unknown"

# Load and combine the data
dfs = [pd.read_csv(merged_path / f) for f in csv_files if (merged_path / f).exists()]
df = pd.concat(dfs, ignore_index=True)

# Add Verse ID column
df['verse_id'] = df['file'].apply(extract_verse_info)

# Calculate distribution
# We group by verse_id and text to see which text belongs to which ID
verse_dist = df.groupby(['verse_id', 'text']).size().reset_index(name='count')
verse_dist = verse_dist.sort_values(by='count', ascending=False)

print("--- Verse Distribution ---")
print(verse_dist.to_string(index=False))

# Optional: Visualize the counts
import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(10, 6))
sns.barplot(data=verse_dist, x='count', y='verse_id', palette='viridis')
plt.title(f"Distribution of {len(verse_dist)} Unique Verses")
plt.xlabel("Number of Audio Samples")
plt.ylabel("Verse (Surah:Ayah)")
plt.show()