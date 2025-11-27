# 🔧 Colab Troubleshooting Guide

## Table of Contents
1. Installation Issues
2. Data Download Problems
3. Training Issues
4. Memory & Performance
5. Testing & Visualization
6. File Saving Issues

---

## 🔴 Installation Issues

### Problem: `pip install` fails with SSL error
```
ERROR: Could not fetch URL https://pypi.org/... SSLError: ...
```

**Solution**:
```python
!pip install --upgrade certifi
!pip install --upgrade torch torchvision torchaudio
```

### Problem: `No module named 'monai'` after installation
```
ModuleNotFoundError: No module named 'monai'
```

**Solution 1**: Make sure you ran the install cell
**Solution 2**: Restart kernel after installing
```python
# Top menu: Runtime → Restart runtime
# Then re-run install cell
```

### Problem: `torch` installed but CUDA not available
```
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(device)  # Shows "cpu" instead of "cuda"
```

**Solution**:
```python
# Runtime → Change runtime type → GPU (T4)
# Close and reopen the notebook
# Run again: torch.cuda.is_available()  # Should be True
```

### Problem: Version conflicts
```
ERROR: pip's dependency resolver does not currently take...
```

**Solution**: This is a warning, usually safe to ignore. If errors:
```python
!pip install torch==1.10.0 --no-deps
!pip install torchvision --no-deps
!pip install nibabel monai MedPy pandas
```

---

## 🔴 Data Download Problems

### Problem: Download stops or very slow
```
⏳ Downloading BraTS2023...  [=====>    ] 35%
(stuck for minutes)
```

**Causes**: 
- Network interruption
- Synapse server slow
- Session timeout

**Solutions**:
1. **Check internet**: Restart WiFi or use wired connection
2. **Restart download**: Restart runtime and re-run Cell 3
3. **Use different time**: Try downloading at off-peak hours
4. **Check space**: Ensure you have 50GB free (run `!df -h`)

### Problem: Auth token expired
```
SynapseAuthenticationError: Invalid credentials provided
```

**Solution**:
1. Go to https://www.synapse.org → Sign in
2. Click your profile → Settings
3. Find "Personal Access Tokens" → Create New Token
4. Copy new token
5. Replace in notebook Cell 3:
```python
syn.login(authToken="YOUR_NEW_TOKEN_HERE")
```

### Problem: Can't download - "You must accept the data agreement"
```
SynapseAuthenticationError: You must accept terms of service
```

**Solution**:
1. Open https://www.synapse.org/syn51514105
2. Scroll down → Accept Terms & Data Use
3. Re-run Cell 3

### Problem: Download succeeds but files missing
```
FileNotFoundError: brats_data/ASNR-MICCAI.../BraTS-GLI-01000-000/...
```

**Verify**:
```python
import os
base_dir = "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
cases = [d for d in os.listdir(base_dir) if d.startswith("BraTS")]
print(f"Found {len(cases)} cases")
print(cases[:5])  # Show first 5
```

If empty, re-run download with:
```python
# Clear old data first
!rm -rf brats_data
# Then re-run download cell
```

---

## 🔴 Training Issues

### Problem: Training very slow
```
[1/100] Loss: 0.954832  (takes 2+ minutes)
```

**Check GPU**:
```python
!nvidia-smi  # Should show GPU memory usage
```

**If no GPU showing**:
- Runtime → Change runtime type → Ensure GPU is selected
- Restart runtime

**If GPU is set but slow**:
- May be a weaker GPU (check with `!nvidia-smi`)
- This is normal; let it run

### Problem: Training crashes with OOM (Out of Memory)
```
RuntimeError: CUDA out of memory
```

**Current setup is already optimized** (batch size = 1)

**Solutions**:
1. **Restart and retry**: Runtime → Restart runtime → Re-run Cell 6
   - This often fixes it (memory leak cleared)

2. **Skip problematic cases**:
   - The code already handles this
   - Look for "⚠️ Error processing" messages
   - Training continues for other cases

3. **Reduce computation**:
   - Set `MAX_CASES = 50` (instead of 100)
   - Set `EPOCHS = 10` (instead of 25)

### Problem: Loss is NaN or Inf
```
[10/100] Loss: nan
```

**Causes**: Bad labels or numerical instability

