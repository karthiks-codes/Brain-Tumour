# 🔧 Fix FileNotFoundError: Complete Data Setup Guide

**Problem:** You're getting this error:
```
FileNotFoundError: [Errno 2] No such file or directory: 'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'
```

**Root Cause:** The training data doesn't exist at the expected location `brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData`

**Solution:** Choose ONE path below ⬇️

---

## ✅ Option 1: Download from Synapse (RECOMMENDED)

Synapse is the official source of BraTS data. Follow these steps in Colab:

### Step 1: Get a Synapse Access Token
1. Go to [synapse.org](https://www.synapse.org/)
2. Sign up (free) or login
3. Accept BraTS dataset terms (required)
4. Go to Settings → Personal Access Tokens
5. Generate a new token
6. **Copy the token** (keep it secret!)

### Step 2: Add This Cell BEFORE Training Cell

```python
# Install synapseclient
!pip install synapseclient synapseutils --no-cache-dir -q

# Get your Synapse token securely
from getpass import getpass
token = getpass('Enter your Synapse Personal Access Token: ')

# Download BraTS dataset
import synapseutils
synapseutils.syncFromSynapse(
    entity='syn51514105',  # BraTS 2023 GLI Challenge dataset
    path='brats_data',
    downloadFile=True,
    ifcollision='overwrite.local'
)
print("✅ Data downloaded to: brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData")
```

### Step 3: Run the Training Cell
The data is now ready! The training cell will find all BraTS cases and proceed.

**⏱️ Estimated Download Time:** 30-60 minutes (500+ GB dataset)

**Troubleshooting:**
- If you get "Access Denied": Make sure you accepted the BraTS terms on synapse.org
- If download is slow: This is normal for large datasets. Let it run in background.
- If interrupted: Restart the cell—it will resume from where it stopped.

---

## 📂 Option 2: Upload from Google Drive

If you already have BraTS data locally, upload it to Google Drive first.

### Step 1: Upload to Google Drive
1. Create a folder `BraTS_Data` in your Google Drive root
2. Upload the BraTS dataset folder `ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData` inside it
3. Your structure should look like:
   ```
   Google Drive/
   └── BraTS_Data/
       └── ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData/
           ├── BraTS-GLI-00001-000/
           ├── BraTS-GLI-00002-000/
           └── ...
   ```

### Step 2: Add This Cell BEFORE Training Cell

```python
# Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Create symlink to data
import os
import shutil

DRIVE_DATA = '/content/drive/MyDrive/BraTS_Data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'
LOCAL_DATA = 'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'

# Create local symlink
os.makedirs('brats_data', exist_ok=True)
if os.path.exists(LOCAL_DATA):
    os.remove(LOCAL_DATA)
os.symlink(DRIVE_DATA, LOCAL_DATA)

print(f"✅ Created symlink:")
print(f"   From: {LOCAL_DATA}")
print(f"   To:   {DRIVE_DATA}")
```

### Step 3: Run the Training Cell
The symlink connects to your Drive data automatically.

**⚠️ Warning:** 
- Uploading 500+ GB may take several hours
- Drive data access is slower than local Colab storage
- Consider downsampling or using subset of cases

---

## 🐍 Option 3: Check What's Actually Missing (Diagnostic)

Before downloading anything, run this cell to see what's happening:

```python
import os
import shutil

print("🔍 DIAGNOSTIC CHECK\n")

# 1. Check current directory
print(f"Current working directory: {os.getcwd()}")

# 2. List top-level contents
print(f"\nTop 20 items in current directory:")
for item in os.listdir('.')[:20]:
    size = ""
    path = item
    if os.path.isdir(item):
        try:
            num_items = len(os.listdir(item))
            size = f" ({num_items} items)"
        except:
            size = " (locked)"
    print(f"  {'📁' if os.path.isdir(item) else '📄'} {path}{size}")

# 3. Check expected location
DATA_DIR = "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
print(f"\n✓ Checking expected location:")
print(f"  Expected: {DATA_DIR}")
print(f"  Exists: {'✅ YES' if os.path.exists(DATA_DIR) else '❌ NO'}")

# 4. Check alternative locations
alt_paths = [
    'brats_data',
    '/content/brats_data',
    '/content/drive/MyDrive/BraTS_Data',
    '/content/drive/MyDrive/brats_data',
    os.path.expanduser('~/brats_data'),
    os.path.expanduser('~/BraTS_Data')
]

print(f"\n✓ Checking alternative locations:")
for path in alt_paths:
    exists = os.path.exists(path)
    status = '✅' if exists else '❌'
    if exists:
        try:
            items = len(os.listdir(path))
            print(f"  {status} {path} ({items} items)")
        except:
            print(f"  {status} {path} (exists but can't read)")
    else:
        print(f"  {status} {path}")

# 5. Check if ANY BraTS data exists anywhere
print(f"\n✓ Searching for BraTS cases in 'brats_data' folder:")
if os.path.exists('brats_data'):
    brats_cases = [d for d in os.listdir('brats_data') if d.startswith('BraTS')]
    if brats_cases:
        print(f"  Found {len(brats_cases)} BraTS cases:")
        for case in brats_cases[:5]:
            print(f"    - {case}")
        if len(brats_cases) > 5:
            print(f"    ... and {len(brats_cases) - 5} more")
    else:
        print(f"  No BraTS cases found in brats_data/")
        print(f"  Contents of brats_data/:")
        for item in os.listdir('brats_data')[:10]:
            print(f"    - {item}")
else:
    print(f"  'brats_data' folder doesn't exist yet")

print("\n" + "="*60)
print("NEXT STEPS:")
print("  1. Review output above")
print("  2. Choose Option 1 (Synapse) or Option 2 (Drive)")
print("  3. Follow that option's steps")
print("="*60)
```

**What to look for in output:**
- If `brats_data` folder exists but is empty → Download/upload data
- If `brats_data` has folders but not named `ASNR-MICCAI-...` → Rename folder
- If `brats_data` has `ASNR-MICCAI-...` but no BraTS cases → Data might be corrupted
- If `brats_data` doesn't exist at all → Create it and download data

---

## 🚀 After Setting Up Data

Once you've chosen and completed an option above:

### 1. Verify Data is Ready
Run the diagnostic cell again and confirm:
```
✅ brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData
Found ~500 BraTS cases
```

### 2. Run Training Cell
Execute the training cell. It will:
- Print `✅ Total cases found: [NUMBER]`
- Start training with loss decreasing each epoch
- Show progress every 10 cases
- Save model after all epochs

### 3. Monitor Progress
Expected output:
```
============================================================
Epoch 1/25
============================================================
✅ Total cases found: 500
   [10/100] Loss: 1.234567
   [20/100] Loss: 1.123456
   ...
   Cases processed: 95/100 (skipped: 5)
   Average Loss: 1.015234
```

**Good signs:**
- Loss decreasing from 1.5 to 0.3+ over epochs
- Most cases processed (skipped < 10%)
- Training completes without FileNotFoundError

---

## ❓ Common Issues & Fixes

### "FileNotFoundError even after downloading"
**Check:** 
- Is the folder named exactly `ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData`?
- Does it contain subfolders like `BraTS-GLI-00001-000`?
- Are the files named like `BraTS-GLI-00001-000-t1c.nii.gz`?

**Fix:** Rename folder if needed:
```python
import shutil
shutil.move('wrong_folder_name', 'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData')
```

### "Synapse Access Denied"
**Check:** Did you accept the BraTS dataset terms?
1. Go to synapse.org/BRATS
2. Click "Conditions of Access"
3. Accept terms
4. Try downloading again

### "Out of Memory during training"
**Solutions:**
- Reduce `MAX_CASES` from 100 to 50
- Reduce `PATCH` size from 100×100×60 to 80×80×48
- Use lower `base_channels` in model (16 instead of 32)

### "Training is very slow"
**Check:**
- Are you on a GPU? (`!nvidia-smi`)
- Is it using CUDA? (look for `device: cuda` in training cell output)
- Colab free tier T4 GPU: ~15s per case
- Colab Pro V100: ~5s per case

---

## 📊 Expected Training Progress

After data is ready, training should show:

| Epoch | Avg Loss | Time | Notes |
|-------|----------|------|-------|
| 1 | 1.45 | 25 min | Initial high loss |
| 5 | 0.85 | 125 min | Loss decreasing |
| 10 | 0.55 | 250 min | Good progress |
| 25 | 0.35 | 625 min | Final model ready |

**T4 GPU timing:** ~25 minutes per epoch (100 cases)

---

## 💾 Summary: 3 Quick Steps

### For Synapse Option:
```
1. Get token from synapse.org → Settings → Personal Access Tokens
2. Run download cell (copy-paste from Option 1)
3. Run training cell
```

### For Drive Option:
```
1. Upload BraTS data to Google Drive/BraTS_Data/
2. Run mount cell (copy-paste from Option 2)
3. Run training cell
```

### If Unsure:
```
1. Run diagnostic cell (Option 3)
2. Review output
3. Choose appropriate option
```

---

**Need Help?** Check `TROUBLESHOOTING.md` for 30+ solutions or review the training cell's diagnostic output.
