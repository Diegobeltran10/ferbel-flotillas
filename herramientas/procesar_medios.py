"""Optimiza fotos y videos de proyectos para la web.

Uso: python procesar_medios.py <carpeta_subidas> <carpeta_sitio> [fotos|videos]
Fotos  -> fotos/proyectos/<proyecto>-N.jpg  (lado largo 1600 px, calidad 82)
Videos -> videos/<proyecto>-N.mp4 (720p H.264) + videos/<proyecto>-N.jpg (portada)
"""
import subprocess, sys, json
from pathlib import Path
from PIL import Image, ImageOps
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()

FOTOS = {
    "bomberos": ["dda71e47", "e5ae48f0", "7e20127b", "feb14e0a", "6fe4c8c7", "b497c1dd", "feecc1f9", "fd05b871", "024066b7"],
    "bomberos700": ["0e4b669c", "5244c751"],
    "ktm890": ["c5980c39", "f93687a3", "9dbee952", "c4e8bb61", "8f34c1d4", "9cf41fd3", "84824cbf", "0b8ca296", "c629e9c1", "030f9af8", "f19861e9"],
    "tracer": ["4008710c", "758b6b23", "d23e36d2", "267a8671", "e0b920f6", "32b6ef85", "83ac0623", "5633c68e", "4173335e", "750f300b", "e08d5df2", "271d3fa5", "a9142b10", "275f71d0"],
    "r3": ["e7b3a247", "203e266d", "ed5a12c0"],
    "vstrom": ["f0332414", "fb8564bf", "c8b866c3", "9dac5b17", "cf456c31", "8cef8b76", "80d86a7e", "04d4b7d3", "5d473eb3", "4566a2fe", "91c9245c", "a8baf798"],
    "outlander": ["2d5f7ad2", "395c50ac", "e9108e19", "fd14f651", "90c5d0b5", "3b1b2b45", "2aa26707", "49d2cd3e"],
    "xtz": ["757df414", "6766e08f", "07c0e7e3"],
    "vstrom650": ["cuautla-comandancia", "28fe4488", "392e02ba", "70f4bedc", "4072219d", "ddeaadc7"],
    "mt07": ["7b649b60"],
    "cascos": ["d03c7ce6", "044c9011", "6056b64b", "5c1d57d5"],
    "utv": ["e2165b50", "b74c262e"],
    "expo": ["dfcc4b3f", "a72c2313", "a8c06306", "1f2b23b0", "4b90bbdf"],
}
VIDEOS = {
    "bomberos700": ["13d4fadc-IMG_0628.mov", "20d248cb-IMG_0627.mov", "a5ee4258-IMG_0629.mov", "18235129-IMG_0634.mov", "ae619630-IMG_0632.mov", "d0f145c1-IMG_0631.mov"],
    "ktm890": ["d21d3661-IMG_2381.mov", "8d4c15e8-IMG_2382.mov", "85301c3c-IMG_2374.mp4", "e6a582a8-IMG_2373.mp4"],
    "r3": ["c034a377-IMG_0168.mp4", "606b6a6a-IMG_0166.mov", "c680a4f0-IMG_0167.mp4", "ffe9842e-IMG_0171.mp4", "c8bd295a-IMG_0106.mp4"],
    "tracer": ["3ef5e7ad-IMG_2184.mp4", "a93beffa-IMG_2201.mp4"],
}
VIDEOS3 = {
    "vstrom": ["0e612530-IMG_1980.mp4", "7cf8dfe0-IMG_1981.mp4", "f402964d-IMG_1985.mp4", "30444e02-IMG_1986.mp4", "5890b7ea-IMG_1987.mp4"],
}
VIDEOS2 = {
    "expo": ["0a0d9144-IMG_1703.mp4", "9247027e-IMG_1726.mp4", "5709f010-IMG_1725.mov", "7b3b8063-IMG_1728.mov", "ae1ba745-IMG_1730.mov", "cced5601-1D485BFB-5C0A-4437-85BE-29600ECF9209.mov"],
}


def fotos(src: Path, dst: Path):
    out = dst / "fotos" / "proyectos"
    out.mkdir(parents=True, exist_ok=True)
    for pid, ids in FOTOS.items():
        for n, fid in enumerate(ids, 1):
            f = next(src.glob(f"{fid}-image.*"))
            im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            im.thumbnail((1600, 1600), Image.LANCZOS)
            im.save(out / f"{pid}-{n}.jpg", quality=82, optimize=True, progressive=True)
        print(pid, len(ids), "fotos")


def videos(src: Path, dst: Path, lista=None):
    out = dst / "videos"
    out.mkdir(parents=True, exist_ok=True)
    for pid, files in (lista or VIDEOS).items():
        for n, name in enumerate(files, 1):
            mp4 = out / f"{pid}-{n}.mp4"
            vf = "scale='if(gt(iw,ih),min(1280,iw),-2)':'if(gt(iw,ih),-2,min(1280,ih))'"
            subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(src / name), "-vf", vf,
                            "-c:v", "libx264", "-preset", "medium", "-crf", "27", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(mp4)], check=True)
            subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-ss", "1.5", "-i", str(mp4),
                            "-frames:v", "1", "-q:v", "4", str(out / f"{pid}-{n}.jpg")], check=True)
            print(pid, n, mp4.stat().st_size // 1024, "KB", flush=True)


if __name__ == "__main__":
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    modo = sys.argv[3] if len(sys.argv) > 3 else "todo"
    if modo in ("fotos", "todo"):
        fotos(src, dst)
    if modo in ("videos", "todo"):
        videos(src, dst)
    if modo == "videos3":
        videos(src, dst, VIDEOS3)
    if modo == "videos2":
        videos(src, dst, VIDEOS2)
    print(json.dumps({k: len(v) for k, v in FOTOS.items()}), json.dumps({k: len(v) for k, v in VIDEOS.items()}))
