POOL = 'eu-central-1_n2GJv3oE4'
CLIENT = '4bkjf3mki9kb0mtfj9hteln4in'

import json
import math
import logging
import time
from urllib.error import URLError
from urllib.parse import quote, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from botocore.config import Config
from pycognito import Cognito


LOGGER = logging.getLogger(__name__)
DASHBOARD_POINTS = ("pt_std_waterpressure_value", "pt_std_ch_curr_setpoint")
TEMPERATURE_POINTS = (
    "pt_std_t_flow",
    "pt_std_t_return",
    "pt_std_t_dhw",
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Cloud:
    def __init__(self, email, password):
        self.password = password
        self.session = Cognito(
            POOL, CLIENT, username=email, user_pool_region="eu-central-1",
            botocore_config=Config(connect_timeout=10, read_timeout=15, retries={"total_max_attempts": 2}),
        )
        self.opener = build_opener(NoRedirect())
        self.homes = None
        self.inventory = {}

    def get(self, path):
        request = Request(
            "https://iotapiservice.riello.com" + path,
            headers={
                "Authorization": "Bearer " + self.session.id_token,
                "Content-Type": "application/json",
                "User-Agent": "Dart/2.18 (dart:io)",
            },
        )
        with self.opener.open(request, timeout=15) as response:
            return json.loads(response.read(4_194_305))

    def read(self):
        if not self.session.id_token:
            self.session.authenticate(password=self.password)
        elif self.session.id_claims["exp"] <= time.time() + 120:
            self.session.renew_access_token()
        if self.homes is None:
            homes = self.get("/usermgmt/api/v1/Homes/")
            if not isinstance(homes, list):
                raise ValueError("Invalid homes response")
            self.homes = [home["homeId"] for home in homes if home.get("homeId")]
        boilers = {}
        for home_id in self.homes:
            path = f"/equipmentmgmt/api/v1/EquipmentData/{quote(home_id, safe='')}/dashboard"
            equipments = self.get(path)["equipments"]
            for key, device in equipments.items():
                if key.lower().startswith("boiler_") or str(device.get("equipmentType")).lower() == "boiler":
                    readings = read_telemetry(device.get("data"))
                    try:
                        readings.update(self.read_temperatures(home_id, key))
                    except (URLError, TimeoutError, ValueError, TypeError) as exc:
                        LOGGER.debug("Hi, Comfort temperature request failed (%s)", type(exc).__name__)
                    boilers[(home_id, key)] = readings
        return boilers


    def read_temperatures(self, home_id, dashboard_key):
        if home_id not in self.inventory:
            path = "/equipmentmgmt/api/v1/Equipments/HomeEquipments/" + quote(home_id, safe="")
            inventory = self.get(path)
            if not isinstance(inventory, list):
                raise ValueError("Invalid equipment inventory")
            boilers = [
                item for item in inventory
                if isinstance(item, dict) and str(item.get("equipmentType")).lower() == "boiler"
            ]
            if not boilers:
                return {}
            self.inventory[home_id] = boilers

        boilers = self.inventory[home_id]
        device = next(
            (item for item in boilers if dashboard_key == f"boiler_{item.get('equipmentSerialNo')}"),
            None,
        )
        if device is None:
            gateway_matches = [
                item for item in boilers if dashboard_key == f"boiler_{item.get('gatewayId')}"
            ]
            if len(gateway_matches) != 1:
                return {}
            device = gateway_matches[0]
        serial, kind, gateway = (
            device.get(key) for key in ("equipmentSerialNo", "equipmentType", "gatewayId")
        )
        if not all(isinstance(value, str) and value for value in (serial, kind, gateway)):
            return {}
        query = urlencode({"gatewayId": gateway})
        path = f"/equipmentmgmt/api/v1/EquipmentData/{quote(serial, safe='')}/{quote(kind, safe='')}?{query}"
        return read_detail_temperatures(self.get(path))


def read_telemetry(data, points=DASHBOARD_POINTS):
    if isinstance(data, list):
        data = {
            key: value
            for record in data if isinstance(record, dict)
            for key, value in record.items()
            if key.startswith("pt_std_")
        }
    if not isinstance(data, dict):
        return {}
    values = {}
    for key in points:
        value = data.get(key)
        if isinstance(value, dict):
            value = value.get("value")
        if isinstance(value, str):
            value = value.replace(",", ".")
        if isinstance(value, bool):
            continue
        try:
            number = float(value)
        except (ValueError, TypeError):
            continue
        if math.isfinite(number):
            values[key] = number
    return values

def read_detail_temperatures(payload):
    points = {}
    pending = [payload]
    while pending:
        item = pending.pop()
        if isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, dict):
            for key, value in item.items():
                if key in TEMPERATURE_POINTS:
                    points[key] = value
                elif isinstance(value, (dict, list)):
                    pending.append(value)
    return read_telemetry(points, TEMPERATURE_POINTS)
