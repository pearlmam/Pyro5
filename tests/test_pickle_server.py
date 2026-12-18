# -*- coding: utf-8 -*-

from Pyro5 import config
import Pyro5.api
from support import PickleObject

host = "localhost"
port = 44444
name = "pickleObject"

config.PICKLE_ENABLE = True
config.SERIALIZER = "pickle"


def special_string_converter(data):
    return type(data)(f"{data}_PICKLED")

Pyro5.api.register_pickle_loads_hook("SpecialString", special_string_converter)

def test_ssl():
    config.SSL = True
    config.SSL_REQUIRECLIENTCERT = True   # enable 2-way ssl
    config.SSL_SERVERCERT = "../certs/server_cert.pem"
    config.SSL_SERVERKEY = "../certs/server_key.pem"
    config.SSL_CACERTS = "../certs/client_cert.pem"

if __name__ == "__main__":
    # test_ssl()

    Pyro5.api.serve({PickleObject:name},host=host, port=port, use_ns=False)
    