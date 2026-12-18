from decimal import Decimal, ROUND_CEILING


INPUT_PRICE = Decimal("0.30")

OUTPUT_PRICE = Decimal("2.50")

SUPPORTED_MODEL = "gemini-3.5-flash-lite"


def calculate_usage_micro_usd(
    usage: dict,
) -> int | None:

    if not isinstance(usage, dict):
        return None

    input_tokens = usage.get(
        "promptTokenCount"
    )

    total_tokens = usage.get(
        "totalTokenCount"
    )

    if (
        type(input_tokens) is not int
        or type(total_tokens) is not int
        or input_tokens <= 0
        or total_tokens < input_tokens
    ):
        return None

    # Includes generated and thinking tokens.
    output_tokens = total_tokens - input_tokens

    cost = (
        Decimal(input_tokens) * INPUT_PRICE
        + Decimal(output_tokens) * OUTPUT_PRICE
    )

    return int(
        cost.to_integral_value(
            rounding=ROUND_CEILING
        )
    )