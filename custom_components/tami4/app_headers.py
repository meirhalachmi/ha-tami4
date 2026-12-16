"""Make Tami4EdgeAPI requests look like the tami4edge Android app.

Since late 2026 the Strauss cloud returns an empty device list to clients that
do not send the app's headers, while the app (which sends them) still sees the
device. This patches the library's single request helper to add them.
"""

from __future__ import annotations

import importlib
import logging
import uuid

# The package re-exports the class under the module's name, so fetch the module itself.
_api_module = importlib.import_module("Tami4EdgeAPI.Tami4EdgeAPI")

_LOGGER = logging.getLogger(__name__)

APP_VERSION = "1.8.0 (487)"  # tami4edge (com.straussiot) on Google Play, Dec 2026
# A stable id for this Home Assistant, like the app's per-install id.
APP_DEVICE_ID = str(uuid.uuid5(uuid.NAMESPACE_URL, "home-assistant/tami4"))

APP_HEADERS = {
    "App-Platform": "android",
    "App-Version": APP_VERSION,
    "App-DeviceId": APP_DEVICE_ID,
}

_original = _api_module.request_wrapper


def _request_wrapper(method, url, *args, **kwargs):
    headers = dict(APP_HEADERS)
    headers.update(kwargs.pop("headers", None) or {})
    response = _original(method, url, *args, headers=headers, **kwargs)
    if url.endswith("/api/v1/device"):
        _LOGGER.warning(
            "Tami4 device list: HTTP %s, %s", response.status_code, response.text[:300]
        )
    return response


def apply() -> None:
    """Patch the library once."""
    if _api_module.request_wrapper is not _request_wrapper:
        _api_module.request_wrapper = _request_wrapper
