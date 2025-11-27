# 🔧 Exact Notebook Changes: Step-by-Step

**Goal:** Fix FileNotFoundError by adding a data setup cell to your Colab notebook

---

## 📍 WHERE to Add the Cell

Open `BraTS_Colab_Complete.ipynb` in Colab. 

**Insert new cell between:**
- **After:** "Step 3️⃣: Download BraTS Dataset" (if it exists)
- **Before:** "Step 6️⃣: Start Training"

If Step 3 doesn't exist, insert anywhere before training.

**How to insert in Colab:**
1. Click on any cell
2. Click `+ Code` button above it
3. Paste solution below
4. Click Run ▶️

---

## 🔹 RECOMMENDED: Solution A - Synapse (Copy-Paste This)

### Option A1: With Secure Token Prompt

**Copy exactly:**
```python
#@title 📥 Download BraTS from Synapse (Recommended)
!pip install synapseclient synapseutils --no-cache-dir -q

from getpass import getpass
import synapseutils

print("="*60)
print("🧠 DOWNLOADING BRATS DATASET FROM SYNAPSE")
print("="*60)
print("\nYou'll need a free Synapse account:")
print("  1. Go to synapse.org")
print("  2. Login or sign up (free)")
print("  3. Accept BraTS dataset terms")
print("  4. Settings → Personal Access Tokens")
print("  5. Generate a token and copy it")
print("\nPaste the token below when prompted.\n")

token = getpass('🔑 Enter your Synapse Personal Access Token (hidden): ')

print("\n⏳ Starting download...")
print("   Dataset: syn51514105 (BraTS 2023 GLI Challenge)")
print("   Size: ~500 GB")
print("   Time: 30-60 minutes")
print("   You can monitor progress below.\n")

try:
    synapseutils.syncFromSynapse(
        entity='syn51514105',
        path='brats_data',
        downloadFile=True,
        ifcollision='overwrite.local'
    )
    
    print("\n" + "="*60)
    print("✅ DOWNLOAD COMPLETE!")
    print("="*60)
    print("\nData location:")
    print("  brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData")
    
    # Verify
    import os
    data_dir = 'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'
    if os.path.exists(data_dir):
        cases = [d for d in os.listdir(data_dir) if d.startswith('BraTS')]
        print(f"\n✅ Verified: {len(cases)} BraTS cases found")
        print("\n👉 Next: Run the 'Start Training' cell")
    else:
        print("\n⚠️  Warning: Data folder not found at expected location")
        
except Exception as e:
    print(f"\n❌ Download failed: {e}")
    print("\nTroubleshooting:")
    print("  • Did you paste your Synapse token correctly?")
    print("  • Did you accept the BraTS dataset terms?")
    print("  • Is your internet connection stable?")
    print("  • Check TROUBLESHOOTING.md for more help")
```

---

## 🔹 Alternative: Solution B - Google Drive

### Option B1: Mount Drive with Data

**Copy exactly:**
```python
#@title 📂 Mount Google Drive & Link Data
from google.colab import drive
import os

print("="*60)
print("MOUNTING GOOGLE DRIVE")
print("="*60)
print("\n📍 You need:")
print("  1. BraTS dataset already uploaded to Google Drive")
print("  2. Folder path: Google Drive/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData")
print("  3. Or: Google Drive/BraTS_Data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData\n")

drive.mount('/content/drive', force_remount=True)
print("\n✅ Google Drive mounted")

# Try to find and link the data
possible_paths = [
    '/content/drive/MyDrive/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData',
    '/content/drive/MyDrive/BraTS_Data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData',
    '/content/drive/MyDrive/brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData',
]

# Create local symlink
LOCAL_PATH = 'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'
os.makedirs('brats_data', exist_ok=True)

found = False
for drive_path in possible_paths:
    if os.path.exists(drive_path):
        print(f"\n✅ Found data at: {drive_path}")
        
        # Remove old symlink if exists
        if os.path.islink(LOCAL_PATH):
            os.remove(LOCAL_PATH)
        
        # Create symlink
        try:
            os.symlink(drive_path, LOCAL_PATH)
            print(f"✅ Created symlink to: {LOCAL_PATH}")
            found = True
            break
        except:
            print(f"⚠️  Symlink failed, copying instead (may take a while)...")
            import shutil
            shutil.copytree(drive_path, LOCAL_PATH)
            print(f"✅ Data copied to: {LOCAL_PATH}")
            found = True
            break

if found:
    # Verify
    cases = [d for d in os.listdir(LOCAL_PATH) if d.startswith('BraTS')]
    print(f"\n✅ Ready! Found {len(cases)} BraTS cases")
    print("\n👉 Next: Run the 'Start Training' cell")
else:
    print(f"\n❌ ERROR: Could not find BraTS data in Google Drive")
    print(f"\nExpected location:")
    for path in possible_paths:
        print(f"  {path}")
    print(f"\n⚠️  Please upload your BraTS folder to Google Drive first")
```

