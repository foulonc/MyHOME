"""Thermostat temperatures reach Home Assistant without deprecated names.

Needs Home Assistant and OWNd importable, e.g. inside the HA container:
    python3 tests/test_climate_native_temperature.py
"""
import logging
import sys
from pathlib import Path
from types import SimpleNamespace

logs = []
handler = logging.Handler()
handler.emit = lambda record: logs.append(record.getMessage())
logging.getLogger().addHandler(handler)

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from custom_components.myhome import climate, config_flow  # noqa: E402, F401
from homeassistant.util.unit_system import METRIC_SYSTEM  # noqa: E402

entity = climate.MyHOMEClimate(
    hass=None, name="Test", device_id="4-1", who="4", where="1",
    heating=True, cooling=False, fan=False, standalone=False, central=False,
    manufacturer=None, model=None,
    gateway=SimpleNamespace(mac="00", device_registry_id=None, log_id="[test]"),
)
entity.hass = SimpleNamespace(config=SimpleNamespace(units=METRIC_SYSTEM))
entity.async_schedule_update_ha_state = lambda *_, **__: None


def shown(**message):
    """Feed one gateway message, return what Home Assistant shows."""
    entity.handle_event(SimpleNamespace(human_readable_log="", **message))
    attributes = entity.state_attributes
    return attributes["current_temperature"], attributes["temperature"]


assert entity.capability_attributes["max_temp"] == 40
assert shown(
    message_type=climate.MESSAGE_TYPE_MAIN_TEMPERATURE, main_temperature=20.6
) == (20.6, None)
assert shown(
    message_type=climate.MESSAGE_TYPE_TARGET_TEMPERATURE, set_temperature=20.0
) == (20.6, 20.0)
# A second value must replace the first: Home Assistant caches these properties.
assert shown(
    message_type=climate.MESSAGE_TYPE_MAIN_TEMPERATURE, main_temperature=21.3
) == (21.3, 20.0)
# The knob on the thermostat itself shifts the target.
assert shown(
    message_type=climate.MESSAGE_TYPE_LOCAL_OFFSET, local_offset=1
) == (21.3, 21.0)

deprecated = [line for line in logs if "deprecated" in line]
assert not deprecated, deprecated
print("ok")
