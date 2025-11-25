# import nibabel as nib
# import numpy as np
# import matplotlib.pyplot as plt

# # Load MRI and prediction
# mri = nib.load(
#     r"brats_data\ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData\BraTS-GLI-01665-000\BraTS-GLI-01665-000-t1c.nii.gz"
# )
# pred = nib.load("pred_output.nii.gz")

# mri_data = mri.get_fdata()
# pred_data = pred.get_fdata()

# print("MRI shape:", mri_data.shape)
# print("Prediction shape:", pred_data.shape)

# # ✅ Use slice from prediction depth (not MRI)
# slice_idx = pred_data.shape[2] // 2

# # ✅ Crop the same region used for training
# mri_crop = mri_data[50:150, 50:150, 30:90]

# mri_slice  = mri_crop[:, :, slice_idx]
# pred_slice = pred_data[:, :, slice_idx]

# plt.figure(figsize=(15, 5))

# # MRI
# plt.subplot(1, 3, 1)
# plt.imshow(mri_slice, cmap="gray")
# plt.title("MRI")

# # Mask
# plt.subplot(1, 3, 2)
# plt.imshow(pred_slice, cmap="jet")
# plt.title("Prediction Mask")

# # Overlay
# plt.subplot(1, 3, 3)
# plt.imshow(mri_slice, cmap="gray")
# plt.imshow(pred_slice, cmap="jet", alpha=0.4)
# plt.title("Overlay")

# plt.show()
import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt

# Must match training / test
CASE = "BraTS-GLI-01665-000"
DATA_DIR = "brats_data/ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
PATCH = (slice(50, 150), slice(50, 150), slice(30, 90))

# ------- LOAD MRI + PRED ----------
mri_full = nib.load(
    f"{DATA_DIR}/{CASE}/{CASE}-t1c.nii.gz"
).get_fdata()

pred = nib.load("pred_output.nii.gz").get_fdata().astype(np.int32)

print("MRI full shape:", mri_full.shape)
print("Prediction shape:", pred.shape)

# crop MRI to patch
d_slice, h_slice, w_slice = PATCH
mri = mri_full[d_slice, h_slice, w_slice]

# make sure depth matches
D_pred = pred.shape[0]
mri = mri[:D_pred, :pred.shape[1], :pred.shape[2]]

# choose middle slice along depth
slice_idx = D_pred // 2
mri_slice = mri[slice_idx]          # (H,W)
pred_slice = pred[slice_idx]        # (H,W)

plt.figure(figsize=(15, 5))

# MRI
plt.subplot(1, 3, 1)
plt.imshow(mri_slice, cmap="gray")
plt.title("MRI")
plt.axis("off")

# Prediction mask
plt.subplot(1, 3, 2)
plt.imshow(pred_slice, cmap="jet", vmin=0, vmax=3)
plt.title("Prediction Mask")
plt.colorbar(fraction=0.046, pad=0.04)
plt.axis("off")

# Overlay
plt.subplot(1, 3, 3)
plt.imshow(mri_slice, cmap="gray")
plt.imshow(pred_slice, cmap="jet", alpha=0.4, vmin=0, vmax=3)
plt.title("Overlay")
plt.axis("off")

plt.tight_layout()
plt.show()
