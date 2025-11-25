import os
import torch
import nibabel as nib
import numpy as np
import torch.nn.functional as F
from model_3d_unet_gnn import UNet3D_GNN

# ---------------- CONFIG ----------------
DATA_DIR = "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
PATCH = (slice(50, 150), slice(50, 150), slice(30, 90))
EPOCHS = 25
MAX_CASES = 100
LR = 1e-4
NUM_CLASSES = 4   # final labels = {0,1,2,3}

# ---------------- DEVICE ----------------
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("✅ Using device:", device)

# ---------------- DATA ----------------
cases = [d for d in os.listdir(DATA_DIR) if d.startswith("BraTS")]
cases.sort()
print("✅ Total cases found:", len(cases))


# ---------------- UTILS ----------------
def normalize(img: np.ndarray) -> np.ndarray:
    img = img.astype(np.float32)
    mask = img > 0
    if mask.sum() > 0:
        m = img[mask].mean()
        s = img[mask].std()
        img[mask] = (img[mask] - m) / (s + 1e-8)
    return img


def fix_labels(mask: np.ndarray) -> np.ndarray:
    """
    BraTS GT labels: 0, 1, 2, 4
    We remap 4 -> 3 and clamp everything to [0,3].
    """
    mask = mask.astype(np.int64)

    # remap 4 -> 3
    mask[mask == 4] = 3

    # HARD CLAMP: anything weird (255, -1, 99, etc) forced into [0,3]
    mask = np.clip(mask, 0, NUM_CLASSES - 1)

    return mask


def dice_loss(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    """
    pred:   (B, C, D, H, W)
    target: (B, D, H, W) with values in [0, C-1]
    """
    smooth = 1e-5
    num_classes = pred.shape[1]

    pred_prob = torch.softmax(pred, dim=1)
    target_onehot = F.one_hot(target, num_classes=num_classes)  # (B,D,H,W,C)
    target_onehot = target_onehot.permute(0, 4, 1, 2, 3).float()  # (B,C,D,H,W)

    intersection = (pred_prob * target_onehot).sum(dim=(2, 3, 4))
    union = pred_prob.sum(dim=(2, 3, 4)) + target_onehot.sum(dim=(2, 3, 4))

    dice = (2.0 * intersection + smooth) / (union + smooth)
    return 1 - dice.mean()


def combined_loss(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    ce = F.cross_entropy(pred, target)   # labels already clamped to [0, C-1]
    d = dice_loss(pred, target)
    return ce + d


# ---------------- MODEL ----------------
model = UNet3D_GNN(in_channels=1, base_channels=32, out_channels=NUM_CLASSES).to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=LR)

print("✅ Model ready")


# ---------------- TRAIN LOOP ----------------
for epoch in range(EPOCHS):
    print(f"\n===== Epoch {epoch + 1}/{EPOCHS} =====")
    model.train()
    epoch_loss = 0.0

    np.random.shuffle(cases)
    epoch_cases = cases[:MAX_CASES]

    for name in epoch_cases:
        print("Training:", name)

        t1c_path = os.path.join(DATA_DIR, name, f"{name}-t1c.nii.gz")
        seg_path = os.path.join(DATA_DIR, name, f"{name}-seg.nii.gz")

        img_nii = nib.load(t1c_path)
        seg_nii = nib.load(seg_path)

        img = img_nii.get_fdata()
        mask = seg_nii.get_fdata()

        d, h, w = PATCH
        img = img[d, h, w]
        mask = mask[d, h, w]

        img = normalize(img)
        mask = fix_labels(mask)

        # DEBUG: print unique labels first epoch & few first cases
        if epoch == 0:
            uniques = np.unique(mask)
            print(f"   🔍 Unique labels in {name}: {uniques}")

        x = torch.from_numpy(img).float().unsqueeze(0).unsqueeze(0).to(device)  # (1,1,D,H,W)
        y = torch.from_numpy(mask).long().unsqueeze(0).to(device)              # (1,D,H,W)

        optimizer.zero_grad()
        pred = model(x)  # (1,C,D',H',W')

        _, _, Dp, Hp, Wp = pred.shape
        y_crop = y[:, :Dp, :Hp, :Wp]

        # Extra safety check BEFORE loss
        if torch.any(y_crop < 0) or torch.any(y_crop >= NUM_CLASSES):
            print("⚠️ BAD LABELS DETECTED, skipping:", name)
            print("   min:", int(y_crop.min().item()), "max:", int(y_crop.max().item()))
            continue

        loss = combined_loss(pred, y_crop)
        loss.backward()
        optimizer.step()

        epoch_loss += loss.item()

    avg_loss = epoch_loss / max(1, len(epoch_cases))
    print(f"✅ Epoch Loss: {avg_loss:.6f}")

# ---------------- SAVE ----------------
torch.save(model.state_dict(), "unet3d_brats_gnn.pth")
print("✅ Model saved as unet3d_brats_gnn.pth")
