# This file will be converted to a Colab notebook
# Copy the content below into a Colab notebook cell by cell

# ============================================================================
# CELL 1: Install Dependencies
# ============================================================================
"""
!pip install --upgrade torch torchvision torchaudio
!pip install nibabel==3.2.1 numpy==1.20.3 matplotlib scikit-image scipy
!pip install synapseclient synapseutils
!pip install monai==0.9.1 MedPy==0.4.0 pandas==1.3.4
"""

# ============================================================================
# CELL 2: Mount Google Drive (Optional - for saving models)
# ============================================================================
"""
from google.colab import drive
drive.mount('/content/drive')
print("✅ Google Drive mounted at /content/drive")
"""

# ============================================================================
# CELL 3: Download BraTS Data from Synapse
# ============================================================================
"""
import os
import synapseclient
import synapseutils

# Login to Synapse
syn = synapseclient.Synapse()
syn.login(authToken="eyJ0eXAiOiJKV1QiLCJraWQiOiJXN05OOldMSlQ6SjVSSzpMN1RMOlQ3TDc6M1ZYNjpKRU9VOjY0NFI6VTNJWDo1S1oyOjdaQ0s6RlBUSCIsImFsZyI6IlJTMjU2In0.eyJhY2Nlc3MiOnsic2NvcGUiOlsidmlldyIsImRvd25sb2FkIiwibW9kaWZ5Il0sIm9pZGNfY2xhaW1zIjp7fX0sInRva2VuX3R5cGUiOiJQRVJTT05BTF9BQ0NFU1NfVE9LRU4iLCJpc3MiOiJodHRwczovL3JlcG8tcHJvZC5wcm9kLnNhZ2ViYXNlLm9yZy9hdXRoL3YxIiwiYXVkIjoiMCIsIm5iZiI6MTc2MzgyODE3NSwiaWF0IjoxNzYzODI4MTc1LCJqdGkiOiIyODkzOSIsInN1YiI6IjM1NjUyOTgifQ.RwkkPXubZzQu2Di24KTpkx4byh89X3BdZoFZJ5JcXqaaLmrrFlfTyZFBFwmSzPDjdmwNNFnWIKexMpvyxrVhbZpAiz7-3mgh3xXLSUA8arynRav77Tlj6N6ivFG2mz8K3FmDowwQrbpb-eUVttkXR4P4DnUdoV-7enoPQ3AmA7zQ2LVzTO6iaxyiwUgTkcXb6A3z-XO2i1DBseQlqfpRqUDvMclbFwyei-6idgGnWa72i6aRxXdIqlpoNemiCCtzWGT5bsz4JXCWrxG4Y67SqtoS6J6uNgvfH26VvpEF5pylXlE-mfI-nL305L0TZraMTsCGXx4QopDmG6pDV3c61Q")

print("⏳ Downloading BraTS2023 data from Synapse... This may take 30+ minutes")
files = synapseutils.syncFromSynapse(syn, "syn51514105")

print("✅ Download complete!")
print("Data saved to: brats_data/")
"""

