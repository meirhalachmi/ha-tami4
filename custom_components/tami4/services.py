"""Services that reach the rest of the Tami4 cloud API (drinks, settings, statistics).

`tami4.api_request` sends one request to the Strauss cloud with the integration's login and
returns the JSON reply. `{device_id}` and `{psn}` in the path are replaced with this device's.
It is the base for editing drinks and the device's built-in drinks from Home Assistant.
"""

from __future__ import annotations

import json
import logging

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

ENDPOINT = "https://swelcustomers.strauss-water.com"

API_REQUEST_SCHEMA = vol.Schema(
    {
        vol.Required("method"): vol.In(["GET", "POST", "PUT", "DELETE"]),
        vol.Required("path"): vol.All(cv.string, vol.Match(r"^/api/v\d+/[A-Za-z0-9_/{}.\-]*$")),
        vol.Optional("data"): vol.Any(dict, list),
    }
)


def _api(hass: HomeAssistant):
    entries = [e for e in hass.config_entries.async_loaded_entries(DOMAIN)]
    if not entries:
        raise ServiceValidationError("Tami4 is not loaded")
    return entries[0].runtime_data.api


def _request(api, method: str, path: str, data) -> ServiceResponse:
    meta = api.device_metadata
    url = ENDPOINT + path.replace("{device_id}", str(meta.id)).replace("{psn}", str(meta.psn))
    response = api._session.request(method, url, json=data, timeout=15)  # noqa: SLF001
    try:
        body = response.json()
    except json.JSONDecodeError:
        body = response.text
    result = {"status": response.status_code, "url_path": path, "body": body}
    if response.status_code >= 400:
        _LOGGER.warning("Tami4 %s %s -> %s: %s", method, path, response.status_code, str(body)[:300])
    return result


def async_setup_services(hass: HomeAssistant) -> None:
    """Register the services once."""
    if hass.services.has_service(DOMAIN, "api_request"):
        return

    async def api_request(call: ServiceCall) -> ServiceResponse:
        api = _api(hass)
        try:
            return await hass.async_add_executor_job(
                _request, api, call.data["method"], call.data["path"], call.data.get("data")
            )
        except Exception as ex:  # requests errors, token refresh errors
            raise HomeAssistantError(f"Tami4 request failed: {ex}") from ex

    hass.services.async_register(
        DOMAIN,
        "api_request",
        api_request,
        schema=API_REQUEST_SCHEMA,
        supports_response=SupportsResponse.ONLY,
    )
