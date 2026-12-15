from toolset_registry.registration import Registration
from game_kit_probe import GameKitProbe

_registration = Registration([GameKitProbe])
_registration.register()
