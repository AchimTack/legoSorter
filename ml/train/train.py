"""Train the part classifier on rendered pictures and test it on real Pi photos.

    ml/.venv/Scripts/python ml/train/train.py --renders ml/data/render/pilot --real ml/data/real_v1 --run pilot

Renders: <renders>/<part>/<seed>.png with a .json beside it (scene.py, pixel_in_crop = centre of the part).
Real: crops from real_testset.py (<real>/index.json), already 32 x 32 mm at 384 x 384.

Crop: always 32 x 32 mm around the part at a fixed scale per camera (v2 renders 15.3 px/mm, ml/scene/camera_v2.json), turned at random,
then 384 x 384. Never mirrored: there are mirror-image parts.
Picture faults are added here and differ in every epoch: blur, sensor noise, colour cast, brightness, JPEG 25-95.
Writes ml/runs/<run>/: model.pt (best on the rendered validation set), classes.json, log.json, report.txt,
and TensorBoard curves to watch live:  ml/.venv/Scripts/tensorboard --logdir ml/runs  ->  http://localhost:6006
"""
import argparse, io, json, math, random, time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from PIL import Image, ImageFilter
from torch.utils.data import DataLoader, Dataset
from torchvision import models
from torchvision.transforms import functional as TF

ROOT = Path(__file__).resolve().parents[1]
CROP_MM, SIZE = 32, 384
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


def picture_faults(img, rng, scale=1.0):
    """What the Pi camera does to a clean render: soft focus, noise, colour cast, exposure, strong JPEG.
    scale: render pixels per camera pixel, so the blur stays 0.3-1.8 camera pixels."""
    if rng.random() < 0.9:
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 1.8) * scale))
    a = np.asarray(img, np.float32)
    a = a * (rng.uniform(170, 240) / max(np.percentile(a, 90), 1))   # the camera's auto exposure: bright flap
    grey = a.mean(2, keepdims=True)
    a = grey + (a - grey) * rng.uniform(0.75, 1.5)              # the photos have stronger colours than the renders
    gains = np.array([rng.uniform(0.88, 1.14), rng.uniform(0.92, 1.08), rng.uniform(0.88, 1.14)], np.float32)
    # the Pi's lens correction makes the edge of the picture pinker and brighter than the middle
    ang, h, w = rng.uniform(0, 2 * math.pi), a.shape[0], a.shape[1]
    ramp = (np.linspace(-1, 1, w)[None, :] * math.cos(ang) + np.linspace(-1, 1, h)[:, None] * math.sin(ang))[..., None]
    a = a * (1 + ramp * np.array([rng.uniform(-0.03, 0.14), rng.uniform(-0.05, 0.08), rng.uniform(-0.05, 0.08)], np.float32))
    a = a * gains                                               # colour cast left after "Calibrate white"
    a = 255 * (np.clip(a, 0, 255) / 255) ** rng.uniform(0.8, 1.25)   # contrast curve
    a = a + rng.uniform(0, 45) * (1 - a / 255)                  # stray light in the lens: black looks dark grey in the photos
    a = a + np.random.default_rng(rng.randrange(1 << 30)).normal(0, rng.uniform(0, 7), a.shape)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=rng.randint(25, 95))
    return Image.open(io.BytesIO(buf.getvalue())).convert("RGB")


_yy, _xx = np.mgrid[:SIZE, :SIZE]
DISC = ((_xx - (SIZE - 1) / 2) ** 2 + (_yy - (SIZE - 1) / 2) ** 2) <= (SIZE / 2) ** 2


def disc(img):
    """Keep only the round 32 mm disc around the part, the corners mid-grey. Used on renders, real photos and on
    the Pi alike: after a free rotation the corners of a square would hold nothing real."""
    a = np.asarray(img).copy()
    a[~DISC] = 128
    return Image.fromarray(a)


def to_tensor(img):
    return TF.normalize(TF.to_tensor(img), MEAN, STD)


