# SoraWatermarkCleaner

English | [中文](README-zh.md) 

This project provides an elegant way to remove the sora watermark in the sora2 generated videos. 

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Watermark removed</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>
⭐️: 

1. **For the new watermark with username,  the Yolo weights has been updated, try the new version watermark detect model, it should work better. **

2. **We have uploaded the labelled datasets into huggingface, check this [dataset](https://huggingface.co/datasets/LLinked/sora-watermark-dataset) out. Free free to train your custom detector model or improve our model!**
3. **One-click portable build is available** — [Download here](#3-one-click-portable-version) for Windows users! No installation required.

---

💝 If you find this project helpful, please consider [buying me a coffee](mds/reward.md) to support the development!

## 1. Method

The SoraWatermarkCleaner(we call it `SoraWm` later) is composed of two parsts:

- SoraWaterMarkDetector: We trained a yolov11s version to detect the sora watermark. (Thank you yolo!)

- WaterMarkCleaner offers two backends:
  - **LaMa** for fast, frame-batched removal.
  - **E2FGVI-HQ** for temporally consistent video inpainting with less flicker.

  (This codebase is from https://github.com/Sanster/IOPaint#, thanks for their amazing work!)

Our SoraWm is purely deeplearning driven and yields good results in many generated videos.



## 2. Installation

[FFmpeg](https://ffmpeg.org/) is needed for video processing, please install it first.  We highly recommend using the `uv` to install the environments:

1. installation:

```bash
uv sync
```

> now the envs will be installed at the `.venv`, you can activate the env using:
>
> ```bash
> source .venv/bin/activate
> ```

2. Downloaded the pretrained models:

The trained YOLO weights are stored in `resources/best.pt`. LaMa uses
`resources/big-lama.pt`. Selecting E2FGVI-HQ downloads and SHA-256 verifies
`resources/checkpoint/E2FGVI-HQ-CVPR22.pth` on first use. Model downloads are
automatic.

### NVIDIA RTX 50-series / CUDA

On Windows and Linux, `uv sync` uses the CUDA 12.8 build of PyTorch 2.8 so
Blackwell GPUs such as the RTX 5070 Ti receive native `sm_120` support. Verify a
portable Windows install with:

```powershell
.\python\python.exe -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available(), torch.cuda.get_device_name(0), torch.cuda.get_arch_list())"
```

If installing with standard `pip` instead of `uv`, select the CUDA wheel index
explicitly:

```powershell
python -m pip install --force-reinstall torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cu128
```

The automatic CUDA profile uses FP16 YOLO detection batches of 16, safe FP32
LaMa batches of 8, E2FGVI-HQ BF16 temporal inference, and H.264 NVENC encoding.
These settings can be overridden
before launch with `SORAWM_DETECTION_BATCH_SIZE`, `SORAWM_INPAINT_BATCH_SIZE`,
`SORAWM_NVENC_PRESET`, and `SORAWM_NVENC_CQ`. Set `SORAWM_USE_NVENC=0` to use
software x264, or `SORAWM_CHECK_MODEL_UPDATES=1` to enable the remote detector
update check.

### Temporal-quality mode (E2FGVI-HQ)

Choose **Temporal Quality — E2FGVI-HQ** above the tabs in the Gradio app. This
mode processes ordered frames in overlapping clips with one stable crop around
the watermark, so it uses neighboring frames without loading the whole video
onto the GPU. The RTX 5070 Ti profile defaults to:

- 24-frame clips with 6-frame overlap
- 5-frame neighbor radius and at most 3 reference frames
- 128-pixel stable crop margin
- 4-pixel removal-mask padding and a 1.25-million-pixel padded crop cap
- BF16 with a small FP32 deformable-convolution island
- eager CUDA execution; compilation is off because dynamic crop sizes would
  cause repeated recompilation on Windows

Advanced overrides are available through `SORAWM_E2FGVI_CLIP_LENGTH`,
`SORAWM_E2FGVI_OVERLAP`, `SORAWM_E2FGVI_NEIGHBOR_STRIDE`,
`SORAWM_E2FGVI_MAX_REFS`, `SORAWM_E2FGVI_ROI_MARGIN`,
`SORAWM_E2FGVI_MASK_PADDING`, `SORAWM_E2FGVI_MAX_ROI_PIXELS`,
`SORAWM_E2FGVI_BF16`, and `SORAWM_E2FGVI_COMPILE`. The default quality
profile groups moving corner watermarks into separate bounded crops so a
location jump does not turn into a full-frame GPU workload.

### Batch video processing

Open the **Batch Queue** tab, select all the MP4, MOV, AVI, or MKV files you
want, choose one cleaning mode, and click **Process All Videos** once. The
videos run sequentially so the GPU remains stable, while the selected detector
and cleaner stay loaded for the whole queue. Finished videos are available
individually and as one ZIP archive.

## 3. One-Click Portable Version

For users who prefer a ready-to-use solution without manual installation, we provide a **one-click portable distribution** that includes all dependencies pre-configured.

### Download Links

**Google Drive:**
- [Download from Google Drive](https://drive.google.com/file/d/1ujH28aHaCXGgB146g6kyfz3Qxd-wHR1c/view?usp=share_link)

**Baidu Pan (百度网盘) - For users in China:**
- Link: https://pan.baidu.com/s/1i4exYsPvXv0evnGs5MWcYA?pwd=3jr6
- Extract Code (提取码): `3jr6`

### Features
- ✅ No installation required
- ✅ All dependencies included
- ✅ Pre-configured environment
- ✅ Ready to use out of the box

Simply download, extract, and run!

## 4.  Demo

To have a basic usage, just try the `example.py`:

```python

from pathlib import Path
from sorawm.core import SoraWM
from sorawm.schemas import CleanerType


if __name__ == "__main__":
    input_video_path = Path(
        "resources/dog_vs_sam.mp4"
    )
    output_video_path = Path("outputs/sora_watermark_removed.mp4")
    # Fast default:
    sora_wm = SoraWM(cleaner_type=CleanerType.LAMA)
    # Or temporal quality:
    # sora_wm = SoraWM(cleaner_type=CleanerType.E2FGVI_HQ)
    sora_wm.run(input_video_path, output_video_path)

```

We also provide you with a `streamlit` based interactive web page, try it with:

```bash
streamlit run app.py
```

<img src="resources/app.png" style="zoom: 25%;" />

## 5. WebServer

Here, we provide a **FastAPI-based web server** that can quickly turn this watermark remover into a service.

Simply run:

```
python start_server.py
```

The web server will start on port **5344**.

You can view the FastAPI [documentation](http://localhost:5344/docs) for more details.

There are three routes available:

1. **submit_remove_task**

   > After uploading a video, a task ID will be returned, and the video will begin processing immediately.

<img src="resources/53abf3fd-11a9-4dd7-a348-34920775f8ad.png" alt="image" style="zoom: 25%;" />

2. **get_results**

You can use the task ID obtained above to check the task status.

It will display the percentage of video processing completed.

Once finished, the returned data will include a **download URL**.

3. **download**

You can use the **download URL** from step 2 to retrieve the cleaned video.

## 6. Datasets

We have uploaded the labelled datasets into huggingface, check this out https://huggingface.co/datasets/LLinked/sora-watermark-dataset. Free free to train your custom detector model or improve our model!

## 7. API

Packaged as a Cog and [published to Replicate](https://replicate.com/uglyrobot/sora2-watermark-remover) for simple API based usage.

## 8. License

The main SoraWatermarkCleaner project is Apache-2.0. The optional E2FGVI-HQ
architecture and checkpoint remain subject to the upstream **CC BY-NC 4.0**
license and are therefore non-commercial unless you obtain separate
permission. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).


## 9. Citation

If you use this project, please cite:

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## 10. Acknowledgments

- [IOPaint](https://github.com/Sanster/IOPaint) for the LAMA implementation
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) for the temporal video-inpainting architecture
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) for object detection
