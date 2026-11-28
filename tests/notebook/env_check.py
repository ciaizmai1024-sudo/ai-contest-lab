"""Runs INSIDE the unified notebook image, in CPU mode (no --gpus) and GPU mode (--gpus all).
Prints PASS/FAIL lines and timing; exit code 1 on any failure."""
import sys
import time

fails = []


def check(name, fn):
    try:
        detail = fn()
        print(f"PASS {name} {detail or ''}".rstrip(), flush=True)
    except Exception as e:  # noqa: BLE001
        fails.append(name)
        print(f"FAIL {name}: {type(e).__name__}: {e}", flush=True)


def libs():
    import numpy, pandas, matplotlib, seaborn, sklearn, scipy, PIL, cv2, nltk, openpyxl, docx, nbformat, nbclient, tqdm, pytest  # noqa
    import jupyterhub, jupyterlab  # noqa
    return f"numpy={numpy.__version__} pandas={pandas.__version__} cv2={cv2.__version__} sklearn={sklearn.__version__}"


def nltk_ok():
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    assert word_tokenize("Hello world, this is NLTK.")[0] == "Hello"
    assert len(sent_tokenize("One. Two.")) == 2
    assert "the" in stopwords.words("english")
    assert WordNetLemmatizer().lemmatize("cats") == "cat"
    return "punkt/stopwords/wordnet OK (offline)"


def opencv_ok():
    import cv2, numpy as np
    img = np.zeros((100, 100), np.uint8)
    cv2.rectangle(img, (10, 10), (60, 60), 255, -1)
    cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    assert len(cnts) == 1
    return f"contours={len(cnts)}"


def device_select():
    import torch
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("   当前计算设备：", device, flush=True)
    if torch.cuda.is_available():
        print("   GPU型号：", torch.cuda.get_device_name(0), flush=True)
    return f"device={device} torch={torch.__version__}"


def cnn_train_save_load_predict():
    import os, tempfile, time as t
    import torch
    import torch.nn as nn
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(42)
    n, c = (256, 4) if device.type == "cuda" else (64, 2)
    X = torch.randn(n, 3, 200, 200)
    y = torch.randint(0, c, (n,))
    model = nn.Sequential(
        nn.Conv2d(3, 12, 5, padding=2), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(12, 24, 5, padding=2), nn.ReLU(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Linear(24 * 50 * 50, c)).to(device)
    opt = torch.optim.SGD(model.parameters(), lr=1e-4)
    loss_fn = nn.CrossEntropyLoss()
    bs = 32 if device.type == "cuda" else 16
    t0 = t.time()
    model.train()
    for i in range(0, n, bs):
        xb, yb = X[i:i + bs].to(device), y[i:i + bs].to(device)
        opt.zero_grad()
        loss = loss_fn(model(xb), yb)
        loss.backward()
        opt.step()
    if device.type == "cuda":
        torch.cuda.synchronize()
    dt = t.time() - t0
    assert torch.isfinite(loss).item(), "loss not finite"
    path = os.path.join(tempfile.mkdtemp(), "m.pth")
    torch.save(model.state_dict(), path)
    model2 = nn.Sequential(
        nn.Conv2d(3, 12, 5, padding=2), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(12, 24, 5, padding=2), nn.ReLU(), nn.MaxPool2d(2),
        nn.Flatten(), nn.Linear(24 * 50 * 50, c))
    model2.load_state_dict(torch.load(path, map_location="cpu"))
    model2.eval()
    with torch.no_grad():
        pred = model2(X[:1]).argmax(1).item()
    if device.type == "cuda":
        mem = torch.cuda.max_memory_allocated() // 2**20
        extra = f"gpu_peak_MiB={mem}"
    else:
        extra = ""
    return f"device={device.type} samples={n} epoch_time={dt:.2f}s pred={pred} {extra}"


def cuda_mismatch_guard():
    # Model and tensor must share a device; moving both with .to(device) must not raise.
    import torch
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    m = torch.nn.Linear(4, 2).to(device)
    x = torch.randn(3, 4).to(device)
    assert m(x).device.type == device.type
    return f"device={device}"


if __name__ == "__main__":
    check("libs-import", libs)
    check("nltk-offline", nltk_ok)
    check("opencv", opencv_ok)
    check("torch-device-select", device_select)
    check("torch-same-device", cuda_mismatch_guard)
    check("cnn-train-save-load-predict", cnn_train_save_load_predict)
    print("RESULT", "FAIL" if fails else "PASS", fails, flush=True)
    sys.exit(1 if fails else 0)
