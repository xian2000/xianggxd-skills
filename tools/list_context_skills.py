"""List installed skills by invocation mode and origin. Accepts --json."""
import sys

from build_catalog import build, show

if __name__ == "__main__":
    show(build(), "--json" in sys.argv)
