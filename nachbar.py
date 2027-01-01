"""Wem gehoert eine Verbindung zum lokalen Server? 127.0.0.1 teilen sich alle Konten eines Rechners, antworten soll
MultiChat aber nur Programmen des eigenen. Das Betriebssystem weiss es, darum braucht es kein Kennwort."""
import ctypes
import os
import socket
import struct
import sys

if sys.platform == "win32":
    from ctypes import wintypes as w

    _ip, _k32, _adv = ctypes.WinDLL("iphlpapi"), ctypes.WinDLL("kernel32"), ctypes.WinDLL("advapi32")
    _ip.GetExtendedTcpTable.argtypes = [ctypes.c_void_p, ctypes.POINTER(w.DWORD), w.BOOL, w.ULONG, ctypes.c_int, w.ULONG]
    _k32.OpenProcess.argtypes, _k32.OpenProcess.restype = [w.DWORD, w.BOOL, w.DWORD], w.HANDLE
    _k32.CloseHandle.argtypes = [w.HANDLE]
    _wts = ctypes.WinDLL("wtsapi32")
    _wts.WTSEnumerateProcessesW.argtypes = [w.HANDLE, w.DWORD, w.DWORD, ctypes.c_void_p, ctypes.POINTER(w.DWORD)]
    _wts.WTSFreeMemory.argtypes, _wts.WTSFreeMemory.restype = [ctypes.c_void_p], None
    _adv.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
    _adv.GetTokenInformation.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD)]
    _adv.GetLengthSid.argtypes, _adv.GetLengthSid.restype = [ctypes.c_void_p], w.DWORD

    def _table(family):
        size = w.DWORD(0)
        for _ in range(8):  # zwischen den Aufrufen kann die Liste wachsen
            buf = ctypes.create_string_buffer(size.value or 1)
            st = _ip.GetExtendedTcpTable(buf, ctypes.byref(size), False, family, 5, 0)  # 5: alle, mit Prozessnummer
            if st == 0:
                return buf.raw
            if st != 122:  # ERROR_INSUFFICIENT_BUFFER
                break
            size.value += 4096
        raise OSError("TCP-Liste nicht lesbar")

    def _process(here, there, v6):
        """Prozess, dessen Verbindung von here nach there geht. 0: keiner."""
        raw = _table(23 if v6 else 2)
        count = struct.unpack_from("<I", raw)[0]
        row = struct.Struct("<16sI2s2x16sI2s2xII" if v6 else "<I4s2s2x4s2s2xI")
        pack = lambda a: (socket.inet_pton(socket.AF_INET6 if v6 else socket.AF_INET, a[0]), struct.pack("!H", a[1]))
        want = pack(here) + pack(there)
        for i in range(count):
            r = row.unpack_from(raw, 4 + i * row.size)
            if ((r[0], r[2], r[3], r[5]) if v6 else r[1:5]) == want:
                return r[-1]
        return 0

    def _sid(pid):
        """Konto eines Prozesses. None: Windows verraet es nicht."""
        process, token, size = _k32.OpenProcess(0x1000, False, pid), w.HANDLE(), w.DWORD()  # PROCESS_QUERY_LIMITED_INFORMATION
        if not process:
            return None
        try:
            if not _adv.OpenProcessToken(process, 8, ctypes.byref(token)):  # TOKEN_QUERY
                return None
            try:
                buf = ctypes.create_string_buffer(256)
                if not _adv.GetTokenInformation(token, 1, buf, len(buf), ctypes.byref(size)):  # TokenUser
                    return None
                sid = ctypes.cast(buf, ctypes.POINTER(ctypes.c_void_p))[0]
                return ctypes.string_at(sid, _adv.GetLengthSid(sid))
            finally:
                _k32.CloseHandle(token)
        finally:
            _k32.CloseHandle(process)

    class _Entry(ctypes.Structure):
        _fields_ = [("session", w.DWORD), ("pid", w.DWORD), ("name", ctypes.c_void_p), ("sid", ctypes.c_void_p)]

    def _session(pid):
        """Windows-Sitzung eines Prozesses, aus der Liste aller. Dafuer braucht es keine Rechte an ihm."""
        rows, count = ctypes.POINTER(_Entry)(), w.DWORD()
        if not _wts.WTSEnumerateProcessesW(None, 0, 1, ctypes.byref(rows), ctypes.byref(count)):
            return None
        try:
            return next((rows[i].session for i in range(count.value) if rows[i].pid == pid), None)
        finally:
            _wts.WTSFreeMemory(rows)

    def own_process(pid):
        if not pid:
            return False
        sid = _sid(pid)
        if sid is not None:
            return sid == _sid(os.getpid())
        # Laeuft OBS als Administrator, darf MultiChat dessen Konto nicht lesen. Dann zaehlt die Windows-Sitzung: Jedes
        # angemeldete Konto hat eine eigene, und in eine fremde kommt man ohne Adminrechte nicht.
        mine = _session(os.getpid())
        return mine is not None and _session(pid) == mine

    def own(client, server):
        """client und server: (Adresse, Port) der beiden Enden."""
        return own_process(_process(client, server, ":" in client[0]))
else:
    def _hex(address):
        """So steht eine Adresse in /proc/net/tcp: je vier Bytes in der Reihenfolge des Prozessors."""
        host, port = address[:2]
        raw = socket.inet_pton(socket.AF_INET6 if ":" in host else socket.AF_INET, host)
        return "".join("%08X" % x for x in struct.unpack(f"={len(raw) // 4}I", raw)) + ":%04X" % port

    def owner(client, server):
        """Nummer des Kontos, None wenn es die Verbindung nicht gibt."""
        ways = [("tcp6" if ":" in client[0] else "tcp", client, server)]
        if ":" not in client[0]:  # manche Programme sprechen IPv4 ueber einen IPv6-Anschluss
            ways.append(("tcp6", ("::ffff:" + client[0], client[1]), ("::ffff:" + server[0], server[1])))
        for name, a, b in ways:
            want = [_hex(a), _hex(b)]
            try:
                with open("/proc/net/" + name, encoding="ascii") as f:
                    for line in f:
                        part = line.split()
                        if part[1:3] == want:
                            return int(part[7])
            except FileNotFoundError:  # ohne IPv6
                pass
        return None

    def own(client, server):
        return owner(client, server) == os.getuid()
