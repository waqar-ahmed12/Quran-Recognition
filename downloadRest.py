import os
import requests
import csv
import random
from tqdm import tqdm
from bs4 import BeautifulSoup
import re

# 1. ABSOLUTE PATH FIX: Hardcoding your exact path so Code Runner can't get lost
SCRIPT_DIR = "/home/waqar/Desktop/random/Quran Recognition"
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "quran_asr_dataset")
AUDIO_DIR = os.path.join(OUTPUT_DIR, "audio")

BASE_URL = "https://www.everyayah.com/data"
SURAH = "001"
NUM_AYAHS = 7

os.makedirs(AUDIO_DIR, exist_ok=True)

print(f"Scanning local directory: {AUDIO_DIR}")

# 2. ANTI-BOT FIX: Disguise the script as a normal Google Chrome browser
print("Fetching official reciter list from website...")
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
}
response = requests.get(BASE_URL + "/", headers=headers)
soup = BeautifulSoup(response.text, 'html.parser')

# Find all links in the directory
all_links = soup.find_all('a')
ignore_list = ['English', 'XML', 'images_png', 'quranpngs', 'timings_files', 'tools', 'translations', 'warsh', 'QuranText', 'QuranText_jpg']
reciters = []

for link in all_links:
    name = link.get_text()
    if "Parent Directory" in name or name in ["../", "/"]: 
        continue
    
    # NEW FIX: Strip all invisible whitespace, newlines, and carriage returns first!
    clean_name = name.strip() 
    clean_name = clean_name.rstrip('/')
    
    # If it is a folder (ends in /) and not in our ignore list, it's a reciter
    if link.get('href', '').endswith('/') and clean_name not in ignore_list:
        reciters.append(clean_name)

print("Total reciters found on site:", len(reciters))

# 3. Detect already downloaded reciters
existing_reciters = set()
for f in os.listdir(AUDIO_DIR):
    if f.endswith(".mp3"):
        reciter = re.split(r'_001|_bismillah', f)[0]
        existing_reciters.add(reciter)

print("Already downloaded reciters:", len(existing_reciters))

missing_reciters = [r for r in reciters if r not in existing_reciters]
print("Reciters left to download:", len(missing_reciters))

if len(missing_reciters) == 0:
    print("\nNo new reciters to download. Skipping to CSV rebuild...")
else:
    print("Downloading Quran text...")
    try:
        quran_api = "https://api.alquran.cloud/v1/surah/1/quran-uthmani"
        ayahs = requests.get(quran_api).json()["data"]["ayahs"]
        ayah_text = {a["numberInSurah"]: a["text"] for a in ayahs}
    except Exception as e:
        print(f"API Error: {e}")
        exit()

    def download(url, path):
        if os.path.exists(path):
            return True
        try:
            r = requests.get(url, stream=True, timeout=30, headers=headers)
            
            # If it's not 200 OK, tell us exactly what the server said!
            if r.status_code != 200:
                print(f"  [Failed] Server returned Code {r.status_code} for {filename}")
                return False
                
            total = int(r.headers.get("content-length", 0))
            with open(path, "wb") as f, tqdm(
                total=total, desc=os.path.basename(path), unit="B", unit_scale=True, leave=False
            ) as bar:
                for chunk in r.iter_content(8192):
                    f.write(chunk)
                    bar.update(len(chunk))
            return True
        except Exception as e:
            print(f"  [Crash] {e}")
            return False

    print("\nDownloading missing reciters...\n")
    for reciter in missing_reciters:
        print(f"Reciter: {reciter}")
        # Bismillah
        bism_url = f"{BASE_URL}/{reciter}/bismillah.mp3"
        bism_path = os.path.join(AUDIO_DIR, f"{reciter}_bismillah.mp3")
        download(bism_url, bism_path)

        # Ayahs
        for ayah in range(1, NUM_AYAHS + 1):
            ayah_str = str(ayah).zfill(3)
            filename = f"{SURAH}{ayah_str}.mp3"
            url = f"{BASE_URL}/{reciter}/{filename}"
            path = os.path.join(AUDIO_DIR, f"{reciter}_{filename}")
            if not download(url, path):
                print(f"  Missing: {filename}")

print("\nRebuilding dataset splits...")

# Hardcode the text so it works even if we skip the download loop
BISMILLAH_TEXT = "بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ"
quran_api = "https://api.alquran.cloud/v1/surah/1/quran-uthmani"
ayahs = requests.get(quran_api).json()["data"]["ayahs"]
ayah_text = {a["numberInSurah"]: a["text"] for a in ayahs}

dataset = []
for f in os.listdir(AUDIO_DIR):
    if f.endswith(".mp3"):
        if "bismillah" in f:
            dataset.append({"file": f"audio/{f}", "text": BISMILLAH_TEXT})
        else:
            try:
                ayah_num_str = f.split(".mp3")[0][-3:]
                ayah = int(ayah_num_str)
                dataset.append({"file": f"audio/{f}", "text": ayah_text[ayah]})
            except ValueError:
                pass

random.shuffle(dataset)
train_end = int(0.8 * len(dataset))
val_end = int(0.9 * len(dataset))

train = dataset[:train_end]
val = dataset[train_end:val_end]
test = dataset[val_end:]

def save_csv(name, rows):
    path = os.path.join(OUTPUT_DIR, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "text"])
        writer.writeheader()
        writer.writerows(rows)

save_csv("train.csv", train)
save_csv("val.csv", val)
save_csv("test.csv", test)

print("\nFinal dataset:")
print("Total samples:", len(dataset))
print("Train:", len(train))
print("Val:", len(val))
print("Test:", len(test))