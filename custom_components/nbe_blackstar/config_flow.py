import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import callback

from .api import NbeReader, validate_input
from .const import (
    CONF_COUNTER_FACTOR,
    CONF_DEVICE_NAME,
    CONF_HOPPER_CAPACITY,
    CONF_PINCODE,
    CONF_PORT,
    CONF_SAFETY_MARGIN,
    CONF_SCAN_INTERVAL,
    CONF_SERIAL,
    DEFAULT_DEVICE_NAME,
    DEFAULT_PORT,
    DEFAULT_SAFETY_MARGIN,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)


def _options_schema(interval, capacity, factor, margin):
    # optional fields: a suggested value (not a default), so clearing the field removes the setting
    return {
        vol.Required(CONF_SCAN_INTERVAL, default=interval): vol.All(int, vol.Range(min=10, max=3600)),
        vol.Optional(CONF_HOPPER_CAPACITY, description=_suggest(capacity)): vol.All(
            vol.Coerce(float), vol.Range(min=0, max=2000)
        ),
        vol.Optional(CONF_COUNTER_FACTOR, description=_suggest(factor)): vol.All(
            vol.Coerce(float), vol.Range(min=0.8, max=2.0)
        ),
        vol.Required(CONF_SAFETY_MARGIN, default=margin): vol.All(vol.Coerce(float), vol.Range(min=0, max=200)),
    }


def _suggest(value):
    return None if value is None else {"suggested_value": value}


def _try_connect(host, serial, pincode, port):
    reader = NbeReader(host, serial, pincode, port)
    try:
        reader.poll()
    finally:
        reader.close()


class NbeConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            errors = validate_input(
                user_input[CONF_HOST], user_input[CONF_SERIAL], user_input[CONF_PINCODE], user_input[CONF_PORT]
            )
            if not errors:
                await self.async_set_unique_id(user_input[CONF_SERIAL])
                self._abort_if_unique_id_configured()
                try:
                    await self.hass.async_add_executor_job(
                        _try_connect,
                        user_input[CONF_HOST],
                        user_input[CONF_SERIAL],
                        user_input[CONF_PINCODE],
                        user_input[CONF_PORT],
                    )
                except Exception:
                    errors["base"] = "cannot_connect"
            if not errors:
                data = {k: user_input[k] for k in (CONF_HOST, CONF_SERIAL, CONF_PINCODE, CONF_PORT, CONF_DEVICE_NAME)}
                options = {CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL}
                return self.async_create_entry(title=data[CONF_DEVICE_NAME], data=data, options=options)
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_SERIAL): str,
                vol.Required(CONF_PINCODE): str,
                vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
                vol.Optional(CONF_DEVICE_NAME, default=DEFAULT_DEVICE_NAME): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_reconfigure(self, user_input=None):
        # change the controller address (it moves when the router hands out a new DHCP lease)
        # without removing the integration, which would also drop the silo estimate
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None:
            errors = validate_input(
                user_input[CONF_HOST], entry.data[CONF_SERIAL], entry.data[CONF_PINCODE], user_input[CONF_PORT]
            )
            if not errors:
                try:
                    await self.hass.async_add_executor_job(
                        _try_connect,
                        user_input[CONF_HOST],
                        entry.data[CONF_SERIAL],
                        entry.data[CONF_PINCODE],
                        user_input[CONF_PORT],
                    )
                except Exception:
                    errors["base"] = "cannot_connect"
            if not errors:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_HOST: user_input[CONF_HOST], CONF_PORT: user_input[CONF_PORT]}
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default=entry.data[CONF_HOST]): str,
                vol.Required(CONF_PORT, default=entry.data.get(CONF_PORT, DEFAULT_PORT)): int,
            }
        )
        return self.async_show_form(step_id="reconfigure", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return NbeOptionsFlow()


class NbeOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        options = self.config_entry.options
        schema = vol.Schema(
            _options_schema(
                options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                options.get(CONF_HOPPER_CAPACITY),
                options.get(CONF_COUNTER_FACTOR),
                options.get(CONF_SAFETY_MARGIN, DEFAULT_SAFETY_MARGIN),
            )
        )
        return self.async_show_form(step_id="init", data_schema=schema)
