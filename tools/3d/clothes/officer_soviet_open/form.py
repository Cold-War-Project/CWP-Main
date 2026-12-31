"""The Soviet officer's open tunic of 1969 has the western tunic's cut."""
from base import common

common(globals(), of="officer_west", DART=lambda d: ((7.4, 123.0),) + d)      # there is no breast pocket: it starts under the ribbons
