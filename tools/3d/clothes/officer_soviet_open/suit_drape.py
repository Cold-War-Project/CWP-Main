"""The open tunic laid on the standing figure: as the western one, whose cut it has. Step 1; its result may also be copied from there."""
from base import common

common(globals(), of="officer_west")

if __name__ == "__main__":
    import suit_drape                                                # so that the pickle names the modules, not __main__
    suit_drape.main()
