"""Controller reader shared by the MQTT bridge and the Home Assistant integration.

This file is copied verbatim to custom_components/nbe_blackstar/reader.py (HACS packages only that
directory); a test keeps the two identical. It must not import anything Home Assistant or MQTT related.
"""
import logging
import time

from .energy import EnergyMeter
from .protocol import Proxy

log = logging.getLogger(__name__)

# controller reports 999.9 for sensors that are not connected
NOT_CONNECTED = 999.9
# resources that can never be negative (pellet count counts down and is not calibrated below zero)
NON_NEGATIVE = {"operating_data/content"}
FAST_QUERIES = ("operating_data", "settings/boiler", "settings/hot_water")
# slow-changing counters, read every SLOW_EVERY polls
SLOW_QUERIES = ("consumption_data/counter",)
SLOW_EVERY = 10
ENERGY_RESOURCE = "energy/burner_kwh"
POWER_RESOURCE = "operating_data/power_kw"


def clean_value(raw, nonnegative=False):
    try:
        value = float(raw)
    except ValueError:
        return raw
    if abs(value - NOT_CONNECTED) < 1e-6 or (nonnegative and value < 0):
        return ""
    return raw


def as_number(raw):
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    return None if abs(value - NOT_CONNECTED) < 1e-6 else value


class NbeReader:
    def __init__(self, ip, serial, pincode, port, energy_path=None, proxy_factory=Proxy, clock=time.time):
        self._args = (pincode, port, ip, serial)
        self._factory = proxy_factory
        self._clock = clock
        self._proxy = None
        self._cycles = 0
        self._slow = {}
        # True when the last successful poll also read the slow counters
        self.slow_refreshed = False
        self.meter = EnergyMeter(energy_path)

    def _get_proxy(self):
        if self._proxy is None:
            self._proxy = self._factory(*self._args)
        return self._proxy

    def close(self):
        try:
            self.meter.flush()
        except Exception:
            log.warning("Unable to flush energy total", exc_info=True)
        if self._proxy is not None:
            try:
                self._proxy.s.close()
            except Exception:
                pass
        self._proxy = None

    def _query(self, queries):
        items = {}
        proxy = self._get_proxy()
        for query in queries:
            for item in proxy.get(query):
                key, val = item.split("=", 1)
                items[key] = val
        return items

    def discover(self):
        # broadcast discovery by serial number: the controller answers from its current address,
        # so a new DHCP lease can be found without the user typing the IP. Returns the IP or None.
        pincode, port, _ip, serial = self._args
        try:
            proxy = self._factory.discover(pincode, port, serial)
        except Exception as e:
            log.warning("Controller discovery by serial number failed: %s", type(e).__name__)
            return None
        try:
            return proxy.addr[0]
        finally:
            proxy.s.close()

    def read_firmware(self):
        # sw_versions lists newest first: "<date>,<version>,<flag>"
        try:
            return self._get_proxy().get("sw_versions")[0].split(",")[1]
        except Exception as e:
            log.warning("Unable to read controller firmware version: %s", type(e).__name__)
            self.close()
            return None

    def poll(self):
        try:
            raw = self._query(FAST_QUERIES)
        except Exception:
            self.close()
            raise
        if not raw:
            raise ConnectionError("controller returned no data")
        self.slow_refreshed = self._cycles % SLOW_EVERY == 0
        if self.slow_refreshed:
            try:
                self._slow = self._query(SLOW_QUERIES)
            except Exception as e:
                self.close()
                log.warning("Unable to query controller counters: %s", type(e).__name__)
        self._cycles += 1
        raw.update(self._slow)
        kwh = self.meter.update(as_number(raw.get(POWER_RESOURCE)), self._clock())
        raw[ENERGY_RESOURCE] = "%.3f" % kwh
        return raw
