from pathlib import Path

ROOT = Path(__file__).parent.parent


RESOURCES_DIR = ROOT / "resources"
WATER_MARK_TEMPLATE_IMAGE_PATH = RESOURCES_DIR / "watermark_template.png"

WATER_MARK_DETECT_YOLO_WEIGHTS = RESOURCES_DIR / "best.pt"
LAMA_CLEAN_WEIGHTS = RESOURCES_DIR / "big-lama.pt"

WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON = RESOURCES_DIR / "model_version.json"

CHECKPOINT_DIR = RESOURCES_DIR / "checkpoint"
CHECKPOINT_DIR.mkdir(exist_ok=True, parents=True)

E2FGVI_HQ_CHECKPOINT_PATH = CHECKPOINT_DIR / "E2FGVI-HQ-CVPR22.pth"
E2FGVI_HQ_CHECKPOINT_REMOTE_URL = (
    "https://github.com/linkedlist771/SoraWatermarkCleaner/releases/"
    "download/V0.0.1/E2FGVI-HQ-CVPR22.pth"
)
E2FGVI_HQ_CHECKPOINT_SIZE = 164_535_938
E2FGVI_HQ_CHECKPOINT_SHA256 = (
    "afff989d41205598a79ce24630b9c83af4b0a06f45b137979a25937d94c121a5"
)
PHY_NET_CHECKPOINT_PATH = CHECKPOINT_DIR / "spynet_20210409-c6c1bd09.pth"
PHY_NET_CHECKPOINT_REMOTE_URL = (
    "https://download.openmmlab.com/mmediting/restorers/basicvsr/"
    "spynet_20210409-c6c1bd09.pth"
)
PHY_NET_CHECKPOINT_SHA256 = (
    "c6c1bd09b52d05ba17f3e701f549d6faf5e314aabce8ae462c1c171a8d6c4914"
)


OUTPUT_DIR = ROOT / "output"

OUTPUT_DIR.mkdir(exist_ok=True, parents=True)


DEFAULT_WATERMARK_REMOVE_MODEL = "lama"

WORKING_DIR = ROOT / "working_dir"
WORKING_DIR.mkdir(exist_ok=True, parents=True)

LOGS_PATH = ROOT / "logs"
LOGS_PATH.mkdir(exist_ok=True, parents=True)

DATA_PATH = ROOT / "data"
DATA_PATH.mkdir(exist_ok=True, parents=True)

SQLITE_PATH = DATA_PATH / "db.sqlite3"


FFMPEG_DIR_PATH = ROOT / "ffmpeg"
FFMPEG_DIR_PATH.mkdir(exist_ok=True, parents=True)
