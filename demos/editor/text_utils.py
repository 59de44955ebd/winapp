EOL_CRLF = 1
EOL_LF = 2
EOL_CR = 3

EOL_MODES = {
    EOL_CRLF:   '\r\n',
    EOL_LF:     '\n',
    EOL_CR:     '\r',
}

EOL_MODE_NAMES = {
    EOL_CRLF:   'Windows (CRLF)',
    EOL_LF:     'Unix (LF)',
    EOL_CR:     'Macintosh (CR)',
}

########################################
# Tries to detect the EOL mode of given bytes
########################################
def detect_eol(data):
    if b'\n' in data and not b'\r' in data:
        return EOL_LF
    if b'\r' in data and not b'\n' in data:
        return EOL_CR
    return EOL_CRLF

ENCODING_ANSI = 1
ENCODING_UTF16_LE = 2
ENCODING_UTF16_BE = 3
ENCODING_UTF8 = 4
ENCODING_UTF8_BOM = 5

ENCODINGS = {
    ENCODING_ANSI:      'ansi',
    ENCODING_UTF16_LE:  'utf-16-le',
    ENCODING_UTF16_BE:  'utf-16-be',
    ENCODING_UTF8:      'utf-8',
    ENCODING_UTF8_BOM:  'utf-8-sig',
}

ENCODING_NAMES = {
    ENCODING_ANSI:      'ANSI',
    ENCODING_UTF16_LE:  'UTF-16 LE',
    ENCODING_UTF16_BE:  'UTF-16 BE',
    ENCODING_UTF8:      'UTF-8',
    ENCODING_UTF8_BOM:  'UTF-8 BOM',
}

########################################
# Checks bytes for Byte-Order-Mark (BOM), returns BOM type or None
########################################
def get_bom(data):
    if len(data) >= 3 and data[:3] == b'\xEF\xBB\xBF':
        return ENCODING_UTF8_BOM
    elif len(data) >= 2:
        if data[:2] == b'\xFF\xFE':
            return ENCODING_UTF16_LE
        elif data[:2] == b'\xFE\xFF':
            return ENCODING_UTF16_BE

########################################
# Checks bytes for invalid UTF-8 sequences
# Notice: since ASCII is a UTF-8 subset, function also returns True for pure ASCII data
########################################
def is_utf8(data):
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
        return ENCODING_UTF8
    bom = get_bom(data)
    if bom:
        return bom
    elif data[0] == 0:
        return ENCODING_UTF16_BE
    elif len(data) > 1 and data[1] == 0:
        return ENCODING_UTF16_LE
    elif is_utf8(data):
        return ENCODING_UTF8
    return ENCODING_ANSI
