"""Start portable diagnostics before importing the heavyweight web app."""

from __future__ import annotations

import os
import traceback
from pathlib import Path


def _load_web_app():
    import gradio_app

    return gradio_app


def main() -> int:
    from framemend.diagnostics import start_run_diagnostics

    configured_root = os.environ.get("FRAMEMEND_DATA_DIR")
    data_root = Path(configured_root) if configured_root else None
    diagnostics = start_run_diagnostics(data_root)
    try:
        web_app = _load_web_app()
        if diagnostics is not None:
            diagnostics.record_event("web_app_imported")
            diagnostics.set_activity("web_app_ready")
        web_app.main()
    except KeyboardInterrupt:
        if diagnostics is not None:
            diagnostics.close(outcome="interrupted")
        return 130
    except BaseException as exc:
        traceback.print_exc()
        if diagnostics is not None:
            diagnostics.close(outcome="failed", error=exc)
        raise
    else:
        if diagnostics is not None:
            diagnostics.close(outcome="completed")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
