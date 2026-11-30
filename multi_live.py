"""Experimental two-camera live admission; ordinary operations stay exclusive."""
import threading


class MultiLiveGate:
    """Share the existing process and disk leases between at most two cameras.

    The first session owns the ordinary module semaphore and hub context;
    the last session releases both. No background command can enter between
    sessions. The caller is responsible for resolving a stable camera identity on the server.
    """

    def __init__(self, slot, hub_factory, on_first=lambda: None,
                 on_last=lambda: None):
        self._slot = slot
        self._hub_factory = hub_factory
        self._on_first = on_first
        self._on_last = on_last
        self._lock = threading.Lock()
        self._sessions = {}
        self._hub = None

    def acquire(self, session_id, camera_id):
        """Compatibility boolean interface."""
        return self.try_acquire(session_id, camera_id) is None

    def try_acquire(self, session_id, camera_id):
        """Return None on admission, otherwise a specific refusal reason."""
        if not session_id or not camera_id:
            return "invalid camera or session identity"
        with self._lock:
            if session_id in self._sessions:
                return "duplicate session"
            if camera_id in self._sessions.values():
                return "camera already has an active session"
            if len(self._sessions) >= 2:
                return "maximum two active cameras"
            if not self._sessions:
                if not self._slot.acquire(blocking=False):
                    return "another operation holds the module lease"
                hub = None
                entered = False
                try:
                    hub = self._hub_factory()
                    hub.__enter__()
                    entered = True
                    self._on_first()
                except BaseException:
                    try:
                        if entered:
                            hub.__exit__(None, None, None)
                    finally:
                        self._slot.release()
                    raise
                self._hub = hub
            self._sessions[session_id] = camera_id
            return None

    def release(self, session_id):
        with self._lock:
            if session_id not in self._sessions:
                return False
            del self._sessions[session_id]
            if not self._sessions:
                hub, self._hub = self._hub, None
                try:
                    hub.__exit__(None, None, None)
                finally:
                    try:
                        self._on_last()
                    finally:
                        self._slot.release()
            return True