# ============================================================================
# CELL 4: Define Model Architecture (UNet3D_GNN)
# ============================================================================
"""
import torch
import torch.nn as nn
import torch.nn.functional as F

def crop_tensor(enc, target):
    _, _, d_t, h_t, w_t = target.shape
    d_e, h_e, w_e = enc.shape[2:]
    d1 = (d_e - d_t) // 2
    h1 = (h_e - h_t) // 2
    w1 = (w_e - w_t) // 2
    return enc[:, :, d1:d1 + d_t, h1:h1 + h_t, w1:w1 + w_t]

class DoubleConv(nn.Module):
    def __init__(self, in_c, out_c):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv3d(in_c, out_c, 3, padding=1),
            nn.BatchNorm3d(out_c),
            nn.ReLU(inplace=True),
            nn.Conv3d(out_c, out_c, 3, padding=1),
            nn.BatchNorm3d(out_c),
            nn.ReLU(inplace=True),
        )

    def forward(self, x):
        return self.conv(x)

class GraphBlock(nn.Module):
    def __init__(self, channels, reduction=4):
        super().__init__()
        hidden = max(channels // reduction, 8)
        self.q = nn.Conv1d(channels, hidden, 1)
        self.k = nn.Conv1d(channels, hidden, 1)
        self.v = nn.Conv1d(channels, channels, 1)
        self.gamma = nn.Parameter(torch.zeros(1))

    def forward(self, x):
        b, c, d, h, w = x.shape
        n = d * h * w
        x_flat = x.view(b, c, n)
        q = self.q(x_flat)
        k = self.k(x_flat)
        v = self.v(x_flat)
        attn = torch.softmax(torch.bmm(k.transpose(1, 2), q) / (q.shape[1] ** 0.5), dim=1)
        out = torch.bmm(v, attn)
        out = out.view(b, c, d, h, w)
        return x + self.gamma * out

class UNet3D_GNN(nn.Module):
    def __init__(self, in_channels=1, base_channels=32, out_channels=4):
        super().__init__()
        
        # Encoder
        self.enc1 = DoubleConv(in_channels, base_channels)
        self.pool1 = nn.MaxPool3d(2)
        
        self.enc2 = DoubleConv(base_channels, base_channels * 2)
        self.pool2 = nn.MaxPool3d(2)
        
        self.enc3 = DoubleConv(base_channels * 2, base_channels * 4)
        self.pool3 = nn.MaxPool3d(2)
        
        # Bottleneck with Graph attention
        self.bottleneck = DoubleConv(base_channels * 4, base_channels * 8)
        self.graph_attn = GraphBlock(base_channels * 8)
        
        # Decoder
        self.upconv3 = nn.ConvTranspose3d(base_channels * 8, base_channels * 4, 2, stride=2)
        self.dec3 = DoubleConv(base_channels * 8, base_channels * 4)
        
        self.upconv2 = nn.ConvTranspose3d(base_channels * 4, base_channels * 2, 2, stride=2)
        self.dec2 = DoubleConv(base_channels * 4, base_channels * 2)
        
        self.upconv1 = nn.ConvTranspose3d(base_channels * 2, base_channels, 2, stride=2)
        self.dec1 = DoubleConv(base_channels * 2, base_channels)
        
        self.final = nn.Conv3d(base_channels, out_channels, 1)

    def forward(self, x):
        # Encoder
        e1 = self.enc1(x)
        p1 = self.pool1(e1)
        
        e2 = self.enc2(p1)
        p2 = self.pool2(e2)
        
        e3 = self.enc3(p2)
        p3 = self.pool3(e3)
        
        # Bottleneck
        b = self.bottleneck(p3)
        b = self.graph_attn(b)
        
        # Decoder
        up3 = self.upconv3(b)
        e3_crop = crop_tensor(e3, up3)
        d3 = torch.cat([up3, e3_crop], dim=1)
        d3 = self.dec3(d3)
        
        up2 = self.upconv2(d3)
        e2_crop = crop_tensor(e2, up2)
        d2 = torch.cat([up2, e2_crop], dim=1)
        d2 = self.dec2(d2)
        
        up1 = self.upconv1(d2)
        e1_crop = crop_tensor(e1, up1)
        d1 = torch.cat([up1, e1_crop], dim=1)
        d1 = self.dec1(d1)
        
        out = self.final(d1)
        return out

print("✅ Model architecture defined")
"""

# ============================================================================
# CELL 5: Define Utility Functions
# ============================================================================
"""
import os
import torch
import nibabel as nib
import numpy as np
import torch.nn.functional as F

# Configuration
DATA_DIR = "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
PATCH = (slice(50, 150), slice(50, 150), slice(30, 90))
EPOCHS = 25
MAX_CASES = 100
LR = 1e-4
NUM_CLASSES = 4

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"✅ Using device: {device}")

def normalize(img: np.ndarray) -> np.ndarray:
    '''Normalize image using mean and std of non-zero voxels'''
    img = img.astype(np.float32)
    mask = img > 0
    if mask.sum() > 0:
        m = img[mask].mean()
        s = img[mask].std()
        img[mask] = (img[mask] - m) / (s + 1e-8)
    return img

def fix_labels(mask: np.ndarray) -> np.ndarray:
    '''Remap labels: 4->3, clip to [0,3]'''
    mask = mask.astype(np.int64)
    mask[mask == 4] = 3
    mask = np.clip(mask, 0, NUM_CLASSES - 1)
    return mask

def dice_loss(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    '''Compute Dice loss'''
    smooth = 1e-5
    num_classes = pred.shape[1]
    pred_prob = torch.softmax(pred, dim=1)
    target_onehot = F.one_hot(target, num_classes=num_classes)
    target_onehot = target_onehot.permute(0, 4, 1, 2, 3).float()
    intersection = (pred_prob * target_onehot).sum(dim=(2, 3, 4))
    union = pred_prob.sum(dim=(2, 3, 4)) + target_onehot.sum(dim=(2, 3, 4))
    dice = (2.0 * intersection + smooth) / (union + smooth)
    return 1 - dice.mean()

def combined_loss(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    '''Combine CrossEntropy and Dice loss'''
    ce = F.cross_entropy(pred, target)
    d = dice_loss(pred, target)
    return ce + d

print("✅ Utility functions defined")
"""

