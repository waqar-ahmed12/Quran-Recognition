import os
import pandas as pd
import subprocess
import sys
import arabic_reshaper
from bidi.algorithm import get_display

# Change this to whatever CSV you want to check right now
csv_path = "quran_asr_dataset_Prof/val.csv"
base_dir = "quran_asr_dataset_Prof"

df = pd.read_csv(csv_path)

if 'flag' not in df.columns:
    df['flag'] = ""

def fix_arabic(text):
    """Reshapes Arabic letters and forces Right-To-Left direction for Linux terminals"""
    reshaped_text = arabic_reshaper.reshape(str(text))
    bidi_text = get_display(reshaped_text)
    return bidi_text

print("\n" + "="*60)
print("🎧 QURAN DATASET ANNOTATOR (Terminal Edition)")
print("="*60)
print("Audio Controls:")
print("  [+] = Speed Up (+0.5x)")
print("  [-] = Slow Down (-0.5x)")
print("  [r] = Replay audio at current speed")
print("\nAnnotation Controls:")
print("  [ENTER] = Good (Move to next)")
print("  [m]     = Merged (Read multiple ayahs in one breath)")
print("  [c]     = Cut off (Audio ends before text finishes)")
print("  [w]     = Wrong (Text and audio don't match)")
print("  [q]     = Quit and Save Progress")
print("="*60 + "\n")

# Default starting speed
current_speed = 2.0

for index, row in df.iterrows():
    # Skip files you have already flagged
    if pd.notna(row['flag']) and row['flag'] != "":
        continue

    audio_path = os.path.join(base_dir, row['file'])
    
    # Fix the Arabic text for the terminal
    text = fix_arabic(row['text'])

    # Inner loop so we can change speed and replay the SAME file without advancing
    while True:
        print(f"\n[{index + 1}/{len(df)}] File: {row['file']} | Speed: {current_speed}x")
        print(f"Text: {text}")

        # Play audio at the current dynamic speed
        process = subprocess.Popen(
            ["ffplay", "-nodisp", "-autoexit", "-af", f"atempo={current_speed}", audio_path],
            stdout=subprocess.DEVNULL,  
            stderr=subprocess.DEVNULL
        )

        user_input = input("Flag [Enter/m/c/w | + / - / r | q]: ").strip().lower()

        # Instantly stop the audio when you press a key
        process.terminate()

        # Handle Speed & Replay Controls
        if user_input == '+':
            current_speed = min(3.0, current_speed + 0.5)
            continue # Loop again to replay at new speed
        elif user_input == '-':
            current_speed = max(0.5, current_speed - 0.5)
            continue # Loop again to replay at new speed
        elif user_input == 'r':
            continue # Loop again to replay at current speed
            
        # Handle Annotation Controls
        elif user_input == 'q':
            print("\nSaving progress and quitting. See you later!")
            df.to_csv(csv_path, index=False)
            sys.exit(0)
        elif user_input == 'm':
            df.at[index, 'flag'] = "Merged"
            break
        elif user_input == 'c':
            df.at[index, 'flag'] = "Cut off"
            break
        elif user_input == 'w':
            df.at[index, 'flag'] = "Wrong"
            break
        else:
            df.at[index, 'flag'] = "Good"
            break # Break the inner loop to move to the next file

    # Saves to CSV immediately after every new annotation
    df.to_csv(csv_path, index=False)

print("\n✅ You have finished all files! Flags saved to:", csv_path)

'''
m multiple aaya
c audio ends before text
w text and audio not match
q quit

[77/416] File: audio/Abdullah_Matroud_128kbps_001004.mp3 | Speed: 3.0x
Minshawy_Teacher_128kbps_001003.mp3 | w




val 
Minshawy_Teacher_128kbps_001002.mp3
/Husary_Muallim_128kbps_001007.mp3 | Speed: 3.0x
'''



# أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