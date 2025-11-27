# ⚡ FileNotFoundError? Read This First (2-min read)

**You're seeing:**
```
FileNotFoundError: [Errno 2] No such file or directory: 
  'brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData'
```

**Why:** The training data doesn't exist yet. You need to download it.

---

## 🚀 3 Simple Steps to Fix

### Step 1️⃣: Pick Your Data Source

| Source | Time | Setup | Recommended? |
|--------|------|-------|--------------|
| **Synapse** | 30-60 min download | Get free token | ✅ **YES** |
| **Google Drive** | Upload time | Have data locally | If you have data |
| **Diagnostic** | 1 min | Check what you have | If unsure |

### Step 2️⃣: Run the Solution

**→ Go to:** `COPY_PASTE_SOLUTIONS.md`

Pick Solution A, B, or C. Copy the code. Paste into a new notebook cell. Run it.

### Step 3️⃣: Run Training Cell

Once the solution completes, run the training cell. It will work! ✅

---

## 🎯 Fastest Path to Success

**If you have 1-2 hours:**
1. Open `COPY_PASTE_SOLUTIONS.md`
2. Copy **Solution A** code
3. Paste into new cell in notebook
4. Enter your Synapse token when prompted
5. Wait for download to complete
6. Run training cell

**Total time:** ~1-2 hours (mostly waiting for download)

**Result:** Model training on Colab with full 500+ case dataset ✅

---

## ❓ Which Solution Should I Use?

**Solution A (Synapse):**
```
✅ Official source - guaranteed fresh data
✅ Complete 500+ case dataset
✅ One-time setup
❌ Takes 30-60 min to download
❌ Needs free Synapse account + token
```
**👉 Best if:** You want official data and have an hour to wait

---

**Solution B (Google Drive):**
```
✅ Fast if you have data locally
✅ Works offline after upload
❌ Takes hours to upload 500 GB
❌ Drive access slower than local
```
**👉 Best if:** You already have BraTS data on your computer

---

**Solution C (Diagnostic):**
```
✅ Tells you exactly what's missing
✅ Takes 30 seconds
❌ Doesn't fix the problem
```
**👉 Best if:** You're not sure what's happening

---

## 📖 Full Guides

- **`COPY_PASTE_SOLUTIONS.md`** ← Ready-to-use code (start here!)
- **`FIX_DATA_PATH.md`** ← Detailed explanation of each option
- **`TROUBLESHOOTING.md`** ← 30+ solutions for other problems

---

## ✅ After Data is Downloaded

The training cell will automatically:
1. Find your data ✅
2. Verify ~500 BraTS cases ✅
3. Start training 🎯
4. Show loss decreasing each epoch 📉
5. Save model after training ✅

You'll see:
```
✅ Total cases found: 500
   [10/100] Loss: 1.234567
   [20/100] Loss: 1.123456
   ...
✅ Epoch 1 completed
   Cases processed: 95/100
   Average Loss: 1.015234
```

---

## 🆘 Still Getting Error?

### Error: "No such file or directory"
→ Data not downloaded/mounted yet. Do Step 2 above.

### Error: "Access Denied" (Synapse)
→ Accept terms at synapse.org/BRATS first

### Error: "Timeout" (Synapse download)
→ Normal for large dataset. Let it run. Click "RUN ANYWAY" if prompted.

### Other error?
→ Check `TROUBLESHOOTING.md`

---

## 🎓 What Happens Next

### ✅ After Training Completes
1. Model saved as `unet3d_brats_gnn.pth`
2. Training plot shows loss vs epoch
3. Ready to test on new cases

### ✅ Testing Your Model
Run the test cell to:
- Load trained model
- Predict on single BraTS case
- Show 3-panel visualization (MRI + predicted tumor + overlay)
- Calculate pixel accuracy

### ✅ Final Results
- Pixel accuracy: ~85-90% (depends on hyperparams)
- Per-class metrics (IoU, Dice)
- Visualization of predictions
- Model saved to Google Drive (optional)

---

## 💾 TL;DR

```
1. Open COPY_PASTE_SOLUTIONS.md
2. Pick Solution A (easiest) or B
3. Copy code, paste in notebook, run
4. Wait for download
5. Run training cell
6. Model trains! ✅
```

**Time investment:**
- Solution A: ~1.5 hours (1 hr download + 30 min setup + training)
- Solution B: ~2-4 hours (depends on upload speed)

**Result:** Working brain tumor segmentation model on Colab! 🧠

---

**Ready?** → Open `COPY_PASTE_SOLUTIONS.md` now
