from nbe_blackstar.reader import NbeReader


class _Socket:
    closed = False

    def close(self):
        self.closed = True


class FoundProxy:
    last = None

    def __init__(self, *args):
        raise AssertionError("discovery must not open a direct connection")

    @classmethod
    def discover(cls, password, port, serialnumber):
        proxy = cls.__new__(cls)
        proxy.addr = ("192.168.1.97", port)
        proxy.s = _Socket()
        proxy.args = (password, port, serialnumber)
        FoundProxy.last = proxy
        return proxy


class SilentProxy:
    @classmethod
    def discover(cls, password, port, serialnumber):
        raise TimeoutError("no controller answered")


def test_discover_returns_the_controllers_current_address_and_closes_the_socket():
    reader = NbeReader("192.168.1.98", "39419", "1234", 8483, proxy_factory=FoundProxy)
    assert reader.discover() == "192.168.1.97"
    assert FoundProxy.last.args == ("1234", 8483, "39419")
    assert FoundProxy.last.s.closed


def test_discover_returns_none_when_no_controller_answers():
    reader = NbeReader("192.168.1.98", "39419", "1234", 8483, proxy_factory=SilentProxy)
    assert reader.discover() is None
