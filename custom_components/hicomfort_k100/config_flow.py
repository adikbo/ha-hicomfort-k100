import voluptuous as vol
from botocore.exceptions import ClientError
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from . import DOMAIN
from .api import Cloud


class HiComfortConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            email = user_input[CONF_USERNAME].strip()
            await self.async_set_unique_id(email.lower())
            self._abort_if_unique_id_configured()
            password = user_input[CONF_PASSWORD]

            def read():
                return Cloud(email, password).read()

            try:
                boilers = await self.hass.async_add_executor_job(read)
            except ClientError as error:
                code = error.response.get("Error", {}).get("Code")
                errors["base"] = "invalid_auth" if code in {
                    "NotAuthorizedException", "UserNotFoundException"
                } else "cannot_connect"
            except Exception:
                errors["base"] = "cannot_connect"
            else:
                if boilers:
                    return self.async_create_entry(
                        title="Hi, Comfort K100",
                        data={CONF_USERNAME: email, CONF_PASSWORD: password},
                    )
                errors["base"] = "no_boiler"
        return self.async_show_form(
            step_id="user", errors=errors,
            data_schema=vol.Schema({
                vol.Required(CONF_USERNAME): TextSelector(),
                vol.Required(CONF_PASSWORD): TextSelector(
                    TextSelectorConfig(type=TextSelectorType.PASSWORD)
                ),
            }),
        )
