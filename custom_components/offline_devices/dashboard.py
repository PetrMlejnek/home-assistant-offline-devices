"""Provide the ready-made availability dashboard in the sidebar."""

import logging
from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.lovelace.const import LOVELACE_DATA, ConfigNotFound
from homeassistant.components.lovelace.dashboard import LovelaceStorage
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.json import cached_json_fragment
from homeassistant.util.yaml import load_yaml_dict

from .const import DASHBOARD_URL, DOMAIN

_LOGGER = logging.getLogger(__name__)
_FILES = Path(__file__).parent / "dashboards"
_ICON = "mdi:home-heart"


class AvailabilityDashboard(LovelaceStorage):
    """Serve the shipped dashboard until the user saves their own version.

    Only user changes are written to storage, so an untouched dashboard keeps
    improving with integration updates.
    """

    def __init__(self, hass, default):
        super().__init__(hass, {
            "id": DOMAIN, "url_path": DASHBOARD_URL, "mode": "storage",
            "title": default["title"], "icon": _ICON,
            "require_admin": False, "show_in_sidebar": True,
        })
        self._default = default

    async def async_get_info(self):
        config = await self.async_load(False)
        return {"mode": self.mode, "views": len(config.get("views", []))}

    async def async_load(self, force):
        try:
            return await super().async_load(force)
        except ConfigNotFound:
            return self._default

    async def async_json(self, force):
        try:
            return await super().async_json(force)
        except ConfigNotFound:
            return cached_json_fragment(self._default)


def _current(hass):
    data = hass.data.get(LOVELACE_DATA)
    return data.dashboards.get(DASHBOARD_URL) if data else None


@callback
def async_path_taken(hass):
    """Return whether another dashboard already uses our address."""
    return (
        frontend.async_panel_exists(hass, DASHBOARD_URL)
        and not isinstance(_current(hass), AvailabilityDashboard)
    )


def _replace(value, names):
    """Point the shipped dashboard to the real entity IDs."""
    if isinstance(value, dict):
        return {key: _replace(child, names) for key, child in value.items()}
    if isinstance(value, list):
        return [_replace(child, names) for child in value]
    if isinstance(value, str):
        for old, new in names.items():
            value = value.replace(old, new)
    return value


async def async_add_dashboard(hass, entry):
    """Show the dashboard in the sidebar; never replace a user's dashboard."""
    if LOVELACE_DATA not in hass.data:
        return
    if async_path_taken(hass):
        _LOGGER.warning("Dashboard not added: /%s is already in use", DASHBOARD_URL)
        return
    language = "cs" if hass.config.language == "cs" else "en"
    default = await hass.async_add_executor_job(
        load_yaml_dict, str(_FILES / f"{language}.yaml")
    )
    registry = er.async_get(hass)
    names = {
        shipped: registry.async_get_entity_id(
            shipped.split(".")[0], DOMAIN, f"{entry.entry_id}_{key}"
        ) or shipped
        for shipped, key in (
            ("sensor.offline_devices", "offline_count"),
            ("switch.offline_devices_notifications", "notifications"),
        )
    }
    dashboard = AvailabilityDashboard(hass, _replace(default, names))
    hass.data[LOVELACE_DATA].dashboards[DASHBOARD_URL] = dashboard
    frontend.async_register_built_in_panel(
        hass, "lovelace", sidebar_title=default["title"], sidebar_icon=_ICON,
        frontend_url_path=DASHBOARD_URL, config={"mode": "storage"}, update=True,
    )


@callback
def async_hide_dashboard(hass):
    """Remove the dashboard from the sidebar and keep the user's changes."""
    if isinstance(_current(hass), AvailabilityDashboard):
        hass.data[LOVELACE_DATA].dashboards.pop(DASHBOARD_URL)
        frontend.async_remove_panel(hass, DASHBOARD_URL, warn_if_unknown=False)
