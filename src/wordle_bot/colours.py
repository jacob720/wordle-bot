from enum import Enum


class Colour(Enum):
    GREEN = 0
    YELLOW = 1
    GREY = 2


COLOUR_TO_CODE = {
    Colour.GREEN: "\033[32m",
    Colour.YELLOW: "\033[33m",
    Colour.GREY: "",
}
