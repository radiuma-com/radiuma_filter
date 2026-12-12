# IBSI 2 – Phase 1: Filter Benchmarking with Radiuma Filter

This notebook demonstrates how to generate filter response maps using [Radiuma Filter](https://github.com/radiuma-com/radiuma_filter) for IBSI 2 Phase 1 benchmarking. It applies the filter configurations defined in Table 6.1 of the IBSI reference manual to digital phantoms.

Phase 1 focuses on the technical validation of image filters through voxel-wise comparison of response maps, without radiomic feature extraction or additional image preprocessing.

## 1. Installation

Python 3.11 or newer is required by `radiuma_filter`.

Install Radiuma Filter from [PyPI](https://pypi.org/project/radiuma-filter/):

```bash
python -m pip install radiuma_filter
```

Install Jupyter and the other packages imported by the notebook:

```bash
python -m pip install notebook SimpleITK dicom2nifti numpy opencv-python nibabel pandas scipy matplotlib PyWavelets
```

Use the same Python environment for installation and the notebook kernel. For reproducibility, record the installed Radiuma Filter version:

```bash
python -m pip show radiuma_filter
```

## 2. Download the IBSI digital phantoms

Download the dataset from the official IBSI GitHub repository:

[IBSI 2 Phase 1 – Digital Phantom Dataset](https://github.com/theibsi/data_sets/tree/master/ibsi_2_digital_phantom)

Extract the dataset if necessary and retain its original directory structure. The notebook uses the NIfTI images of four phantoms. The required files are:

```text
ibsi_2_digital_phantom/
└── nifti/
    ├── checkerboard/image/checkerboard.nii.gz
    ├── impulse/image/impulse.nii.gz
    ├── sphere/image/sphere.nii.gz
    └── pattern_1/image/pattern_1.nii.gz
```

## 3. Configure the dataset path

Open [`phase1.ipynb`](phase1.ipynb) and locate the dataset path in the **Read Data** section:

```python
path = r'ibsi_2_digital_phantom\nifti'
```

Replace it with the path to the downloaded dataset's `nifti` directory. For example:

**Windows:**

```python
path = r'C:\datasets\ibsi_2_digital_phantom\nifti'
```

**Linux/macOS:**

```python
path = '/home/user/datasets/ibsi_2_digital_phantom/nifti'
```

The path must point to the `nifti` directory, not its parent directory or an individual image.

## 4. Run the notebook

Start Jupyter Notebook from the directory containing `phase1.ipynb`:

```bash
jupyter notebook phase1.ipynb
```

Select the Python kernel in which the dependencies were installed and run all cells in order. The final cell calls `run_ibsi_table_6_1()`, which executes the predefined filter configurations and exports the response maps.

Keep the predefined filter parameters unchanged when reproducing the IBSI benchmark.

## 5. Filter configurations

The notebook is configured to generate 36 response maps:

| Filter | IBSI filter IDs | Maps |
| --- | --- | ---: |
| Mean | `1.a.1`–`1.a.4`, `1.b.1` | 5 |
| Laplacian of Gaussian (LoG) | `2.a`–`2.c` | 3 |
| Laws | `3.a.1`–`3.a.3`, `3.b.1`–`3.b.3`, `3.c.1`–`3.c.3` | 9 |
| Gabor | `4.a.1`, `4.a.2`, `4.b.1`, `4.b.2` | 4 |
| Daubechies wavelet (db2) | `5.a.1`, `5.a.2` | 2 |
| Coiflet wavelet (coif1) | `6.a.1`, `6.a.2` | 2 |
| Haar wavelet | `7.a.1`, `7.a.2` | 2 |
| Simoncelli wavelet | `8.a.1`–`8.a.3` | 3 |
| Riesz-transformed LoG | `9.a`, `9.b.1`, `9.b.2` | 3 |
| Riesz-transformed Simoncelli wavelet | `10.a`, `10.b.1`, `10.b.2` | 3 |
| **Total** | | **36** |

## 6. Output files

The generated response maps are automatically saved in the `radiuma/` folder relative to the notebook kernel's current working directory. Each filename follows the pattern `radiuma_<filter_id>.nii.gz`.

```text
radiuma/
├── radiuma_1.a.1.nii.gz
├── radiuma_1.a.2.nii.gz
├── radiuma_1.a.3.nii.gz
├── ...
├── radiuma_10.a.nii.gz
├── radiuma_10.b.1.nii.gz
└── radiuma_10.b.2.nii.gz
```

The notebook converts input and output arrays to 32-bit floating-point precision, checks that each response has the same array shape as its input phantom, and preserves the original image origin, spacing and direction when exporting the compressed NIfTI files.

On successful completion, the notebook prints:

```text
Saved 36 Radiuma Table 6.1 filter maps to radiuma/
```

To change the output directory, modify `_IBSI_OUTPUT_DIR` in the **RunAllFilters** section. Re-running the notebook can overwrite existing files with the same names.

## 7. Validate the response maps

Generating the response maps is not itself proof of IBSI compliance. Compare the generated maps with the official [IBSI 2 reference response maps](https://github.com/theibsi/ibsi_2_reference_data) using their corresponding filter IDs.

The reference repository specifies a voxel-wise tolerance of 1% of the reference map's intensity range. Each voxel's absolute difference should be within that tolerance. Ensure that image dimensions and spatial alignment agree before comparison.

The notebook does not automatically perform this numerical comparison or submit results to IBSI.

For online submission, see the [IBSI upload portal](https://ibsi.radiomics.hevs.ch/) and [upload instructions](https://theibsi.github.io/uploads/). Sign in with GitHub, select IBSI 2 Phase 1, upload the response maps, assign each file its corresponding filter ID, and submit the files.

## References

- [IBSI 2 project overview](https://theibsi.github.io/ibsi2/)
- [IBSI reference manual](https://doi.org/10.48550/arXiv.2006.05470)
- [IBSI 2 digital phantom dataset](https://github.com/theibsi/data_sets/tree/master/ibsi_2_digital_phantom)
- [IBSI 2 reference data](https://github.com/theibsi/ibsi_2_reference_data)
- [Radiuma Filter on GitHub](https://github.com/radiuma-com/radiuma_filter)
