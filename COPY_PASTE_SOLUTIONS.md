# 🎯 Copy-Paste Solutions: Fix FileNotFoundError

**Problem:** `FileNotFoundError: [Errno 2] No such file or directory: 'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'`

**Solution:** Add ONE of these cells to your notebook BEFORE the training cell.

---

## 🔹 Solution A: Download from Synapse (BEST)

**Where to add:** Insert new cell after "Mount Drive" cell, before "Start Training" cell

**Step 1:** Get token from [synapse.org](https://www.synapse.org/)
- Login/Sign up
- Accept BraTS 2023 terms
- Settings → Personal Access Tokens → Generate token
- Copy your token

**Step 2:** Add this cell to notebook:

```python
#@title Download BraTS from Synapse
!pip install synapseclient synapseutils --no-cache-dir -q

from getpass import getpass
import synapseutils

# Get token securely (paste when prompted)
token = getpass('🔑 Enter your Synapse Personal Access Token: ')

print("⏳ Downloading BraTS dataset from Synapse (syn51514105)...")
print("   This may take 30-60 minutes for full dataset (~500 GB)")
print("   You can monitor the progress below.\n")

synapseutils.syncFromSynapse(
    entity='syn51514105',  # BraTS 2023 GLI Challenge
    path='brats_data',
    downloadFile=True,
    ifcollision='overwrite.local'
)

print("\n✅ Download complete!")
print("   Location: brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData")
```

**Step 3:** Run this cell, enter token when prompted, wait for download

**Step 4:** Run training cell—it will find the data automatically

**Pros:**
- Official source, complete & verified dataset
- One-time setup
- Automatic resume if interrupted

**Cons:**
- Requires Synapse account & personal token
- Takes 30-60 min to download
- ~500 GB disk space needed

---

## 🔹 Solution B: Use Google Drive Data

**Where to add:** Insert new cell after "Mount Drive" cell, before "Start Training" cell

**Prerequisites:**
- You have BraTS data locally
- You uploaded folder `ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData` to `Google Drive/`

**Step 1:** Add this cell to notebook:

```python
#@title Mount Drive and Link to Data
from google.colab import drive
import os
import shutil

print("📂 Mounting Google Drive...")
drive.mount('/content/drive', force_remount=True)
print("✅ Drive mounted")

# Path to data on your Google Drive
DRIVE_PATH = '/content/drive/MyDrive/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'

# Create local symlink
LOCAL_PATH = 'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'

# Create brats_data folder if it doesn't exist
os.makedirs('brats_data', exist_ok=True)

# Create symlink (if it doesn't already exist)
if not os.path.exists(LOCAL_PATH):
    try:
        os.symlink(DRIVE_PATH, LOCAL_PATH)
        print(f"✅ Symlink created: {LOCAL_PATH}")
    except Exception as e:
        print(f"⚠️  Couldn't create symlink: {e}")
        print(f"   Copying data instead (slower)...")
        shutil.copytree(DRIVE_PATH, LOCAL_PATH)
        print(f"✅ Data copied to: {LOCAL_PATH}")

# Verify
if os.path.exists(LOCAL_PATH):
    cases = [d for d in os.listdir(LOCAL_PATH) if d.startswith('BraTS')]
    print(f"\n✅ Data ready! Found {len(cases)} BraTS cases")
else:
    raise FileNotFoundError(f"Data not found at {DRIVE_PATH}")
```

**Step 2:** Run this cell, authorize Drive access

**Step 3:** Run training cell

**Pros:**
- If you already have the data locally
- Faster than re-downloading
- Works if you have storage quota

**Cons:**
- Need to upload data first (slow for 500 GB)
- Read operations from Drive are slower
- Uses Drive storage quota

---

## 🔹 Solution C: Check What You Have (Diagnostic)

**Where to add:** Insert new cell ANYWHERE to diagnose the issue

```python
#@title Diagnostic: What Data Do I Have?
import os

print("🔍 DIAGNOSTIC CHECK\n" + "="*60)

# Current directory
print(f"\n1️⃣  Current working directory:\n   {os.getcwd()}\n")

# What's in current directory?
print(f"2️⃣  Top 15 items in current directory:")
for item in sorted(os.listdir('.')[:15]):
    if os.path.isdir(item):
        count = len(os.listdir(item)) if os.access(item, os.R_OK) else '?'
        print(f"   📁 {item}/ ({count} items)")
    else:
        print(f"   📄 {item}")

# Check for brats_data
print(f"\n3️⃣  Looking for 'brats_data' folder:")
if os.path.exists('brats_data'):
    print(f"   ✅ Found: brats_data/")
    print(f"   📂 Contents:")
    for item in sorted(os.listdir('brats_data'))[:5]:
        full_path = os.path.join('brats_data', item)
        if os.path.isdir(full_path):
            count = len(os.listdir(full_path))
            print(f"      - {item}/ ({count} items)")
        else:
            print(f"      - {item}")
    
    # Look for the specific folder
    target = 'ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'
    target_path = os.path.join('brats_data', target)
    if os.path.exists(target_path):
        cases = [d for d in os.listdir(target_path) if d.startswith('BraTS')]
        print(f"\n   ✅ FOUND TARGET FOLDER!")
        print(f"      {target_path}/")
        print(f"      Contains {len(cases)} BraTS cases")
    else:
        print(f"\n   ❌ TARGET FOLDER NOT FOUND:")
        print(f"      {target}")
        print(f"      Please download from Synapse or upload from Google Drive")
else:
    print(f"   ❌ NOT FOUND: brats_data/")
    print(f"   You need to download or upload the dataset")

# Check Drive if mounted
print(f"\n4️⃣  Checking Google Drive (if mounted):")
if os.path.exists('/content/drive'):
    print(f"   ✅ Drive is mounted at /content/drive/")
    drive_check = '/content/drive/MyDrive'
    if os.path.exists(drive_check):
        items = os.listdir(drive_check)
        print(f"   📂 Found {len(items)} items in MyDrive")
        print(f"      Looking for BraTS data...")
        for item in items:
            if 'brats' in item.lower() or 'BraTS' in item:
                print(f"      ✅ {item}")
else:
    print(f"   ❌ Drive not mounted")

print("\n" + "="*60)
print("\n📋 WHAT TO DO NEXT:\n")
print("   If 'ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData' exists:")
print("      → Go directly to training cell, it should work!")
print("\n   If 'brats_data' folder is empty or doesn't exist:")
print("      → Choose Solution A (Synapse) or B (Drive) above")
print("\n   If unsure:")
print("      → Use Solution A (Synapse) - it's the official source")
```

**Step 2:** Run this cell

**Step 3:** Read the output and decide which solution to use

**Pros:**
- No downloads/uploads
- Shows you exactly what's missing
- Helps diagnose the problem

**Cons:**
- Doesn't fix the problem, just shows it
- You still need to do Solution A or B after

---

## 📋 Decision Tree

```
Do you have a Synapse account?
├─ YES → Use Solution A (Synapse)
│  └─ Run download cell, enter token, wait
└─ NO → Use Solution B or C
   ├─ Have BraTS data locally?
   │  ├─ YES → Use Solution B (Drive)
   │  │  └─ Upload to Drive, run mount cell
   │  └─ NO
   │     └─ Use Solution C (Diagnostic)
   │        └─ Then do Solution A
   └─ OR just run Solution C to see what's missing
```

---

## ✅ Checklist: Before Running Training

After adding ONE of the solutions above:

```
□ Chose Solution A, B, or C
□ Added the cell to notebook
□ Ran the cell successfully
□ Output shows ✅ for data ready
□ See "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData" exists
□ Cell output shows "Found [number] BraTS cases"
□ Now ready to run training cell
```

---

## 🎯 Quick Copy-Paste: My Recommendation

**If you just want it to work:**

1. Run Solution C (diagnostic) first—takes 30 seconds
2. Read the output
3. Copy Solution A or B below based on output
4. Run it

**Most reliable:** Solution A (Synapse) - official source, guaranteed to work

---

**Still stuck?** Check `FIX_DATA_PATH.md` for full explanation or `TROUBLESHOOTING.md` for 30+ solutions.
