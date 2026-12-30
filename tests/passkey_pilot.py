"""An ephemeral synthetic observer. This verifier never connects to the panel."""
import json
import sys
import secrets

from webauthn import (
    generate_registration_options, generate_authentication_options, options_to_json,
    verify_registration_response, verify_authentication_response,
)
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria, PublicKeyCredentialDescriptor, UserVerificationRequirement,
)


ORIGIN = "https://observer.example.invalid"
RP = "observer.example.invalid"
REQUIRED = UserVerificationRequirement.REQUIRED


def send(data):
    print(json.dumps(data), flush=True)


def receive():
    return json.loads(input())


registration = generate_registration_options(
    rp_id=RP, rp_name="PVNetwork isolated pilot", user_name="synthetic-observer",
    user_id=secrets.token_bytes(32), authenticator_selection=AuthenticatorSelectionCriteria(user_verification=REQUIRED),
)
send(json.loads(options_to_json(registration)))
registered = verify_registration_response(
    credential=receive(), expected_challenge=registration.challenge, expected_rp_id=RP,
    expected_origin=ORIGIN, require_user_verification=True,
)
for _ in range(2):
    options = generate_authentication_options(rp_id=RP, user_verification=REQUIRED,
                                              allow_credentials=[PublicKeyCredentialDescriptor(id=registered.credential_id)])
    send(json.loads(options_to_json(options)))
    assertion = receive()
    if registered is None or not assertion:
        sys.exit(1)
    authenticated = verify_authentication_response(
        credential=assertion, expected_challenge=options.challenge, expected_origin=ORIGIN,
        expected_rp_id=RP, credential_public_key=registered.credential_public_key,
        credential_current_sign_count=registered.sign_count, require_user_verification=True,
    )
    if authenticated.credential_id != registered.credential_id:
        sys.exit(1)
    registered.sign_count = authenticated.new_sign_count
    # The demo grants only a synthetic read scope. No token is minted.
    send({"scopes": ["users:read"], "verified": True})
registered = None
send({"enrolled": False})
