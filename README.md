# Helmet Detection

A binary image classifier that predicts whether a motorcycle rider is wearing a helmet, built as an end-to-end learning project covering data preprocessing, CNN fundamentals, transfer learning, and model evaluation.

Dataset: [Helmet Detection Dataset (Helmet vs No Helmet)](https://www.kaggle.com/datasets/vishalkirthikk/helmet-detection-dataset-helmet-vs-no-helmet) on Kaggle (1,269 images).

## Results

Two models were trained and compared on an untouched test set (177 images):

| Metric | CNN from scratch | MobileNetV2 (transfer learning) |
|---|---|---|
| Test accuracy | 64.4% | **91.5%** |
| `no_helmet` recall | 92.5% | 90.6% |
| `helmet` recall | 22.5% | **93.0%** |
| `helmet` precision | 66.7% | 86.8% |

The from-scratch CNN overfit quickly on the ~823 available training images and defaulted to predicting the majority class. Switching to a MobileNetV2 backbone pretrained on ImageNet, with only a small classifier head trained on top, closed most of that gap.

## Approach

1. **Data pipeline** — stratified 70/15/15 train/val/test split, built with `tf.data` (decode → resize to 160x160 → normalize → batch → prefetch).
2. **Baseline CNN** — a 4-block convolutional network trained from scratch, with data augmentation and dropout to fight overfitting on a small dataset. Diagnosed via train/val loss curves and a full confusion matrix (not just accuracy, due to class imbalance).
3. **Transfer learning** — a frozen MobileNetV2 backbone (ImageNet weights) with a small trainable classification head, using the correct `[-1, 1]` input preprocessing the backbone expects.
4. **Evaluation** — per-class precision/recall/F1 via `classification_report`, plus a confidence-calibration check: predictions in the 0.35-0.65 probability band were confirmed to have much lower accuracy (45%) than confident predictions (94.6%), so inference reports `uncertain - needs review` in that band instead of forcing a hard label.

## Files

- [`helmet_detection.ipynb`](helmet_detection.ipynb) — the full notebook, meant to be run in Google Colab with a GPU runtime. Downloads the dataset via `kagglehub`, trains both models, and evaluates them.
- [`helmet_detector.keras`](helmet_detector.keras) — the trained MobileNetV2 model, ready to load with `tf.keras.models.load_model(...)` for inference.

## Running it

Open `helmet_detection.ipynb` in [Google Colab](https://colab.research.google.com/), set `Runtime > Change runtime type > GPU`, and run the cells in order. It installs its own dependencies (`kagglehub`) and downloads the dataset automatically.

## Possible next steps

- Fine-tune the top layers of the MobileNetV2 backbone (currently fully frozen) for a further accuracy improvement.
- Move from whole-image classification to real object detection (localizing the head/helmet with a bounding box), which would require a bounding-box-annotated dataset such as [andrewmvd/helmet-detection](https://www.kaggle.com/datasets/andrewmvd/helmet-detection).

## Streamlit interface

A web UI (Beranda · Deteksi · Riwayat Deteksi) that runs the YOLO weights in [`best.pt`](best.pt) locally on CPU.

```bash
python -m venv .venv               # Python 3.12 recommended
.venv\Scripts\activate            # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt   # pulls CPU-only torch from the PyTorch index
streamlit run app.py
```

- **Deteksi → Upload Gambar** — upload a JPG/PNG (max 10 MB), then click *Jalankan Pipeline*. Input size defaults to *Otomatis* (native resolution, capped at 960): upscaling small close-ups to 960 sharply lowers confidence. Any `Without Helmet` box makes the frame a violation.
- **Deteksi → Kamera Perangkat** — real-time detection via `streamlit-webrtc`: click *Mulai Kamera*, frames are analysed continuously in a background thread (~10 analyses/s at imgsz 320 on CPU) and the status panel refreshes every second; *Simpan Frame* stores the current result. Browsers only allow the camera on `localhost` or HTTPS, so opening the app from another device needs HTTPS.
- **Simpan** stores the result in `data/history.db` (images in `data/images/`, git-ignored). **Riwayat Deteksi** shows stats, filters, search, per-record inspection and CSV export.
- **Sample buttons** (*Dengan Helm* / *Tanpa Helm*, *Kasus A/B*) are enabled once you place images at `samples/dengan_helm.jpg` and `samples/tanpa_helm.jpg`.

Code lives in [`app.py`](app.py) (navigation) and [`helm_app/`](helm_app/) (`detector.py` inference + drawing, `storage.py` history, `views/` pages, `styles.py` theme).

### Deploying to Streamlit Community Cloud

1. Push this repo to GitHub (private repos are fine).
2. At [share.streamlit.io](https://share.streamlit.io) choose **Create app → Deploy a public app from GitHub**, pick the repo, branch `main`, main file `app.py`.
3. Under **Advanced settings** set Python to **3.12**.
4. *(Real-time camera only)* paste the keys from [`.streamlit/secrets.toml.example`](.streamlit/secrets.toml.example) into **Secrets**. Without a TURN server the live camera often fails to connect from the cloud; upload mode works regardless.
5. Deploy. The first build takes several minutes (torch + ultralytics).

Deployment files: [`requirements.txt`](requirements.txt) (CPU-only torch, pinned versions), [`packages.txt`](packages.txt) (system libraries OpenCV needs on Linux), [`.streamlit/config.toml`](.streamlit/config.toml) (theme, 10 MB upload limit).

Note: the detection history (`data/`) lives on the server's disk. On Streamlit Cloud it is wiped whenever the app restarts or redeploys, and on a public app every visitor sees the same history.
