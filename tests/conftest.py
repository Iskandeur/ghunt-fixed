"""Tests run on simulated Google responses: no network, no account.

Third-party packages that are not installed (image hashing, protobuf, scraping
helpers...) are replaced by empty stub modules before ghunt is imported, so the
parser tests run in a bare Python environment too. Installed packages are used
as they are.
"""
import importlib
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

_STUB_ATTRS = {"autoslot": {"Slots": object}}


def _import_ghunt_with_stubs():
    for _ in range(40):
        try:
            for name in ("ghunt.parsers.people", "ghunt.apis.peoplepa"):
                importlib.import_module(name)
            return
        except ModuleNotFoundError as e:
            missing = (e.name or "").split(".")[0]
            if not missing or missing == "ghunt":
                raise
            mod = types.ModuleType(missing)
            for k, v in _STUB_ATTRS.get(missing, {}).items():
                setattr(mod, k, v)
            sys.modules[missing] = mod
        except ImportError as e:
            # "cannot import name X from <stub>": give the stub a permissive attribute
            msg = str(e)
            if "cannot import name" in msg and "from '" in msg:
                attr = msg.split("'")[1]
                modname = msg.split("from '")[1].split("'")[0]
                setattr(sys.modules[modname], attr, type(attr, (), {}))
            else:
                raise


_import_ghunt_with_stubs()
