# ⚡ Colab Quick Reference Card

## 🚀 Run Everything in 4 Steps

### **STEP 1: Setup** (5 min)
```
1. Open colab.research.google.com
2. New Notebook → Name it
3. Runtime → Change runtime type → GPU (T4)
4. Upload BraTS_Colab_Complete.ipynb
```

### **STEP 2: Install** (3-5 min)
```
Run Cell 1: Install Dependencies
✅ When done, see "successfully installed"
```

### **STEP 3: Download Data** (30-45 min)
```
Run Cell 3: Download BraTS2023
⏳ Watch progress bar (20-30 GB)
Takes time but you only do it once!
```

### **STEP 4: Run Pipeline** (2-3 hours)
```
Run Cells in order:
  Cell 4  → Define Model       ✅ 1 min
  Cell 5  → Utilities          ✅ 1 min
  Cell 6  → Train Model        ⏳ 1.5-2 hours
  Cell 7  → Test on 1 case    ✅ 5 min
  Cell 8  → Visualize          ✅ 1 min
  Cell 9  → Metrics (optional) ✅ 1 min
```

---

## 📊 What Each Part Does

| Cell | Purpose | Time | Notes |
|------|---------|------|-------|
| 1 | Install packages | 5min | Run once per session |
| 2 | Mount Drive | 1min | Optional (for saving) |
| 3 | Download data | 45min | 20-30 GB, run once |
| 4 | Model architecture | 1min | 3D U-Net with GNN |
| 5 | Config & functions | 1min | Loss, normalization |
| 6 | **TRAIN** | 120min | 🔥 Main training loop |
| 7 | **TEST** | 5min | Single case inference |
| 8 | **VISUALIZE** | 1min | 3-panel plot |
| 9 | Metrics | 1min | IoU, Dice scores |
| 10 | Save to Drive | 2min | Backup results |

---

## 🎯 Key Parameters to Know

```python
PATCH = (slice(50,150), slice(50,150), slice(30,90))
        ↑ Extract 100×100×60 voxel region

EPOCHS = 25
        ↑ Number of training loops (increase = better but slower)

MAX_CASES = 100
        ↑ Cases per epoch (increase = better but slower)
          Set to 500 for full training

LR = 1e-4
    ↑ Learning rate (don't change unless you know)

NUM_CLASSES = 4
            ↑ Always 4:
              0 = Background
              1 = Necrotic tumor
              2 = Edema
              3 = Enhancing tumor
```

---

## 📊 Expected Output

After running everything:

```
✅ Training Loss: 1.5 → 0.3-0.5 (decreasing = good!)
✅ Pixel Accuracy: 85-92%
✅ Visualization: MRI | Prediction | Overlay

Files created:
  • unet3d_brats_gnn.pth (trained model)
  • pred_output.nii.gz (prediction)
  • brats_visualization.png (3-panel image)
```

---

## ⚡ Performance Tips

✅ **Faster training**:
- Decrease EPOCHS to 10
- Keep MAX_CASES = 100

✅ **Better results**:
- Increase EPOCHS to 50
- Increase MAX_CASES to 300+
- Keep training running longer

✅ **Memory issues**:
- Colab auto-handles memory
- If crash, restart and re-run from Cell 6

---

## 🚨 Common Errors & Fixes

### ❌ "File not found: brats_data"
**Fix**: Wait for download (Cell 3) to complete fully

### ❌ "CUDA out of memory"
**Fix**: Normal in Colab; it auto-handles, just wait/restart

### ❌ "Auth token expired"
**Fix**: Update Synapse token in Cell 3
- Go synapse.org → Settings → Personal Access Tokens

### ❌ "Colab session died"
**Fix**: Restart from Cell 6 (data is cached)

---

## 📱 Colab Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Run cell | `Ctrl+Enter` |
| New cell below | `Ctrl+M B` |
| Delete cell | `Ctrl+M D` |
| Search | `Ctrl+F` |
| Interrupt | `Ctrl+M I` |
| Restart runtime | Runtime menu → Restart |

---

## 💾 Save Your Work

**Option 1: Save to Google Drive** (Recommended)
```python
# Run Cell 10: Saves to /My Drive/BraTS_Results/
```

**Option 2: Download files**
```
Left sidebar → Files icon → 
  Download unet3d_brats_gnn.pth
  Download pred_output.nii.gz
  Download brats_visualization.png
```

**Option 3: Save notebook**
```
File → Save to GitHub (or Download)
```

---

## 🎬 Example Output

**Training Progress**:
```
Epoch 1/25
[10/100] Loss: 0.954832
[20/100] Loss: 0.823041
...
✅ Epoch Loss: 0.654321

Epoch 2/25
[10/100] Loss: 0.721504
...
```

**Testing Results**:
```
✅ Pixel Accuracy: 89.45%
✅ Prediction saved as pred_output.nii.gz
```

**Metrics**:
```
Class 0 (Background):
   IoU:  0.9234
   Dice: 0.9567

Class 1 (Necrotic):
   IoU:  0.6234
   Dice: 0.7123
...
```

---

## 📚 Understanding the Model

```
Input: MRI scan (1 channel, 100×100×60)
   ↓
Encoder: Conv → Pool → Conv → Pool → Conv → Pool
   ↓
Bottleneck: Conv + GraphAttention (GNN block)
   ↓
Decoder: ConvTranspose → Cat → Conv → ... → ConvTranspose
   ↓
Output: Segmentation mask (4 classes, 100×100×60)
```

**GraphAttention** = Self-attention mechanism that helps the model focus on important tumor features

---

## ✅ Success Checklist

- [ ] Colab GPU enabled
- [ ] All cells run without errors
- [ ] Download shows "✅ Download complete!"
- [ ] Training loss decreases each epoch
- [ ] Test accuracy > 80%
- [ ] Visualization shows clear tumor regions
- [ ] Files saved to Drive/downloaded

---

**Time Estimate**: ~3 hours total (mostly waiting for download + training)

**Next**: Fine-tune, train longer, or export for inference!

