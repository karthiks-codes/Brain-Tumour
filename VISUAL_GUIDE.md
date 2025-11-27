# 📊 Visual Workflow & Architecture Guide

## Complete Pipeline Flowchart

```
START
  ↓
┌─────────────────────────────────────────────────────────────┐
│ SETUP PHASE (5 minutes)                                     │
│ 1. Open Google Colab                                        │
│ 2. Enable GPU (Runtime → Change runtime type)              │
│ 3. Upload BraTS_Colab_Complete.ipynb                       │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 1: INSTALL DEPENDENCIES (3-5 minutes)                  │
│ pip install torch, nibabel, monai, pandas, etc.            │
│ ✅ Check: "successfully installed"                         │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 2: MOUNT GOOGLE DRIVE (1 minute) [OPTIONAL]            │
│ Allows saving to /My Drive/BraTS_Results/                  │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 3: DOWNLOAD BraTS 2023 DATA (30-45 minutes)            │
│ • Login to Synapse                                          │
│ • Download 500+ brain tumor scans                           │
│ • 20-30 GB total                                            │
│ • Stores in: brats_data/ASNR-MICCAI-BraTS2023...          │
│ ✅ Check: "✅ Download complete!"                          │
└─────────────────────────────────────────────────────────────┘
  ↓
  ⏸️  PAUSE: Tea/Coffee break (45 min download time)
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 4: DEFINE MODEL (1 minute)                             │
│ • Initialize 3D U-Net with Graph Attention                 │
│ • 1.2M parameters                                           │
│ • Ready for training                                        │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 5: DEFINE UTILITIES (1 minute)                         │
│ • Normalization function                                    │
│ • Label remapping                                           │
│ • Loss functions (Dice + CE)                                │
│ • Config parameters                                         │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ 🔥 CELL 6: TRAIN MODEL (1.5-2 HOURS) 🔥                     │
│                                                              │
│ FOR each epoch (1-25):                                      │
│   FOR each case (1-100):                                    │
│     1. Load MRI scan (3D volume)                            │
│     2. Load ground truth labels                             │
│     3. Extract patch (100×100×60)                           │
│     4. Normalize (z-score)                                  │
│     5. Fix labels (remap 4→3)                              │
│     6. Forward pass (model(img) → pred)                    │
│     7. Compute loss (Dice + CrossEntropy)                  │
│     8. Backward pass (compute gradients)                   │
│     9. Optimizer step (Adam)                               │
│     10. Save loss to history                               │
│                                                              │
│ Monitor: Loss should decrease ✅                            │
│ Check: GPU usage from Task Manager                         │
│ Result: unet3d_brats_gnn.pth (200 MB)                      │
└─────────────────────────────────────────────────────────────┘
  ↓
  ⏸️  PAUSE: Grab lunch (training takes time)
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 7: TEST MODEL (5 minutes)                              │
│ 1. Load trained model from disk                             │
│ 2. Pick test case: BraTS-GLI-01665-000                      │
│ 3. Load MRI (t1c modality)                                  │
│ 4. Load ground truth labels                                 │
│ 5. Run inference: pred = model(img)                         │
│ 6. Get class predictions: argmax(pred)                      │
│ 7. Compare with ground truth                                │
│ 8. Compute pixel accuracy (85-92%)                          │
│ 9. Save prediction: pred_output.nii.gz                      │
│ ✅ Check: Accuracy > 80%                                   │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 8: VISUALIZE RESULTS (1 minute)                        │
│ Create 3-panel figure:                                       │
│                                                              │
│ ┌──────────┬──────────┬──────────┐                           │
│ │   MRI    │PREDICTION│ OVERLAY  │                           │
│ │ (T1c)    │  MASK    │ MRI+PRED │                           │
│ │ grayscale│  colors  │  blended │                           │
│ └──────────┴──────────┴──────────┘                           │
│                                                              │
│ Color legend:                                                │
│ 🟦 Blue    (0) = Background                                  │
│ 🟥 Red     (1) = Necrotic tumor                              │
│ 🟨 Yellow  (2) = Edema                                       │
│ 🟧 Orange  (3) = Enhancing tumor                             │
│                                                              │
│ Save: brats_visualization.png (500 KB)                      │
│ ✅ Check: Can see tumor regions clearly                    │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 9: COMPUTE METRICS (1 minute) [OPTIONAL]               │
│ For each class:                                              │
│   • IoU (Intersection over Union)                            │
│   • Dice (Sørensen–Dice coefficient)                        │
│   • TP, FP, FN statistics                                   │
│                                                              │
│ Expected:                                                    │
│   Class 0 (BG):   IoU=0.92  Dice=0.96                       │
│   Class 1 (Nec):  IoU=0.62  Dice=0.71                       │
│   Class 2 (Edm):  IoU=0.68  Dice=0.75                       │
│   Class 3 (Enh):  IoU=0.70  Dice=0.78                       │
└─────────────────────────────────────────────────────────────┘
  ↓
┌─────────────────────────────────────────────────────────────┐
│ CELL 10: SAVE TO GOOGLE DRIVE (2 minutes) [OPTIONAL]        │
│ Saves to: /My Drive/BraTS_Results/                          │
│   • unet3d_brats_gnn.pth (trained model)                    │
│   • pred_output.nii.gz (prediction)                         │
│   • brats_visualization.png (visualization)                 │
│ ✅ Check: Files appear in Drive                            │
└─────────────────────────────────────────────────────────────┘
  ↓
✅ SUCCESS!
```

