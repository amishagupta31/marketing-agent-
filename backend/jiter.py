"""Pure-Python jiter stub — replaces the blocked compiled DLL on this machine."""
import json as _json

def from_json(data, *, allow_inf_nan=True, cache_mode=True, partial_mode=False,
              catch_duplicate_keys=False, float_mode="float"):
    if isinstance(data, (bytes, bytearray)):
        data = data.decode()
    return _json.loads(data)

def cache_str(s):
    return s

def cache_clear():
    pass

def cache_usage():
    return 0

def python_parse(data, *, allow_inf_nan=True, cache_mode=True):
    return data
