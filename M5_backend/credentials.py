"""Current-user Windows Credential Manager integration; no third-party packages."""
import ctypes
from ctypes import wintypes
import os

TARGET = "PE6211/M5/Gemini/team-local"
CRED_TYPE_GENERIC = 1
CRED_PERSIST_LOCAL_MACHINE = 2
ERROR_NOT_FOUND = 1168

class CredentialStoreError(RuntimeError):
    pass

class Credential(ctypes.Structure):
    _fields_ = [
        ("Flags", wintypes.DWORD), ("Type", wintypes.DWORD),
        ("TargetName", wintypes.LPWSTR), ("Comment", wintypes.LPWSTR),
        ("LastWritten", wintypes.FILETIME), ("CredentialBlobSize", wintypes.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
        ("Persist", wintypes.DWORD), ("AttributeCount", wintypes.DWORD),
        ("Attributes", ctypes.c_void_p), ("TargetAlias", wintypes.LPWSTR),
        ("UserName", wintypes.LPWSTR),
    ]

def _api():
    if os.name != "nt":
        raise CredentialStoreError("Windows Credential Manager is unavailable on this OS")
    api = ctypes.WinDLL("Advapi32.dll", use_last_error=True)
    api.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                              ctypes.POINTER(ctypes.POINTER(Credential))]
    api.CredReadW.restype = wintypes.BOOL
    api.CredWriteW.argtypes = [ctypes.POINTER(Credential), wintypes.DWORD]
    api.CredWriteW.restype = wintypes.BOOL
    api.CredFree.argtypes = [ctypes.c_void_p]
    api.CredFree.restype = None
    return api

def read_key():
    """Return the project-specific key or None; never log the secret."""
    api = _api()
    ptr = ctypes.POINTER(Credential)()
    if not api.CredReadW(TARGET, CRED_TYPE_GENERIC, 0, ctypes.byref(ptr)):
        if ctypes.get_last_error() == ERROR_NOT_FOUND:
            return None
        raise CredentialStoreError("Unable to read the Windows credential")
    try:
        c = ptr.contents
        if not c.CredentialBlob or not 1 <= c.CredentialBlobSize <= 2560:
            raise CredentialStoreError("Stored credential has an invalid size")
        try:
            value = ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize).decode("utf-8")
        except UnicodeDecodeError:
            raise CredentialStoreError("Stored credential format is invalid") from None
        return value
    finally:
        api.CredFree(ptr)

def store_key(key):
    """Persist only in this Windows user's local credential set."""
    if not isinstance(key, str) or not key or key != key.strip() or any(c.isspace() for c in key):
        raise CredentialStoreError("Enter a nonempty API key without whitespace")
    blob = key.encode("utf-8")
    if len(blob) > 2560:
        raise CredentialStoreError("API key is too long")
    api = _api()
    buf = (ctypes.c_ubyte * len(blob)).from_buffer_copy(blob)
    credential = Credential(Type=CRED_TYPE_GENERIC, TargetName=TARGET,
        Comment="PE6211 M5 free-tier Gemini project", CredentialBlobSize=len(blob),
        CredentialBlob=ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte)),
        Persist=CRED_PERSIST_LOCAL_MACHINE, UserName="PE6211")
    try:
        if not api.CredWriteW(ctypes.byref(credential), 0):
            raise CredentialStoreError("Windows refused to save the credential")
    finally:
        ctypes.memset(buf, 0, len(blob))