class Renders(Dataset):
    def __init__(self, items, classes, px_per_mm, train):
        self.items, self.cls, self.ppm, self.train = items, {c: i for i, c in enumerate(classes)}, px_per_mm, train

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        png, part = self.items[i]
        rng = random.Random() if self.train else random.Random(i)
        meta = json.load(open(png.with_suffix(".json")))
        img = Image.open(png).convert("RGB")
        cx, cy = meta["pixel_in_crop"]
        scale = meta.get("scale", 1.0)
        ppm = self.ppm * scale                           # render pixels per mm
        side = CROP_MM * ppm
        if self.train:                                   # the finder in the real pipeline is a little off
            cx += rng.uniform(-2, 2) * ppm; cy += rng.uniform(-2, 2) * ppm
        ang = rng.uniform(0, 360)
        img = img.rotate(ang, resample=Image.BILINEAR, center=(cx, cy), fillcolor=(128, 128, 128))
        img = img.crop((round(cx - side / 2), round(cy - side / 2), round(cx + side / 2), round(cy + side / 2)))
        img = picture_faults(img, rng, scale)
        img = img.resize((SIZE, SIZE), Image.BILINEAR)
        return to_tensor(disc(img)), self.cls[part]


class Real(Dataset):
    def __init__(self, root, classes):
        self.root = Path(root)
        self.items = [e for e in json.load(open(self.root / "index.json")) if e["label"] in classes]
        self.cls = {c: i for i, c in enumerate(classes)}

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        e = self.items[i]
        return to_tensor(disc(Image.open(self.root / e["file"]).convert("RGB"))), self.cls[e["label"]]


def evaluate(model, loader, dev, n_cls):
    model.eval()
    conf = np.zeros((n_cls, n_cls), int)
    probs = []
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
        for x, y in loader:
            p = model(x.to(dev, non_blocking=True)).float().softmax(1).cpu()
            probs.append(p)
            for t, q in zip(y.numpy(), p.argmax(1).numpy()):
                conf[t, q] += 1
    return conf, torch.cat(probs) if probs else torch.zeros(0, n_cls)


def pictures(folder, classes):
    return [(f, p) for p in classes for f in sorted((folder / p).glob("*.png")) if f.with_suffix(".json").exists()]


