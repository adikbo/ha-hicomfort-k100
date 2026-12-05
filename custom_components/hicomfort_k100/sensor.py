from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import UnitOfPressure, UnitOfTemperature
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN

SENSORS = (
    ("pt_std_waterpressure_value", "Ciśnienie wody", SensorDeviceClass.PRESSURE, UnitOfPressure.BAR),
    ("pt_std_ch_curr_setpoint", "Bieżąca nastawa CO", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("pt_std_t_flow", "Temperatura zasilania CO", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("pt_std_t_return", "Temperatura powrotu CO", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("pt_std_t_dhw", "Temperatura c.w.u. na wyjściu", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
)


# Keep entity registry identifiers from version 0.2.0.
ENTITY_KEYS = {'pt_std_t_flow': 'pt_std_avg_heating_flow_probe', 'pt_std_t_return': 'pt_std_hw_avg_probe_returned', 'pt_std_t_dhw': 'pt_std_dhw_avg_probe_delivered'}

async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities(
        BoilerSensor(coordinator, boiler_id, spec)
        for boiler_id in coordinator.data
        for spec in SENSORS
    )


class BoilerSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, boiler_id, spec):
        super().__init__(coordinator)
        self.boiler_id = boiler_id
        self.key, self._attr_name, self._attr_device_class, self._attr_native_unit_of_measurement = spec
        identifier = ":".join(boiler_id)
        self._attr_unique_id = f"{identifier}:{ENTITY_KEYS.get(self.key, self.key)}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, identifier)}, name="Hi, Comfort K100", manufacturer="Riello"
        )

    @property
    def available(self):
        return super().available and self.native_value is not None

    @property
    def native_value(self):
        return self.coordinator.data.get(self.boiler_id, {}).get(self.key)