---

## 🔹 Alternative: Solution C - Diagnostic Check

### Option C1: See What You Have

**Copy exactly:**
```python
#@title 🔍 Check What Data I Have (Diagnostic)
import os

print("="*60)
print("DIAGNOSTIC CHECK")
print("="*60)

# Current directory
cwd = os.getcwd()
print(f"\n📂 Current directory: {cwd}\n")

# Check for brats_data folder
print("Checking 'brats_data' folder:")
if os.path.exists('brats_data'):
    print("  ✅ Folder exists")
    
    # Look for the main data folder
    target = 'ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'
    target_path = os.path.join('brats_data', target)
    
    if os.path.exists(target_path):
        cases = [d for d in os.listdir(target_path) if d.startswith('BraTS')]
        print(f"  ✅ TARGET FOLDER FOUND!")
        print(f"     {target}/")
        print(f"     Contains {len(cases)} BraTS cases")
        print(f"\n  ✅ YOU'RE READY TO TRAIN!")
        print(f"     Just run the 'Start Training' cell")
    else:
        print(f"  ❌ Target folder not found")
        print(f"     Expected: brats_data/{target}")
        print(f"\n     Contents of brats_data/:")
        for item in os.listdir('brats_data')[:10]:
            print(f"       - {item}")
        
        print(f"\n  📋 What to do:")
        print(f"     1. Delete 'brats_data' folder")
        print(f"     2. Use Solution A (Synapse) to download")
        print(f"        OR Solution B (Drive) to mount data")
else:
    print("  ❌ Folder does not exist")
    print(f"\n  📋 What to do:")
    print(f"     1. Use Solution A (Synapse) to download")
    print(f"        OR Solution B (Drive) to mount data")
    print(f"     2. Then run 'Start Training' cell")

# Check Drive
print("\n\nChecking Google Drive:")
if os.path.exists('/content/drive'):
    print("  ✅ Drive is mounted")
    drive_items = os.listdir('/content/drive/MyDrive')
    
    # Look for any BraTS-related folders
    brats_items = [item for item in drive_items if 'brats' in item.lower() or 'BraTS' in item]
    
    if brats_items:
        print(f"  ✅ Found BraTS-related folders:")
        for item in brats_items:
            print(f"     - {item}/")
        print(f"\n     Use Solution B (Drive) to mount this data")
    else:
        print(f"  ℹ️  No BraTS data found on Drive yet")
        print(f"     You'll need to download (Solution A) or upload first")
else:
    print("  ℹ️  Drive not mounted")
    print("     Click mount button or use Solution B")

print("\n" + "="*60)
print("RECOMMENDATION:")
print("="*60)
if os.path.exists(target_path):
    print("✅ Your data is ready! Run 'Start Training' now.")
else:
    print("📥 Use SOLUTION A (Synapse) - easiest & fastest")
    print("   OR")
    print("📂 Use SOLUTION B (Drive) - if you have data locally")
```

---

## 📍 AFTER Adding Your Solution Cell

### 1. Run Your Solution Cell
- Click **▶️ Run**
- Wait for completion
- Look for ✅ success message

### 2. Check the Output

**If you see:**
```
✅ DOWNLOAD COMPLETE!
✅ Verified: 500 BraTS cases found
```
→ **Great!** Go to next step.

**If you see an error:**
→ Check `TROUBLESHOOTING.md`

### 3. Run the Training Cell
The next cell is "Step 6️⃣: Start Training"
- Click **▶️ Run**
- Watch for:
  ```
  ✅ Total cases found: 500
  [10/100] Loss: 1.234567
  ```

---

## 🎯 Checklist

After adding and running your solution cell:

- [ ] Cell ran without error
- [ ] Output shows "✅" messages
- [ ] Shows "X BraTS cases found" where X > 100
- [ ] Shows location of data
- [ ] Ready to train

If all ✅, proceed to training cell. If not, check `TROUBLESHOOTING.md`.

---

## 🆘 Troubleshooting Quick Links

| Problem | Solution |
|---------|----------|
| "Access Denied" (Synapse) | Accept terms at synapse.org/BRATS |
| "Download timeout" | Let it run, click "RUN ANYWAY" |
| "ModuleNotFoundError" | Try again, pip install sometimes needs retry |
| Other error | Check `TROUBLESHOOTING.md` |

---

## 📊 Expected Times

| Solution | Download | Setup | Total |
|----------|----------|-------|-------|
| A (Synapse) | 30-60 min | 2 min | ~1 hour |
| B (Drive) | 0 min (pre-uploaded) | 5 min | ~5 min* |
| C (Diagnostic) | 0 min | 1 min | ~1 min |

*\*B assumes data already uploaded to Drive. Uploading 500 GB takes hours.*

---

**Next step:** Pick Solution A, B, or C above, copy the code, and run it! ✅
