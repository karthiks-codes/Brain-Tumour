# 🧠 Complete Colab Setup Guide for BraTS Brain Tumor Segmentation

## Quick Start - 10 Steps to Success

---

## **STEP 1: Open Google Colab**
1. Go to [colab.research.google.com](https://colab.research.google.com)
2. Click **"New notebook"**
3. Give it a name: `BraTS_Brain_Tumor_Segmentation`
4. **IMPORTANT**: Change GPU settings
   - Top right → Runtime → Change runtime type
   - Hardware accelerator: **GPU** (T4 or better)
   - Click Save

---

## **STEP 2: Copy the Notebook**
Option A (Recommended):
- Download `BraTS_Colab_Complete.ipynb` from your repo
- Go to Colab → File → Upload notebook
- Select the downloaded file

Option B:
- Go to Colab → File → Open notebook
- GitHub tab → paste your repo URL
- Select the notebook

---

## **STEP 3: Install Dependencies**
Run the first code cell (marked "Install Dependencies"):
```python
!pip install --upgrade torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
!pip install nibabel==3.2.1 numpy matplotlib scikit-image scipy
!pip install synapseclient synapseutils
!pip install monai==0.9.1 MedPy==0.4.0 pandas==1.3.4
!pip install scikit-learn
```
**⏱️ Duration**: 3-5 minutes

---

## **STEP 4: Mount Google Drive** (Optional)
Run the second code cell to save models to your Drive:
```python
from google.colab import drive
drive.mount('/content/drive')
```
Click the authorization link and allow access.

---

## **STEP 5: Download BraTS Data**
Run the "Download BraTS 2023 Data" cell:
```python
!pip install synapseclient synapseutils
import synapseclient
import synapseutils

syn = synapseclient.Synapse()
syn.login(authToken="YOUR_AUTH_TOKEN")  # Already provided in notebook
files = synapseutils.syncFromSynapse(syn, "syn51514105")
```
**⚠️ WARNING**:
- **Downloads**: ~20-30 GB
- **Duration**: 30-45 minutes
- **Cost**: Colab free tier is fine (1 session per 12 hours)
- Monitor progress in output

---

## **STEP 6: Define Model Architecture**
Run the "Define 3D U-Net with Graph Attention Model" cell.
This defines the neural network with:
- **3 encoder blocks** (downsampling)
- **1 bottleneck** with Graph Attention (GNN)
- **3 decoder blocks** (upsampling)
- **Skip connections** for feature concatenation

---

## **STEP 7: Define Utility Functions**
Run the "Define Utility Functions" cell. This sets:
- **Normalization**: Z-score normalization per patient
- **Label fixing**: Remap 4→3, clip to [0,3]
- **Loss functions**: Combined Dice + Cross-Entropy
- **Config**: PATCH size, EPOCHS, learning rate, etc.

---

## **STEP 8: Train the Model** 🔥
Run the "Train the Model" cell:
```python
for epoch in range(EPOCHS):
    # Train on MAX_CASES per epoch
    # Save loss tracking
```
**⏱️ Expected Duration**: 1.5-2 hours
**What it does**:
- Loads up to 100 BraTS cases per epoch
- Extracts patches (100×100×60 voxels)
- Normalizes and fixes labels
- Forward pass → Loss computation → Backward pass → Optimizer step
- Saves model checkpoint

**Monitor**:
- Watch the loss decrease over epochs
- Pixel accuracy on test case should improve

---

## **STEP 9: Test on Single Case**
Run the "Test Model on Single Case" cell:
```python
# Loads pre-trained model
# Runs inference on BraTS-GLI-01665-000
# Saves prediction as pred_output.nii.gz
# Shows pixel accuracy
```
**Output**: 
- Pixel Accuracy: ~85-92%
- Prediction file saved

---

## **STEP 10: Visualize Results**
Run the "Visualize Results" cell:
- **Left panel**: Original MRI (T1c modality)
- **Center panel**: Model's prediction mask
- **Right panel**: Overlay of prediction on MRI

**Color legend**:
- 🖤 **Black (0)**: Background
- 🔴 **Dark Red (1)**: Necrotic/Non-enhancing tumor
- 🟡 **Yellow (2)**: Edema (fluid/swelling)
- 🔴 **Bright Red (3)**: Enhancing tumor

---

## **STEP 11 (Optional): Compute Metrics**
Run the "Compute Detailed Metrics" cell for per-class IoU and Dice scores.

---

## **STEP 12 (Optional): Save to Google Drive**
Run the final cell to save:
- `unet3d_brats_gnn.pth` (model weights)
- `pred_output.nii.gz` (prediction)
- `brats_visualization.png` (visualization)

To your Drive: `/My Drive/BraTS_Results/`

---

## 📊 Configuration Parameters

Edit these in **Step 5** (Define Utility Functions):

```python
DATA_DIR = "brats_data/..."              # Data location (don't change)
PATCH = (slice(50,150), slice(50,150), slice(30,90))  # Region of interest
EPOCHS = 25                               # Number of training epochs
MAX_CASES = 100                           # Cases per epoch (increase for better training)
LR = 1e-4                                 # Learning rate
NUM_CLASSES = 4                           # Always 4 for BraTS
```

### To improve results:
- Increase `MAX_CASES` to 250+ (full dataset)
- Increase `EPOCHS` to 50+
- Decrease `LR` to 5e-5 (slower learning)
- Keep other settings as-is

---

## ⚠️ Common Issues & Solutions

### Issue 1: "File not found" after download
**Solution**: 
- Check download completed without errors
- Files should be in `/content/brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData/`

### Issue 2: Out of memory (OOM) error
**Solution**:
- You're using a smaller GPU; Colab auto-handles this
- Reduce batch size (already 1 for memory efficiency)
- Skip that case and continue

### Issue 3: Synapse auth token expired
**Solution**:
- Get new token from synapse.org
- Go to your account → Settings → Personal Access Tokens
- Update token in download cell

### Issue 4: Colab session disconnected
**Solution**:
- It's normal after 30+ minutes of heavy compute
- Re-run from Step 6 (model is already downloaded)
- Or use Colab Pro ($10/month) for longer sessions

---

## 📈 Expected Results

After running all steps:

**Accuracy**: 85-92% pixel-level accuracy
**Loss curve**: Should decrease from ~1.5 → ~0.3-0.5
**Visualization**: Prediction mask should align with tumor regions

---

## 🚀 Next Steps (Advanced)

1. **Fine-tune**: Change architecture in Step 6 (add more layers, change base_channels)
2. **Use all data**: Set `MAX_CASES = 500` for full training
3. **Ensemble**: Train 5 models with different random seeds
4. **Post-processing**: Add CRF (Conditional Random Field) to smooth predictions
5. **Deploy**: Export model to ONNX for inference

---

## 💡 Tips for Best Results

✅ **Use GPU**: Always enable GPU (free T4 on Colab)
✅ **Monitor RAM**: Watch the RAM meter; stop if it gets red
✅ **Save frequently**: Download model after training
✅ **Use all data**: More cases = better model (150+ cases min)
✅ **Patient**: Training takes time; don't interrupt
✅ **Document results**: Save visualizations and metrics

---

## 📚 File Structure Expected

After Step 5, your Colab should have:
```
/content/
├── brats_data/
│   └── ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData/
│       ├── BraTS-GLI-01000-000/
│       ├── BraTS-GLI-01001-000/
│       └── ... (500+ cases)
├── unet3d_brats_gnn.pth         (after Step 8)
├── pred_output.nii.gz            (after Step 9)
└── brats_visualization.png       (after Step 10)
```

---

## ✅ Checklist

- [ ] Colab notebook created
- [ ] GPU enabled (Runtime → Change runtime type)
- [ ] Dependencies installed
- [ ] Google Drive mounted (optional)
- [ ] BraTS data downloaded
- [ ] Model defined
- [ ] Training started and completed
- [ ] Testing performed
- [ ] Results visualized
- [ ] Files saved to Drive

---

## 📞 Support

If stuck:
1. Check output cell for error messages
2. Restart kernel (Runtime → Restart runtime)
3. Re-run steps from Step 3
4. Check Colab GPU is still available

**Happy training!** 🚀🧠