def split_items(renders, extra, per_class):
    """(classes, train, val). Validation only from --renders, the set with the current light; --extra only trains."""
    classes = sorted(p.name for p in renders.iterdir() if p.is_dir())
    items = pictures(renders, classes)
    random.Random(0).shuffle(items)
    n_val = max(len(items) // 10, len(classes))
    val, train = items[:n_val], items[n_val:]          # val does not depend on per_class, so runs can be compared
    if per_class:
        n, some = {}, []
        for f, p in train:
            n[p] = n.get(p, 0) + 1
            if n[p] <= per_class:
                some.append((f, p))
        train = some
    for folder in extra:
        train = train + pictures(folder, classes)
    return classes, train, val


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--renders", required=True, help="folder with the current light; a tenth of it is the validation set")
    ap.add_argument("--extra", default="", help="more folders, comma separated, only for training (e.g. renders with older light)")
    ap.add_argument("--per_class", type=int, default=0, help="use at most this many training pictures per class from "
                    "--renders, to see how many are needed; 0 = all")
    ap.add_argument("--real")
    ap.add_argument("--run", required=True)
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--minutes", type=float, help="time budget instead of --epochs (about 18 pictures/s on the A3000)")
    ap.add_argument("--rate", type=float, default=18.0, help="pictures per second, for --minutes")
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=6e-4)
    ap.add_argument("--px_per_mm", type=float, default=15.3, help="scale of the renders (camera module v2)")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()

    out = ROOT / "runs" / a.run; out.mkdir(parents=True, exist_ok=True)
    classes, train, val = split_items(Path(a.renders), [Path(e) for e in a.extra.split(",") if e], a.per_class)
    if a.minutes:
        a.epochs = max(3, int(a.minutes * 60 * a.rate / (len(train) + len(val) * 0.5)))
    print(f"{len(classes)} classes, {len(train)} train, {len(val)} val renders, {a.epochs} epochs", flush=True)
    json.dump(classes, open(out / "classes.json", "w"))          # now, so a stopped run can still be exported

    dl_tr = DataLoader(Renders(train, classes, a.px_per_mm, True), a.batch, shuffle=True, num_workers=a.workers,
                       pin_memory=True, persistent_workers=True, drop_last=True)
    dl_va = DataLoader(Renders(val, classes, a.px_per_mm, False), a.batch, num_workers=a.workers, persistent_workers=True)
    real = Real(a.real, classes) if a.real else None
    dl_re = DataLoader(real, a.batch, num_workers=2) if real and len(real) else None

    dev = "cuda"
    model = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.IMAGENET1K_V2)
    model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(classes))
    model.to(dev).to(memory_format=torch.channels_last)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=0.02)
    steps = a.epochs * len(dl_tr)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, total_steps=steps, pct_start=0.1)
    scaler = torch.amp.GradScaler()
    lossf = nn.CrossEntropyLoss(label_smoothing=0.1)
    try:
        from torch.utils.tensorboard import SummaryWriter
        tb = SummaryWriter(str(out))
    except ImportError:
        tb = None
    log, best, step = [], -1, 0
    for ep in range(a.epochs):
        model.train(); t0 = time.time(); tot = n = 0
        for x, y in dl_tr:
            x, y = x.to(dev, non_blocking=True).to(memory_format=torch.channels_last), y.to(dev)
            with torch.autocast("cuda", dtype=torch.float16):
                loss = lossf(model(x), y)
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward(); scaler.step(opt); scaler.update(); sched.step()
            tot += loss.item() * len(y); n += len(y)
            step += 1
            if tb and step % 20 == 0:
                tb.add_scalar("train/loss", loss.item(), step)
                tb.add_scalar("train/lr", sched.get_last_lr()[0], step)
        cv, _ = evaluate(model, dl_va, dev, len(classes))
        va = cv.trace() / cv.sum()
        row = {"epoch": ep + 1, "loss": tot / n, "val_render": va, "s": round(time.time() - t0)}
        if dl_re:
            cr, _ = evaluate(model, dl_re, dev, len(classes))
            row["real"] = cr.trace() / cr.sum()
        log.append(row); print(json.dumps(row), flush=True)
        if tb:
            tb.add_scalar("accuracy/renders_val", va, ep + 1)
            tb.add_scalar("epoch/loss", row["loss"], ep + 1)
            if "real" in row:
                tb.add_scalar("accuracy/real_photos", row["real"], ep + 1)
                for i, c in enumerate(classes):            # per class on the real photos
                    if cr[i].sum():
                        tb.add_scalar(f"real_per_class/{c}", cr[i, i] / cr[i].sum(), ep + 1)
            tb.flush()
        if va > best:
            best = va
            torch.save(model.state_dict(), out / "model.pt")
    if tb:
        tb.close()
    json.dump(classes, open(out / "classes.json", "w"))
    json.dump(log, open(out / "log.json", "w"), indent=1)

    # report on the real photos with the best model
    model.load_state_dict(torch.load(out / "model.pt"))
    lines = [f"classes: {classes}", f"best rendered validation accuracy: {best:.3f}"]
    if dl_re:
        cr, pr = evaluate(model, dl_re, dev, len(classes))
        lines.append(f"real photos: {cr.trace()}/{cr.sum()} = {cr.trace() / cr.sum():.3f}")
        conf_p = pr.max(1).values.numpy(); pred = pr.argmax(1).numpy()
        truth = np.array([real.cls[e["label"]] for e in real.items])
        for th in (0.5, 0.7, 0.9):
            keep = conf_p >= th
            if keep.any():
                lines.append(f"  score >= {th}: {keep.mean():.0%} sorted, of those {(pred[keep] == truth[keep]).mean():.3f} right; "
                             f"{(~keep).mean():.0%} to the rest box")
        lines.append("per class (right / photos, most common wrong answer):")
        for i, c in enumerate(classes):
            row = cr[i]
            if row.sum() == 0:
                continue
            wrong = [(row[j], classes[j]) for j in range(len(classes)) if j != i and row[j]]
            w = max(wrong)[1] if wrong else "-"
            lines.append(f"  {c:8s} {row[i]:4d}/{row.sum():<4d} {row[i] / row.sum():.2f}  {w}")
        rows = [i for i in range(len(classes)) if cr[i].sum()]           # only classes with real photos,
        cols = [j for j in range(len(classes)) if cr[:, j].sum()]        # and only answers that were given
        lines.append("confusion (rows = label, columns = answer): " + " ".join(f"{classes[j]:>6s}" for j in cols))
        for i in rows:
            lines.append(f"  {classes[i]:8s} " + " ".join(f"{cr[i, j]:6d}" for j in cols))
        wrong_list = [{"file": e["file"], "label": e["label"], "answer": classes[p], "score": float(s)}
                      for e, p, s, t in zip(real.items, pred, conf_p, truth) if p != t]
        json.dump(wrong_list, open(out / "real_wrong.json", "w"), indent=0)
    (out / "report.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
