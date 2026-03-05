"""py2app build config for Port Manager."""

from setuptools import setup

APP = ["port_manager.py"]
OPTIONS = {
    "argv_emulation": False,
    "plist": {
        "CFBundleName": "Port Manager",
        "CFBundleShortVersionString": "1.0.0",
        "LSUIElement": True,  # hide from Dock (menu bar only)
    },
    "packages": ["rumps"],
}

setup(
    app=APP,
    name="Port Manager",
    options={"py2app": OPTIONS},
    setup_requires=["py2app"],
)
