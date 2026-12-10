"""Parse and display APM alert identifiers entered at an interactive prompt."""

from typing import List

from rich.text import Text

APM_IDENTIFIER_QUOTING_HELP = (
    "Wrap an identifier that contains a comma in double quotes "
    "(e.g., '\"Appointment, Menu lookup\",latency'). "
    'Inside quotes, write a double quote as "".'
)

APM_IDENTIFIER_FORMAT_ERROR = (
    "Could not read the alert identifiers. Check that each quoted identifier "
    "starts and ends with a double quote and is followed by a comma or the end "
    "of the line. " + APM_IDENTIFIER_QUOTING_HELP
)

APM_IDENTIFIER_INNER_QUOTE_ERROR = (
    "An identifier that contains a double quote must be wrapped in double "
    'quotes, with the inner quote written twice. For example, enter 5" pipe '
    'as "5"" pipe".'
)

# Attempts allowed for empty or malformed identifier input before giving up.
APM_IDENTIFIER_MAX_ATTEMPTS = 2


class ApmIdentifierFormatError(ValueError):
    """Raised when alert identifier input has malformed quoting."""


def parse_apm_identifiers(raw: str) -> List[str]:
    """Split comma-separated identifiers, keeping commas inside double quotes.

    '"Scheduling 7 - X1 - Appointment, Menu lookup", latency' gives two
    identifiers. Inside quotes, "" is a literal double quote. Leading and
    trailing whitespace (including line breaks) is removed, also inside quotes,
    and empty identifiers are dropped, as before quoting was supported. A
    double quote can only start an identifier, so malformed quoting
    raises ApmIdentifierFormatError instead of silently changing an identifier.
    """
    identifiers: List[str] = []
    position, length = 0, len(raw)
    while True:
        while position < length and raw[position].isspace():
            position += 1

        if position < length and raw[position] == '"':
            position += 1
            characters: List[str] = []
            while True:
                if position >= length:
                    raise ApmIdentifierFormatError(APM_IDENTIFIER_FORMAT_ERROR)
                if raw[position] == '"':
                    if raw.startswith('""', position):
                        characters.append('"')
                        position += 2
                        continue
                    position += 1
                    break
                characters.append(raw[position])
                position += 1
            while position < length and raw[position].isspace():
                position += 1
            if position < length and raw[position] != ",":
                raise ApmIdentifierFormatError(APM_IDENTIFIER_FORMAT_ERROR)
            identifier = "".join(characters)
        else:
            comma = raw.find(",", position)
            end = length if comma == -1 else comma
            identifier = raw[position:end]
            if '"' in identifier:
                raise ApmIdentifierFormatError(APM_IDENTIFIER_INNER_QUOTE_ERROR)
            position = end

        identifiers.append(identifier.strip())
        if position >= length:
            break
        position += 1  # skip the comma

    return [identifier for identifier in identifiers if identifier]


def format_apm_identifiers(heading: str, identifiers: List[str]) -> Text:
    """Return a heading and the identifiers as a numbered list.

    The result is plain Rich Text, so identifiers print exactly as entered:
    Rich markup such as [bold] and emoji codes such as :smile: are not applied.
    """
    lines = [heading] + [
        f"  {number}. {identifier}"
        for number, identifier in enumerate(identifiers, start=1)
    ]
    return Text("\n".join(lines))
