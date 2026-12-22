ANSI = 1
UTF_16_LE = 2
UTF_16_BE = 3
UTF_8 = 4
UTF_8_BOM = 5

########################################
# Checks bytes for Byte-Order-Mark (BOM), returns BOM type or None
########################################
def _get_bom(data):
    if len(data) >= 3 and data[:3] == b'\xEF\xBB\xBF':
        return UTF_8_BOM
    elif len(data) >= 2:
        if data[:2] == b'\xFF\xFE':
            return UTF_16_LE
        elif data[:2] == b'\xFE\xFF':
            return UTF_16_BE

########################################
# Checks bytes for invalid UTF-8 sequences
# Notice: since ASCII is a UTF-8 subset, function also returns True for pure ASCII data
########################################
def _is_utf8(data):
    data_len = len(data)
    i = -1
    while True:
        i += 1
        if i >= data_len:
            break
        o = data[i]
        if (o < 128):
            continue
        elif o & 224 == 192 and o > 193:
            n = 1
        elif o & 240 == 224:
            n = 2
        elif o & 248 == 240 and o < 245:
            n = 3
        else:
            return False  # invalid UTF-8 sequence
        for c in range(n):
            i += 1
            if i > data_len:
                return False  # invalid UTF-8 sequence
            if data[i] & 192 != 128:
                return False  # invalid UTF-8 sequence
    return True

########################################
# Tries to detect the encoding of the specified bytes
########################################
def detect_encoding(data):
    if len(data) == 0:
        return UTF_8, False
    bom = _get_bom(data)
    if bom:
        return bom, True
    if data[0] == 0:
        return UTF_16_BE, False
    if len(data) > 1 and data[1] == 0:
        return UTF_16_LE, False
    if _is_utf8(data):
        return UTF_8, False
    return ANSI, False
