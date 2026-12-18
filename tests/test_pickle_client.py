# -*- coding: utf-8 -*-

from Pyro5 import config
import Pyro5.api

from test_pickle_server import host, port,name
from support import PickleObject,SpecialString


config.PICKLE_ENABLE = True
config.SERIALIZER = "pickle"

def apply_expected_hook(data, target=SpecialString, suffix="_PICKLED"):
    if isinstance(data, dict):
        return {
            apply_expected_hook(k, target, suffix): apply_expected_hook(v, target, suffix)
            for k, v in data.items()
        }
    if isinstance(data, (list, tuple, set)):
        return type(data)(apply_expected_hook(item, target, suffix) for item in data)
    if isinstance(data, target):
        return type(data)(f"{data}{suffix}")
    return data


class TestPickle:
    
    def test_enable(self):
        config.PICKLE_ENABLE = False
        config.SERIALIZER = 'pickle'
        uri = "PYRO:%s@%s:%s"%(name,host,port)
        testObject = Pyro5.api.Proxy(uri=uri)
        result = testObject.gen_data()
        print(result)
        
    def test_ssl(self):
        
        config.SSL = True
        config.SSL_CACERTS = "../certs/server_cert.pem"    # to make ssl accept the self-signed server cert
        config.SSL_CLIENTCERT = "../certs/client_cert.pem"
        config.SSL_CLIENTKEY = "../certs/client_key.pem"
        uri = "PYRO:%s@%s:%s"%(name,host,port)
        testObject = Pyro5.api.Proxy(uri=uri)
        result = testObject.gen_data()
        print(result)
        
        pass
    
    def test_object(self):
        localObject = PickleObject()
        uri = "PYRO:%s@%s:%s"%(name,host,port)
        proxyObject = Pyro5.api.Proxy(uri=uri)
        
        localData = localObject.gen_list()
        proxyData = proxyObject.gen_list()
        assert proxyData == localData
        
        localData = localObject.gen_path()
        proxyData = proxyObject.gen_path()
        assert proxyData == localData
        
        localData = localObject.gen_class()
        proxyData = proxyObject.gen_class()
        assert proxyData == localData

        localData = localObject.gen_instance()
        proxyData = proxyObject.gen_instance()
        assert isinstance(proxyData,(localData.__class__,))
        
        #### test hooks
        localData = localObject.gen_special_string()
        proxyData = proxyObject.gen_special_string()
        assert proxyData == (localData + "_PICKLED")
        
        localData = localObject.gen_nested_special_string_vals()
        localData = apply_expected_hook(localData)
        proxyData = proxyObject.gen_nested_special_string_vals()
        assert proxyData == localData
        
        localData = localObject.gen_nested_special_string_keys()
        localData = apply_expected_hook(localData)
        proxyData = proxyObject.gen_nested_special_string_keys()
        assert proxyData == localData
        
        
        
        
# import Pyro5.api
# Pyro5.api.serve({TestObject:name},host=host, port=port, use_ns=False)

if __name__ == "__main__":
    test = TestPickle()
    # test.test_enable()
    data = test.test_object()
    # test.test_ssl()
    
    