# ============================================================================
# CELL 6: Initialize and Train Model
# ============================================================================
"""
# Create model
model = UNet3D_GNN(in_channels=1, base_channels=32, out_channels=NUM_CLASSES).to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=LR)
print("✅ Model initialized")

# Get list of cases
cases = [d for d in os.listdir(DATA_DIR) if d.startswith("BraTS")]
cases.sort()
print(f"✅ Total cases found: {len(cases)}")

# Training loop
for epoch in range(EPOCHS):
    print(f"\\n===== Epoch {epoch + 1}/{EPOCHS} =====")
    model.train()
    epoch_loss = 0.0
    
    np.random.seed(epoch)
    np.random.shuffle(cases)
    epoch_cases = cases[:MAX_CASES]
    
    for idx, name in enumerate(epoch_cases):
        try:
            t1c_path = os.path.join(DATA_DIR, name, f"{name}-t1c.nii.gz")
            seg_path = os.path.join(DATA_DIR, name, f"{name}-seg.nii.gz")
            
            img_nii = nib.load(t1c_path)
            seg_nii = nib.load(seg_path)
            
            img = img_nii.get_fdata()
            mask = seg_nii.get_fdata()
            
            # Crop to patch
            d, h, w = PATCH
            img = img[d, h, w]
            mask = mask[d, h, w]
            
            # Normalize and fix labels
            img = normalize(img)
            mask = fix_labels(mask)
            
            # Print unique labels (first epoch)
            if epoch == 0 and idx < 3:
                uniques = np.unique(mask)
                print(f"   🔍 {name}: labels {uniques}")
            
            # Convert to tensors
            x = torch.from_numpy(img).float().unsqueeze(0).unsqueeze(0).to(device)
            y = torch.from_numpy(mask).long().unsqueeze(0).to(device)
            
            # Forward pass
            optimizer.zero_grad()
            pred = model(x)
            
            # Crop GT to match pred
            _, _, Dp, Hp, Wp = pred.shape
            y_crop = y[:, :Dp, :Hp, :Wp]
            
            # Safety check
            if torch.any(y_crop < 0) or torch.any(y_crop >= NUM_CLASSES):
                print(f"⚠️  Bad labels in {name}, skipping")
                continue
            
            loss = combined_loss(pred, y_crop)
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item()
            
            if (idx + 1) % 10 == 0:
                print(f"   [{idx + 1}/{len(epoch_cases)}] Loss: {loss.item():.6f}")
        
        except Exception as e:
            print(f"⚠️  Error processing {name}: {e}")
            continue
    
    avg_loss = epoch_loss / max(1, len(epoch_cases))
    print(f"✅ Epoch {epoch + 1} Loss: {avg_loss:.6f}")

# Save model
torch.save(model.state_dict(), "unet3d_brats_gnn.pth")
print("\\n✅ Model saved as unet3d_brats_gnn.pth")
"""

# ============================================================================
# CELL 7: Test Model on Single Case
# ============================================================================
"""
# Load trained model
model = UNet3D_GNN(in_channels=1, base_channels=32, out_channels=4).to(device)
model.load_state_dict(torch.load("unet3d_brats_gnn.pth", map_location=device))
model.eval()

print("✅ Model loaded for testing")

# Pick a test case
CASE = "BraTS-GLI-01665-000"
t1c_path = os.path.join(DATA_DIR, CASE, f"{CASE}-t1c.nii.gz")
seg_path = os.path.join(DATA_DIR, CASE, f"{CASE}-seg.nii.gz")

print(f"🧠 Testing on case: {CASE}")

# Load data
img = nib.load(t1c_path).get_fdata()
mask = nib.load(seg_path).get_fdata()

# Crop to patch
d, h, w = PATCH
img = img[d, h, w]
mask = mask[d, h, w]
mask = fix_labels(mask)

# Convert to tensor
x = torch.tensor(img, dtype=torch.float32).unsqueeze(0).unsqueeze(0).to(device)
y = torch.tensor(mask, dtype=torch.long).unsqueeze(0).to(device)

# Run inference
print("⏳ Running prediction...")
with torch.no_grad():
    pred = model(x)

pred_labels = torch.argmax(pred, dim=1)

# Crop GT to match pred
_, Dp, Hp, Wp = pred_labels.shape
y = y[:, :Dp, :Hp, :Wp]

# Calculate accuracy
acc = (pred_labels == y).float().mean()
print(f"✅ Pixel Accuracy: {acc.item() * 100:.2f}%")

# Save prediction
out_np = pred_labels.cpu().numpy()[0].astype(np.uint8)
nib.save(nib.Nifti1Image(out_np, affine=np.eye(4)), "pred_output.nii.gz")
print("✅ Prediction saved as pred_output.nii.gz")
"""

# ============================================================================
# CELL 8: Visualize Results
# ============================================================================
"""
import matplotlib.pyplot as plt

# Load MRI and prediction
mri_full = nib.load(
    os.path.join(DATA_DIR, CASE, f"{CASE}-t1c.nii.gz")
).get_fdata()

pred = nib.load("pred_output.nii.gz").get_fdata().astype(np.int32)

print("MRI shape:", mri_full.shape)
print("Prediction shape:", pred.shape)

# Crop MRI to patch
d_slice, h_slice, w_slice = PATCH
mri = mri_full[d_slice, h_slice, w_slice]

# Align dimensions
D_pred = pred.shape[0]
mri = mri[:D_pred, :pred.shape[1], :pred.shape[2]]

# Get middle slice
slice_idx = D_pred // 2
mri_slice = mri[slice_idx]
pred_slice = pred[slice_idx]

# Create visualization
fig = plt.figure(figsize=(15, 5))

# MRI
ax1 = plt.subplot(1, 3, 1)
ax1.imshow(mri_slice, cmap="gray")
ax1.set_title("MRI (T1c)", fontsize=14, fontweight='bold')
ax1.axis("off")

# Prediction mask
ax2 = plt.subplot(1, 3, 2)
im2 = ax2.imshow(pred_slice, cmap="jet", vmin=0, vmax=3)
ax2.set_title("Prediction Mask", fontsize=14, fontweight='bold')
plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04, label="Class")
ax2.axis("off")

# Overlay
ax3 = plt.subplot(1, 3, 3)
ax3.imshow(mri_slice, cmap="gray")
ax3.imshow(pred_slice, cmap="jet", alpha=0.4, vmin=0, vmax=3)
ax3.set_title("Overlay", fontsize=14, fontweight='bold')
ax3.axis("off")

plt.tight_layout()
plt.savefig('brats_visualization.png', dpi=100, bbox_inches='tight')
plt.show()

print("✅ Visualization saved as brats_visualization.png")
print("\\nLegend:")
print("  0 = Background")
print("  1 = Necrotic/Non-enhancing tumor")
print("  2 = Edema")
print("  3 = Enhancing tumor")
"""

# ============================================================================
# CELL 9: Additional Metrics and Analysis
# ============================================================================
"""
from sklearn.metrics import jaccard_score, dice

# Get predictions and ground truth
pred_labels = torch.argmax(pred, dim=1).cpu().numpy()[0].flatten()
gt_labels = y.cpu().numpy()[0].flatten()

# Calculate IoU for each class
print("\\n📊 Per-Class Metrics:")
print("=" * 50)
for class_id in range(NUM_CLASSES):
    pred_class = (pred_labels == class_id).astype(int)
    gt_class = (gt_labels == class_id).astype(int)
    
    if gt_class.sum() == 0:
        print(f"Class {class_id}: No ground truth samples")
        continue
    
    iou = jaccard_score(gt_class, pred_class, zero_division=0)
    dice_score = dice(gt_class, pred_class, zero_division=0)
    
    print(f"Class {class_id}:")
    print(f"  IoU:  {iou:.4f}")
    print(f"  Dice: {dice_score:.4f}")

print("\\n✅ Analysis complete!")
"""
