import threading
import time


class Stopwatch:
    """
    A Stopwatch class with start, stop, pause, resume, and reset functionality.
    Uses threading.Timer for non-blocking elapsed time tracking.
    """

    def __init__(self):
        self._elapsed = 0.0          # Total elapsed time in seconds
        self._start_time = None      # Wall-clock time when last started/resumed
        self._timer = None           # Background threading.Timer (for auto-display, optional)
        self.is_running = False      # True when actively counting

    # ------------------------------------------------------------------ #
    #  Core controls                                                       #
    # ------------------------------------------------------------------ #

    def start(self):
        """Start (or resume) the stopwatch."""
        if self.is_running:
            print("Stopwatch is already running.")
            return
        self._start_time = time.perf_counter()
        self.is_running = True
        print("Stopwatch started.")

    def stop(self):
        """Stop the stopwatch and keep the elapsed time frozen."""
        if not self.is_running:
            print("Stopwatch is not running.")
            return
        self._elapsed += time.perf_counter() - self._start_time
        self._start_time = None
        self.is_running = False
        self._cancel_timer()
        print(f"Stopwatch stopped. Elapsed: {self._format(self._elapsed)}")

    def pause(self):
        """Pause the stopwatch (same as stop, but semantically 'resumable')."""
        if not self.is_running:
            print("Stopwatch is not running.")
            return
        self._elapsed += time.perf_counter() - self._start_time
        self._start_time = None
        self.is_running = False
        self._cancel_timer()
        print(f"Stopwatch paused at {self._format(self._elapsed)}")

    def resume(self):
        """Resume from a paused state."""
        if self.is_running:
            print("Stopwatch is already running.")
            return
        self._start_time = time.perf_counter()
        self.is_running = True
        print(f"Stopwatch resumed from {self._format(self._elapsed)}")

    def reset(self):
        """Reset everything back to zero (stops if running)."""
        self._cancel_timer()
        self._elapsed = 0.0
        self._start_time = None
        self.is_running = False
        print("Stopwatch reset to 0.")

    # ------------------------------------------------------------------ #
    #  Read elapsed time                                                   #
    # ------------------------------------------------------------------ #

    @property
    def elapsed(self) -> float:
        """Return current elapsed time in seconds (live, even while running)."""
        if self.is_running and self._start_time is not None:
            return self._elapsed + (time.perf_counter() - self._start_time)
        return self._elapsed

    def display(self):
        """Print the current elapsed time in HH:MM:SS.mm format."""
        print(f"Elapsed time: {self._format(self.elapsed)}")

    # ------------------------------------------------------------------ #
    #  Optional: auto-display via threading.Timer                         #
    # ------------------------------------------------------------------ #

    def start_auto_display(self, interval: float = 1.0):
        """
        Use threading.Timer to print elapsed time every `interval` seconds.
        Demonstrates threading.Timer integration.
        """
        if not self.is_running:
            print("Start the stopwatch first.")
            return
        self._schedule_display(interval)

    def _schedule_display(self, interval: float):
        """Internal helper: schedule the next auto-display tick."""
        self.display()
        if self.is_running:
            self._timer = threading.Timer(interval, self._schedule_display, args=[interval])
            self._timer.daemon = True
            self._timer.start()

    def _cancel_timer(self):
        """Cancel any pending threading.Timer."""
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None

    # ------------------------------------------------------------------ #
    #  Formatting helper                                                   #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _format(seconds: float) -> str:
        """Convert seconds → HH:MM:SS.mm string."""
        total_ms = int(seconds * 100)
        ms = total_ms % 100
        total_s = total_ms // 100
        ss = total_s % 60
        mm = (total_s // 60) % 60
        hh = total_s // 3600
        return f"{hh:02}:{mm:02}:{ss:02}.{ms:02}"

    def __repr__(self):
        state = "running" if self.is_running else "paused/stopped"
        return f"<Stopwatch [{state}] elapsed={self._format(self.elapsed)}>"


# ------------------------------------------------------------------ #
#  Demo / manual test                                                 #


# if __name__ == "__main__":
#     sw = Stopwatch()

#     print("=== Basic start / stop ===")
#     sw.start()
#     time.sleep(1.5)
#     sw.stop()
#     sw.display()

#     print("\n=== Pause and resume ===")
#     sw.start()
#     time.sleep(1.0)
#     sw.pause()
#     print("(sleeping 1s while paused — time should NOT advance)")
#     time.sleep(1.0)
#     sw.resume()
#     time.sleep(0.5)
#     sw.stop()
#     sw.display()

#     print("\n=== Reset ===")
#     sw.reset()
#     sw.display()

#     print("\n=== Auto-display via threading.Timer (2 ticks) ===")
#     sw.start()
#     sw.start_auto_display(interval=0.5)
#     time.sleep(1.2)
#     sw.stop()

# ------------------------------------------------------------------ #