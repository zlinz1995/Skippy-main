import argparse
import json

from identity_recovery.recovery.recovery_engine import process_recovery_request


def _parse_identity_cli(identity_pairs, identity_json):
    identity_state = {}

    if identity_json:
        payload = json.loads(identity_json)
        if not isinstance(payload, dict):
            raise ValueError("--identity-json must decode to an object")
        identity_state.update(payload)

    for pair in identity_pairs or []:
        if "=" not in pair:
            raise ValueError(
                f"Invalid identity argument '{pair}'. Expected key=value format."
            )
        key, value = pair.split("=", 1)
        identity_state[key.strip()] = value.strip()

    return identity_state or None


def main():
    parser = argparse.ArgumentParser(
        description="Optimal Account Recovery and Support Platform"
    )

    parser.add_argument("account_id", help="Account identifier for the support case")
    parser.add_argument(
        "--issue",
        "-i",
        help="Recovery or support issue type",
        default="general_support",
    )
    parser.add_argument(
        "--description",
        "-d",
        help="Additional support context",
        default="",
    )
    parser.add_argument(
        "--factor",
        "-f",
        action="append",
        default=[],
        dest="available_factors",
        help="Available verification factor; repeat for multiple values",
    )
    parser.add_argument(
        "--identity",
        action="append",
        default=[],
        help="Identity signal as key=value; repeat for multiple values",
    )
    parser.add_argument(
        "--identity-json",
        help="Identity signal payload as a JSON object",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=3,
        help="Number of ranked candidates to include in the output",
    )

    args = parser.parse_args()
    identity_state = _parse_identity_cli(args.identity, args.identity_json)

    print("Identity Recovery Platform v1.0")
    print("------------------------------")
    print(f"Account: {args.account_id}")
    print(f"Issue type: {args.issue}")
    print(f"Available factors: {args.available_factors}")
    if identity_state:
        print(f"Identity signals provided: {sorted(identity_state)}")
    print("Generating recovery plan...\n")

    result = process_recovery_request(
        account_id=args.account_id,
        issue_type=args.issue,
        issue_description=args.description,
        available_factors=args.available_factors,
        identity_state=identity_state,
        top_n=args.top_n,
    )

    print("Recovery result:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
