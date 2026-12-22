from ctypes import byref, cast, sizeof, POINTER, create_unicode_buffer
from ctypes.wintypes import BYTE, DWORD, LPWSTR, HKEY

from winapp.dlls import advapi32
from winapp.const import HKEY_CURRENT_USER, ERROR_SUCCESS, ERROR_NO_MORE_ITEMS, REG_DWORD, REG_SZ

MAX_VALUE_NAME_LEN = 64
MAX_DATA_LEN = 1024

########################################
# Load from registry
########################################
def settings_load_reg(company, productname):
    settings_dict = {}
    hkey = HKEY()
    if advapi32.RegOpenKeyW(HKEY_CURRENT_USER, f'Software\\{company}\\{productname}' , byref(hkey)) != ERROR_SUCCESS:
        return settings_dict
    value_name = create_unicode_buffer(MAX_VALUE_NAME_LEN)
    data = (BYTE * MAX_DATA_LEN)()
    data_type = DWORD()
    i = 0
    while True:
        res = advapi32.RegEnumValueW(
            hkey,
            i,
            value_name,
            byref(DWORD(MAX_VALUE_NAME_LEN)),
            None,
            byref(data_type),
            data,
            byref(DWORD(MAX_DATA_LEN))
        )
        if res not in (ERROR_SUCCESS, ERROR_NO_MORE_ITEMS):
            break
        if data_type.value == REG_DWORD:
            settings_dict[value_name.value] = cast(data, POINTER(DWORD)).contents.value
        elif data_type.value == REG_SZ:
            settings_dict[value_name.value] = cast(data, LPWSTR).value
        if res == ERROR_NO_MORE_ITEMS:
            break
        i += 1
    advapi32.RegCloseKey(hkey)
    return settings_dict

########################################
# Save to registry
########################################
def settings_save_reg(company, productname, settings_dict):
    hkey = HKEY()
    if advapi32.RegOpenKeyW(HKEY_CURRENT_USER, f'Software\\{company}\\{productname}' , byref(hkey)) != ERROR_SUCCESS:
        advapi32.RegCreateKeyW(HKEY_CURRENT_USER, f'Software\\{company}\\{productname}' , byref(hkey))
        advapi32.RegCloseKey(hkey)
    if advapi32.RegOpenKeyW(HKEY_CURRENT_USER, f'Software\\{company}\\{productname}' , byref(hkey)) != ERROR_SUCCESS:
        return False
    dwsize = sizeof(DWORD)
    for k, v in settings_dict.items():
        if type(v) == bool:
            v = int(v)
            advapi32.RegSetValueExW(hkey, k, 0, REG_DWORD, byref(DWORD(v)), dwsize)
        elif type(v) == int:
            advapi32.RegSetValueExW(hkey, k, 0, REG_DWORD, byref(DWORD(v)), dwsize)
        elif type(v) == str:
            buf = create_unicode_buffer(v)
            advapi32.RegSetValueExW(hkey, k, 0, REG_SZ, buf, sizeof(buf))
        elif type(v) == tuple or  type(v) == list:
            buf = create_unicode_buffer(str(v))
            advapi32.RegSetValueExW(hkey, k, 0, REG_SZ, buf, sizeof(buf))
    advapi32.RegCloseKey(hkey)
    return True

def settings_load_file(configfile):
    try:
        with open(configfile, 'r') as f:
            return eval(f.read())
    except:
        return {}

def settings_save_file(configfile, settings_dict):
    with open(configfile, 'w') as f:
        f.write(str(settings_dict))