**Verify labels are correct**:
```python
# In training loop, check first case:
print(f"Unique labels: {np.unique(mask)}")
print(f"Min: {mask.min()}, Max: {mask.max()}")
# Should be: [0 1 2 3] or subset
```

**Solution**: Code already handles bad labels:
```python
if torch.any(y_crop < 0) or torch.any(y_crop >= NUM_CLASSES):
    print("⚠️  Bad labels, skipping")
    continue  # Skip this case
```

### Problem: Loss not decreasing
```
Epoch 1 Loss: 0.950
Epoch 2 Loss: 0.949
Epoch 3 Loss: 0.948  (barely changing)
```

**Causes**: 
- Learning rate too low
- Too few training cases
- Not enough epochs

**Solutions**:
1. Increase `MAX_CASES` to 300+
2. Increase `EPOCHS` to 50+
3. Run longer (training improves gradually)

**Normal pattern**:
```
Epoch 1: 1.2 → 0.9 → 0.7 (big drops)
Epoch 5: 0.5 → 0.4 → 0.35 (smaller drops)
Epoch 10+: 0.3 → 0.28 → 0.27 (tiny improvements)
```

### Problem: Session disconnected during training
```
Your session crashed for an unknown reason
```

**Prevent**:
- Colab free: Session dies after 12-24 hours
- Use Colab Pro ($10/month) for longer training
- Or split training into multiple sessions

**Resume training**:
```python
# Model is saved every epoch
model = UNet3D_GNN(...)
model.load_state_dict(torch.load("unet3d_brats_gnn.pth"))

# Continue training from EPOCHS onwards
for epoch in range(last_epoch, EPOCHS):
    # ... training code
```

---

## 🔴 Memory & Performance

### Problem: Colab running very slow
```
Everything takes 10x longer than expected
```

**Check what's running**:
```python
!nvidia-smi  # See GPU usage
!ps aux | grep python  # See CPU usage
```

**Solutions**:
1. Clear outputs: Edit → Clear all outputs
2. Restart: Runtime → Restart runtime
3. Close other tabs (reduces RAM used by browser)
4. Reduce MAX_CASES if GPU is at 99%

### Problem: Can't download files because storage full
```
No space left on device
```

**Check space**:
```python
!df -h  # Show disk usage
!du -sh brats_data/  # Show data size
```

**Solutions**:
```python
# Delete intermediate files
!rm -rf brats_data/  # Remove raw data after training
!rm *.png *.nii.gz 2>/dev/null  # Remove outputs

# Or delete checkpoints
!rm -rf exps/  # If using model checkpoints
```

### Problem: GPU memory increasing over epochs
```
Epoch 1: GPU 2GB used
Epoch 5: GPU 5GB used
Epoch 10: GPU 8GB used (crashes)
```

**Memory leak** - happens sometimes in Colab

**Solutions**:
1. Restart runtime every 5 epochs
2. Clear cache after each case:
```python
torch.cuda.empty_cache()  # Add after each case
```

3. Reduce case processing:
```python
# Instead of loading full 3D volume:
# Just load the patch you need
d, h, w = PATCH
img = img_nii.get_fdata()[d, h, w]
```

---

## 🔴 Testing & Visualization

### Problem: Can't load saved model
```
FileNotFoundError: [Errno 2] No such file or directory: 'unet3d_brats_gnn.pth'
```

**Verify file exists**:
```python
import os
print(os.path.exists("unet3d_brats_gnn.pth"))  # Should be True
print(os.listdir("."))  # List all files
```

**Solution**: Re-run training (Cell 6) to save model

### Problem: Test case file not found
```
FileNotFoundError: brats_data/.../BraTS-GLI-01665-000...
```

**Solution**:
```python
# List available cases
import os
DATA_DIR = "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
cases = os.listdir(DATA_DIR)
print(cases[:5])  # Show first 5 cases
CASE = cases[0]  # Use first available case
```

### Problem: Visualization doesn't show anything
```
# Blank plot appears
```

**Possible issues**:
1. Prediction not generated: Re-run Cell 7
2. Image all zeros: Check data loading in Cell 7

**Debug**:
```python
print(f"MRI min: {mri_slice.min()}, max: {mri_slice.max()}")
print(f"Pred min: {pred_slice.min()}, max: {pred_slice.max()}")
print(f"Unique pred values: {np.unique(pred_slice)}")
```

