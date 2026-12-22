# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
import os
from pathlib import Path

ROOT = Path(__file__).parent.parent


RESOURCES_DIR = ROOT / "resources"

DATA_ROOT = Path(os.environ.get("FRAMEMEND_DATA_DIR", ROOT)).expanduser().resolve()
MODEL_DIR = Path(
    os.environ.get("FRAMEMEND_MODEL_DIR", RESOURCES_DIR)
).expanduser().resolve()

WATER_MARK_DETECT_YOLO_WEIGHTS = MODEL_DIR / "best.pt"
WATER_MARK_DETECT_YOLO_WEIGHTS_SIZE = 19_159_322
WATER_MARK_DETECT_YOLO_WEIGHTS_SHA256 = (
    "79b44170111bd206d4964966b3b35adef1b3b15e7acf6427a95d35a2c715f987"
)
WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON = MODEL_DIR / "model_version.json"

LAMA_CLEAN_WEIGHTS = MODEL_DIR / "big-lama.pt"
LAMA_CLEAN_WEIGHTS_REMOTE_URL = (
    "https://github.com/Sanster/models/releases/download/"
    "add_big_lama/big-lama.pt"
)
LAMA_CLEAN_WEIGHTS_SIZE = 205_669_692
LAMA_CLEAN_WEIGHTS_SHA256 = (
    "344c77bbcb158f17dd143070d1e789f38a66c04202311ae3a258ef66667a9ea9"
)

CHECKPOINT_DIR = MODEL_DIR / "checkpoint"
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

# The Unblend cleaner reads one privately measured mark from here. FrameMend
# neither ships nor downloads its files.
UNBLEND_PROFILE_DIR = MODEL_DIR / "unblend"


OUTPUT_DIR = DATA_ROOT / "output"
GRADIO_OUTPUT_DIR = DATA_ROOT / "gradio_outputs"

OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
GRADIO_OUTPUT_DIR.mkdir(exist_ok=True, parents=True)


DEFAULT_WATERMARK_REMOVE_MODEL = "lama"

WORKING_DIR = DATA_ROOT / "working_dir"
WORKING_DIR.mkdir(exist_ok=True, parents=True)

LOGS_PATH = DATA_ROOT / "logs"
LOGS_PATH.mkdir(exist_ok=True, parents=True)

DATA_PATH = DATA_ROOT / "data"
DATA_PATH.mkdir(exist_ok=True, parents=True)

SQLITE_PATH = DATA_PATH / "db.sqlite3"


FFMPEG_DIR_PATH = ROOT / "ffmpeg"
FFMPEG_DIR_PATH.mkdir(exist_ok=True, parents=True)