---

## Model Architecture Diagram

```
INPUT: MRI Scan (1, 100, 100, 60)
  ↓
┌────────────────────────────────────────────────┐
│ ENCODER BLOCK 1                                │
│ DoubleConv(1→32) → MaxPool(32)                │
└────────────────────────────────────────────────┘
Skip connection saved: (32, 100, 100, 60)
  ↓
┌────────────────────────────────────────────────┐
│ ENCODER BLOCK 2                                │
│ DoubleConv(32→64) → MaxPool(64)               │
└────────────────────────────────────────────────┘
Skip connection saved: (64, 50, 50, 30)
  ↓
┌────────────────────────────────────────────────┐
│ ENCODER BLOCK 3                                │
│ DoubleConv(64→128) → MaxPool(128)             │
└────────────────────────────────────────────────┘
Skip connection saved: (128, 25, 25, 15)
  ↓
┌────────────────────────────────────────────────┐
│ BOTTLENECK                                     │
│ DoubleConv(128→256)                           │
│ + GraphAttention(256)  ← GNN Block            │
│ Output: (256, 12, 12, 7)                       │
└────────────────────────────────────────────────┘
  ↓
┌────────────────────────────────────────────────┐
│ DECODER BLOCK 3                                │
│ ConvTranspose3d(256→128)  [upsample]          │
│ Concatenate with skip from encoder             │
│ DoubleConv(256→128)  [merged feature]         │
│ Output: (128, 25, 25, 15)                      │
└────────────────────────────────────────────────┘
  ↓
┌────────────────────────────────────────────────┐
│ DECODER BLOCK 2                                │
│ ConvTranspose3d(128→64)  [upsample]           │
│ Concatenate with skip from encoder             │
│ DoubleConv(128→64)  [merged feature]          │
│ Output: (64, 50, 50, 30)                       │
└────────────────────────────────────────────────┘
  ↓
┌────────────────────────────────────────────────┐
│ DECODER BLOCK 1                                │
│ ConvTranspose3d(64→32)  [upsample]            │
│ Concatenate with skip from encoder             │
│ DoubleConv(64→32)  [merged feature]           │
│ Output: (32, 100, 100, 60)                     │
└────────────────────────────────────────────────┘
  ↓
┌────────────────────────────────────────────────┐
│ FINAL LAYER                                    │
│ Conv3d(32→4)  [4 output classes]              │
│ Output: (4, 100, 100, 60)  [logits]           │
└────────────────────────────────────────────────┘
  ↓
PREDICTION: argmax over classes
  ↓
OUTPUT: Segmentation mask (4, 100, 100, 60)
(each voxel labeled 0, 1, 2, or 3)
```

---

## Data Flow During Training

