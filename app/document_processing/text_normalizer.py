import re
import unicodedata
from typing import Literal

NormalizationForm = Literal["NFC", "NFD", "NFKC", "NFKD"]

# Every line-break variant (CRLF, CR, VT, FF, separators, NEL, U+2028/2029).
_LINE_BREAKS = re.compile(r"\r\n|[\r\x0b\x0c\x1c\x1d\x1e\x85  ]")

# Control chars except \n and \t (NUL is rejected by PostgreSQL).
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0e-\x1f\x7f-\x9f]")

# BOM, soft hyphen, word joiner. ZWJ/ZWNJ are kept: some scripts need them.
_INVISIBLE_CHARS = re.compile(r"[﻿­⁠]")

# Any whitespace except newline.
_HORIZONTAL_WHITESPACE = re.compile(r"[^\S\n]+")

_MANY_NEWLINES = re.compile(r"\n{3,}")


class TextNormalizer:
    @classmethod
    def normalize(
        cls,
        text: str,
        form: NormalizationForm = "NFKC",
        keep_zero_width_space: bool = False,
    ) -> str:
        # Unicode normalization (NFKC folds ligatures, full-width, nbsp).
        text = unicodedata.normalize(form, text)

        # All line breaks -> "\n".
        text = _LINE_BREAKS.sub("\n", text)

        # Drop control characters.
        text = _CONTROL_CHARS.sub("", text)

        # Drop invisible characters (keep U+200B for Thai/Khmer/Lao if asked).
        text = _INVISIBLE_CHARS.sub("", text)
        if not keep_zero_width_space:
            text = text.replace("​", "")

        # Collapse runs of spaces/tabs/Unicode spaces into one space.
        text = _HORIZONTAL_WHITESPACE.sub(" ", text)

        # Strip each line.
        text = "\n".join(line.strip() for line in text.split("\n"))

        # At most one blank line in a row.
        text = _MANY_NEWLINES.sub("\n\n", text)

        return text.strip()