### Problem: Visualization has wrong colors
```
# Everything is dark/bright, hard to see
```

**Adjust visualization**:
```python
# Instead of:
ax1.imshow(mri_slice, cmap="gray")

# Try:
ax1.imshow(mri_slice, cmap="gray", vmin=mri_slice.min(), vmax=mri_slice.max())

# Or use percentile limits:
vmin = np.percentile(mri_slice, 2)
vmax = np.percentile(mri_slice, 98)
ax1.imshow(mri_slice, cmap="gray", vmin=vmin, vmax=vmax)
```

---

## 🔴 File Saving Issues

### Problem: Can't save to Google Drive
```
FileNotFoundError: /content/drive/MyDrive/... (No such file)
```

**Solutions**:
1. **Verify Drive is mounted**:
```python
import os
print(os.path.exists("/content/drive/MyDrive"))  # Should be True
```

2. **Create directory first**:
```python
import os
os.makedirs("/content/drive/MyDrive/BraTS_Results", exist_ok=True)
```

3. **Check Drive quota**: May be full
- Go to drive.google.com
- Check storage (bottom left)
- Delete files if needed

### Problem: Files too large to download
```
pred_output.nii.gz  (1.2 GB) - too big to download
```

**Solutions**:
1. **Save to Drive** (faster):
```python
shutil.copy("pred_output.nii.gz", "/content/drive/MyDrive/BraTS_Results/")
```

2. **Compress before download**:
```python
!zip -r results.zip unet3d_brats_gnn.pth brats_visualization.png
# Then download results.zip (~500 MB)
```

### Problem: Session ended before saving
```
Session crashed - no files saved
```

**Prevent**:
- Save to Drive (persists even if session dies)
- Download files every hour during training

**Recovery**:
- If you have local copy: Files are in `/content/` (gone with session)
- If saved to Drive: Files are in `/content/drive/MyDrive/`

---

## ✅ Quick Diagnostic Checklist

Run this cell anytime to diagnose issues:

```python
import torch
import os
import nibabel as nib

print("=" * 60)
print("DIAGNOSTIC CHECK")
print("=" * 60)

# Check GPU
print(f"\n1. GPU Available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"   Device: {torch.cuda.get_device_name(0)}")
    print(f"   GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

# Check data
print(f"\n2. Data Directory:")
DATA_DIR = "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
if os.path.exists(DATA_DIR):\n    cases = os.listdir(DATA_DIR)
    print(f"   Found {len(cases)} cases")
    print(f"   Sample: {cases[0]}")
else:
    print(f"   ❌ Not found: {DATA_DIR}")

# Check model file
print(f"\n3. Model File:")
if os.path.exists("unet3d_brats_gnn.pth"):
    print(f"   ✅ Found (size: {os.path.getsize('unet3d_brats_gnn.pth')/1e6:.1f} MB)")
else:
    print(f"   ❌ Not found")

# Check outputs
print(f"\n4. Output Files:")
for fname in ["pred_output.nii.gz", "brats_visualization.png"]:
    if os.path.exists(fname):
        print(f"   ✅ {fname}")
    else:
        print(f"   ❌ {fname}")

# Check Google Drive
print(f"\n5. Google Drive:")
if os.path.exists("/content/drive"):
    print(f"   ✅ Mounted")
else:
    print(f"   ❌ Not mounted (run mount cell)")

print("\n" + "=" * 60)
```

---

## 📞 Getting Help

If still stuck:

1. **Check error message**: Read the actual error, not just red text
2. **Google error**: Copy full error into Google Search
3. **Check Colab docs**: https://colab.research.google.com/help
4. **Try different approach**: 
   - Restart kernel
   - Re-run from Cell 1
   - Delete and re-upload notebook
5. **Ask on Stack Overflow**: Tag with `colab`, `pytorch`, `pytorch3d`

---

## 🎓 Learning Resources

- **PyTorch**: https://pytorch.org/tutorials/
- **Colab**: https://colab.research.google.com/notebooks/intro.ipynb
- **BraTS Challenge**: https://www.med.upenn.edu/cbica/brats2023/
- **NIfTI format**: https://brainder.org/2012/09/23/the-nifti-file-format-part-1/

---

**Good luck! You've got this! 🚀**