```
For each training step:

┌─────────────────────────────────────────────────┐
│ LOAD BATCH                                      │
│ Input:  NIfTI file (.nii.gz)                    │
│ Output: img (100,100,60), mask (100,100,60)    │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ NORMALIZE                                       │
│ img_norm = (img - mean) / std                   │
│ Computed on non-zero voxels only                │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ FIX LABELS                                      │
│ Remap:  4 → 3                                   │
│ Clip:   All values ∈ [0,3]                      │
│ Result: mask with classes {0,1,2,3}            │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ CONVERT TO TENSORS                              │
│ x = torch(img):    (1, 1, 100, 100, 60)        │
│ y = torch(mask):   (1, 100, 100, 60)           │
│ Move to GPU: .to(device)                        │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ FORWARD PASS                                    │
│ pred = model(x)                                 │
│ Output: (1, 4, 100, 100, 60) [logits]          │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ LOSS COMPUTATION                                │
│ ce_loss = CrossEntropy(pred, y)                │
│ dice_loss = Dice(softmax(pred), onehot(y))    │
│ total_loss = ce_loss + dice_loss               │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ BACKWARD PASS                                   │
│ loss.backward()                                 │
│ Compute ∂loss/∂w for all parameters            │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ OPTIMIZER STEP                                  │
│ optimizer.step()  [Adam]                        │
│ Update: w = w - lr * ∂loss/∂w                  │
│ Clear gradients: optimizer.zero_grad()          │
└─────────────────────────────────────────────────┘
                    ↓
         🔄 REPEAT FOR NEXT CASE
         After 100 cases → 1 epoch
         After 25 epochs → Done!
```

---

## Loss Function Breakdown

```
Total Loss = Cross-Entropy Loss + Dice Loss
           = LE + LD
           = -∑(y·log(p)) + 1 - (2·|X∩Y|)/(|X|+|Y|)

Where:
  LE = Cross-Entropy: Measures class probability
  LD = Dice Loss: Measures region overlap
  
  p  = Predicted probability (0-1)
  y  = Ground truth label (0 or 1)
  X  = Predicted region
  Y  = Ground truth region

Why both losses?
  • CE: Good for training (gradients flow well)
  • Dice: Better for imbalanced classes (tumors rare)
  • Combined: Stable training + good results
```

---

## Expected Loss Curve

```
Loss per epoch:

1.0 |╲
    | ╲
0.8 |  ╲
    |   ╲
0.6 |    ╲____
    |         ╲___
0.4 |            ╲___
    |                ╲___
0.2 |                   ╲___________
    |
0.0 └───────────────────────────────── Epoch
    1  5  10  15  20  25

Expected pattern:
• Epoch 1-5:   Steep decline (1.0 → 0.5)
• Epoch 5-15:  Gradual decline (0.5 → 0.3)
• Epoch 15-25: Plateau (0.3 → 0.25)

If loss increases: Learning rate too high
If loss flat: Need more data or epochs
```

---

## Memory Usage Over Time

```
GPU Memory:

3.5 GB |     ╭────────────────────────╮
       |     │ Training in progress   │
3.0 GB |     │ Each case uses ~2-2.5GB│
       |     │ Temporary spikes when  │
2.5 GB |  ╭──┤ loading new case       │
       |  │  ╰────────────────────────╯
2.0 GB |  │    
       |  │ After each case: Memory released
1.5 GB |  ╰──╮
       |     │ (cleared by torch.cuda.empty_cache)
1.0 GB |     ╰──────────────────────────────────
       |
       └─────────────────────────────────────── Time
       Epoch 1         Epoch 25

RAM (not GPU):

Constant: ~500 MB-1 GB
• BraTS data cached
• Python environment
• Model definition
• Training loop
```

---

## Visualization Output Breakdown

```
MRI IMAGE:
  Shows actual patient brain scan
  Gray colors = intensity levels
  Scale: 0 (black) to 255 (white)
  
  ░░▓▓▓▓▓▓▓▓░░     Dark areas = ventricles
  ░▓▓▓▓▓▓▓▓▓▓░     Bright areas = white matter
  ▓▓▓▓▓▓▓▓▓▓▓▓     Medium areas = gray matter
  ▓▓▓▒▒▒▓▓▓▓▓▓

PREDICTION MASK:
  Model's output for each voxel
  Colors indicate class:
  
  ▓▓▓▓▓▓▓▓▓▓▓▓     Blue (0)     = Background
  ▓▓▓███▓▓▓▓▓▓     Red (1)      = Necrotic tumor
  ▓▓███████▓▓▓     Orange (2)   = Edema
  ▓████████▓▓▓     Yellow (3)   = Enhancing tumor
  
OVERLAY:
  Both combined:
  
  ░░▓▓▓▓▓▓▓▓░░     Grayscale = MRI signal
  ░▓███▓▓▓▓▓░     Colored = Model prediction
  ▓██████▓▓▓▓     Semi-transparent overlay
  ▓███▒▒▒██▓▓
```

---

## Metrics Interpretation

```
IoU (Intersection over Union) - "Jaccard Index"

  IoU = |Predicted ∩ Ground Truth| / |Predicted ∪ Ground Truth|
      = TP / (TP + FP + FN)
      
  Range: 0-1 (higher is better)
  
  Interpretation:
  • 0.9+: Excellent
  • 0.8-0.9: Very good
  • 0.7-0.8: Good
  • 0.6-0.7: Fair
  • <0.6: Needs improvement

Dice (Sørensen–Dice Coefficient)

  Dice = 2·|Predicted ∩ Ground Truth| / (|Predicted| + |Ground Truth|)
       = 2·TP / (2·TP + FP + FN)
       
  Range: 0-1 (higher is better)
  Similar to IoU, but more forgiving
  
  Interpretation:
  • 0.9+: Excellent
  • 0.8-0.9: Very good
  • 0.7-0.8: Good
  • 0.6-0.7: Fair
  • <0.6: Needs improvement
```

---

## Timeline Estimate

```
Time    Activity                          Status
────────────────────────────────────────────────
14:00   Open Colab & upload notebook       ⏳
14:05   Install dependencies               ✅ (5 min)
14:10   Mount Drive (opt)                  ✅ (1 min)
14:15   Start data download                ⏳ (45 min)
        [Browser: watch progress bar]
        [Grab coffee ☕]
15:00   Download complete                  ✅ (45 min)
15:05   Define model & utils              ✅ (2 min)
15:10   Start training (Cell 6)            ⏳ (120 min)
        [Monitor: loss should decrease]
        [Check every 15 min]
        [Grab lunch 🍕]
17:10   Training complete                  ✅ (120 min)
17:15   Test on 1 case                    ✅ (5 min)
17:20   Visualize results                  ✅ (1 min)
17:25   Compute metrics (opt)              ✅ (1 min)
17:30   Save to Drive (opt)                ✅ (2 min)
────────────────────────────────────────────────
        Total time: 2.5-3 hours (mostly waiting)
```

---

## Decision Tree: What to Do if...

```
┌─────────────────────────────────────────────────────┐
│ Training Loss Not Decreasing?                       │
└─────────────────────────────────────────────────────┘
        ↓
    ┌───────────────────────────────────┐
    │ Is it epoch 1-3?                  │
    └───────────────────────────────────┘
    YES ↓ Give it time (loss often jumps)
    NO  ↓
        ┌───────────────────────────────────┐
        │ Is MAX_CASES < 50?                │
        └───────────────────────────────────┘
        YES ↓ Increase MAX_CASES to 100+
        NO  ↓
            ┌───────────────────────────────────┐
            │ Reduce learning rate (LR/2)       │
            │ Increase EPOCHS to 50             │
            │ Check data labels are valid       │
            └───────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│ Out of Memory Error?                                │
└─────────────────────────────────────────────────────┘
        ↓
        ┌───────────────────────────────────┐
        │ Restart kernel: Runtime→Restart   │
        │ Re-run from Cell 6                │
        │ (Memory usually freed after)      │
        └───────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│ Session Disconnected?                               │
└─────────────────────────────────────────────────────┘
        ↓
    ┌───────────────────────────────────┐
    │ Did you save to Drive?            │
    └───────────────────────────────────┘
    YES ↓ Files are safe
    NO  ↓ Re-run training from Cell 6
         (data is still cached)
```

---

This covers everything visually! Refer back to diagrams when needed.

