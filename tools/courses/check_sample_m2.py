"""Validate the bundled student-group Module-2 sample after actual clean-kernel execution.
Run inside the notebook image. This script validates saved assets/output evidence; it does not invent
training metrics and explicitly labels the generated data synthetic.
"""
import datetime
import hashlib
import json
import os
import sys

import nbformat
import torch
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REL = os.path.join(ROOT, "curriculum", "releases", "sample-student-m2-v1")
TEA = os.path.join(ROOT, "teacher_resources", "sample-student-m2-v1")


class WeatherCNN(torch.nn.Module):
    def __init__(self, num_classes=4):
        super().__init__()
        self.conv1 = torch.nn.Conv2d(3, 12, kernel_size=5, padding=2)
        self.pool = torch.nn.MaxPool2d(2)
        self.conv2 = torch.nn.Conv2d(12, 24, kernel_size=5, padding=2)
        self.fc = torch.nn.Linear(24*50*50, num_classes)
    def forward(self, x):
        x = self.pool(torch.relu(self.conv1(x)))
        x = self.pool(torch.relu(self.conv2(x)))
        return self.fc(x.reshape(x.size(0), -1))


def main():
    checks = []
    classes = sorted(d for d in os.listdir(os.path.join(REL, "dataset"))
                     if os.path.isdir(os.path.join(REL, "dataset", d)))
    checks.append(("4 synthetic class folders", classes == ["cloudy", "rain", "shine", "sunrise"], classes))
    image_counts = {split: sum(1 for c in classes for f in os.listdir(os.path.join(REL, split, c))
                               if f.lower().endswith((".png", ".jpg", ".jpeg")))
                    for split in ("dataset", "test_images")}
    checks.append(("non-empty train/test synthetic image sets", image_counts["dataset"] >= 16 and image_counts["test_images"] >= 8, image_counts))
    for split in ("dataset", "test_images"):
        for cls in classes:
            for name in os.listdir(os.path.join(REL, split, cls)):
                if name.lower().endswith((".png", ".jpg", ".jpeg")):
                    with Image.open(os.path.join(REL, split, cls, name)) as im:
                        im.verify()
    checks.append(("all synthetic images decode", True, "PIL verify passed"))

    nb = nbformat.read(os.path.join(REL, "classification.ipynb"), as_version=4)
    errors, streams = [], []
    for i, cell in enumerate(nb.cells):
        for out in cell.get("outputs", []):
            if out.output_type == "error":
                errors.append((i, out.ename, out.evalue))
            elif out.output_type == "stream":
                streams.append("".join(out.get("text", [])))
    text = "\n".join(streams)
    executed = not errors and "device: cuda" in text and "GPU: NVIDIA GeForce RTX 3080" in text \
        and "conv2/pool: (1, 24, 50, 50)" in text and "synthetic validation accuracy:" in text \
        and "independent synthetic images: 8" in text and "reloaded:" in text
    checks.append(("executed notebook shows real CUDA training, validation, 8-image test, reload", executed,
                   "no cell errors" if not errors else errors))

    a = torch.load(os.path.join(REL, "models", "test_weather.pth"), map_location="cpu", weights_only=True)
    b = torch.load(os.path.join(REL, "models", "weather.pth"), map_location="cpu", weights_only=True)
    model = WeatherCNN(4)
    model.load_state_dict(a)
    finite = all(bool(torch.isfinite(v).all()) for v in a.values())
    same = a.keys() == b.keys() and all(torch.equal(a[k], b[k]) for k in a)
    checks.append(("trusted state_dict loads into architecture; values finite", finite and len(a) > 0, {"tensors": len(a)}))
    checks.append(("test_weather.pth and weather.pth carry equivalent state_dict", same, "tensor-by-tensor equality"))
    teacher_nb = nbformat.read(os.path.join(TEA, "classification_teacher.ipynb"), as_version=4)
    teacher_meta = teacher_nb.metadata.get("ai_contest", {}).get("version") == "teacher"
    teacher_data = os.path.isdir(os.path.join(TEA, "dataset")) and os.path.isdir(os.path.join(TEA, "test_images"))
    teacher_weights = all(os.path.isfile(os.path.join(TEA, "models", f)) for f in ("test_weather.pth", "weather.pth"))
    checks.append(("teacher notebook and isolated data/weights exist", teacher_meta and teacher_data and teacher_weights,
                   os.path.basename(os.path.join(TEA,"classification_teacher.ipynb"))))
    cpu_log = os.path.join(ROOT, "reports", "v03", "sample-m2-teacher-cpu.log")
    cpu_text = open(cpu_log, encoding="utf-8").read() if os.path.isfile(cpu_log) else ""
    cpu_ok = "CELL ERRORS: []" in cpu_text and "device: cpu" in cpu_text
    checks.append(("teacher copy executed clean-kernel on CPU", cpu_ok, "reports/v03/sample-m2-teacher-cpu.log"))

    # Write a package-local manifest with content hashes after the trained checkpoints exist.
    package_files = {}
    for dirpath, dirnames, filenames in os.walk(REL):
        dirnames.sort()
        for filename in sorted(filenames):
            full = os.path.join(dirpath, filename)
            rel = os.path.relpath(full, REL)
            if rel == "manifest.json":
                continue
            digest = hashlib.sha256(open(full, "rb").read()).hexdigest()
            package_files[rel] = digest
    local_manifest = {
        "release_id": "sample-student-m2-v1", "version": 1,
        "data_notice": "All weather icons are synthetic teaching data; not official/real-weather data.",
        "classes": sorted(d for d in os.listdir(os.path.join(REL, "dataset"))
                           if os.path.isdir(os.path.join(REL, "dataset", d))),
        "training_images": image_counts["dataset"], "test_images": image_counts["test_images"],
        "checkpoints": ["models/test_weather.pth", "models/weather.pth"],
        "files_sha256": package_files,
    }
    with open(os.path.join(REL, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(local_manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

    summary = {
        "release_id": "sample-student-m2-v1",
        "result": "PASS" if all(ok for _, ok, _ in checks) else "FAIL",
        "all_required_tests": bool(checks) and all(ok for _, ok, _ in checks),
        "required_test_count": len(checks),
        "synthetic_data_only": True,
        "gpu_run_claim": "RTX 3080 CUDA run observed in executed notebook output; no real-weather performance claim",
        "checks": [{"check": n, "result": "PASS" if ok else "FAIL", "detail": d} for n, ok, d in checks],
        "executed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    # Shared tree checksum implementation used by manifest and publisher.
    sys.path.insert(0, os.path.join(ROOT, "shared"))
    import course_manifest
    summary["release_checksum"] = course_manifest.tree_checksum(REL)["value"]
    summary["notebook_image"] = os.environ.get("NB_IMAGE", "ai-contest-notebook:stable")
    try:
        import subprocess
        p = subprocess.run(["docker", "image", "inspect", summary["notebook_image"], "--format", "{{.Id}}"],
                            capture_output=True, text=True, timeout=20)
        summary["notebook_image_id"] = p.stdout.strip() if p.returncode == 0 else ""
    except Exception:
        summary["notebook_image_id"] = ""
    # Caller sets image id via env if docker CLI is not available in this validator container.
    summary["notebook_image_id"] = os.environ.get("NB_IMAGE_ID", summary["notebook_image_id"])
    out = os.path.join(ROOT, "reports", "v03", "sample_student_m2_validation.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for name, ok, detail in checks:
        print(("PASS" if ok else "FAIL"), name, detail)
    print(summary["result"], out)
    sys.exit(0 if summary["result"] == "PASS" else 1)


if __name__ == "__main__":
    main()
