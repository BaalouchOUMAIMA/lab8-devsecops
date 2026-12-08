"""Lab 8 (partie B) - Simuler localement les jetons OIDC de GitHub Actions.

Génère une paire de clés (jouant le rôle de GitHub) et 4 jetons signés :
  ok      : bon dépôt, branche main, bonne audience
  branche : bon dépôt mais branche feature-x
  fork    : dépôt d'un attaquant (fork)
  audience: jeton émis pour une autre audience
Les jetons sont valables 1 heure (relancer le script ensuite).
Sorties : github_pub.pem (clé publique à donner à Vault) et jetons/<nom>.jwt
"""
import os
import time

import jwt  # PyJWT
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

OWNER, REPO = "uct-iam", "uct-iam/lab8"
key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
with open("github_pub.pem", "wb") as f:
    f.write(key.public_key().public_bytes(serialization.Encoding.PEM,
                                          serialization.PublicFormat.SubjectPublicKeyInfo))


def token(repository, ref, aud=f"https://github.com/{OWNER}"):
    now = int(time.time())
    claims = {"iss": "https://token.actions.githubusercontent.com", "aud": aud,
              "sub": f"repo:{repository}:ref:{ref}", "repository": repository, "ref": ref,
              "actor": "etudiant1", "workflow": "deploiement-sans-secret",
              "iat": now, "nbf": now, "exp": now + 3600}  # valables 1 h
    return jwt.encode(claims, key, algorithm="RS256", headers={"kid": "lab"})


os.makedirs("jetons", exist_ok=True)
for name, tok in {"ok": token(REPO, "refs/heads/main"),
                  "branche": token(REPO, "refs/heads/feature-x"),
                  "fork": token("pirate/lab8", "refs/heads/main"),
                  "audience": token(REPO, "refs/heads/main", "https://github.com/pirate")}.items():
    with open(f"jetons/{name}.jwt", "w") as f:
        f.write(tok)
    print(f"jetons/{name}.jwt")
print("github_pub.pem écrit")
