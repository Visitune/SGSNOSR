# -*- coding: utf-8 -*-
"""Client HTTP partagé par tous les connecteurs SGS SHAMAR.

- User-Agent et timeout communs (politesse réseau, PRD §7).
- Vérification TLS TOUJOURS active. Certains sites publics tunisiens
  (innorpi.tn, insspa.tn) n'envoient pas leur certificat intermédiaire :
  on complète la chaîne avec l'intermédiaire PUBLIC fourni dans
  certs/extra_intermediates.pem (même principe que la récupération AIA
  des navigateurs). On ne désactive jamais la vérification.
"""
import os
import tempfile

import certifi
import requests

from config_sources import TIMEOUT, USER_AGENT

HERE = os.path.dirname(os.path.abspath(__file__))
EXTRA_CERTS = os.path.join(HERE, "certs", "extra_intermediates.pem")

_bundle_path: str | None = None


def ca_bundle() -> str:
    """Bundle = racines certifi + intermédiaires publics manquants côté serveur."""
    global _bundle_path
    if _bundle_path and os.path.exists(_bundle_path):
        return _bundle_path
    with open(certifi.where(), encoding="utf-8") as fh:
        roots = fh.read()
    with open(EXTRA_CERTS, encoding="utf-8") as fh:
        extra = fh.read()
    fd, path = tempfile.mkstemp(prefix="nosr-ca-", suffix=".pem")
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        out.write(roots + "\n" + extra)
    _bundle_path = path
    return path


def get(url: str, accept: str = "text/html,application/xhtml+xml,*/*", **kwargs) -> requests.Response:
    """GET avec UA commun, timeout et vérification TLS (bundle étendu)."""
    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    headers.update(kwargs.pop("headers", {}))
    r = requests.get(url, headers=headers, timeout=kwargs.pop("timeout", TIMEOUT),
                     allow_redirects=True, verify=ca_bundle(), **kwargs)
    r.raise_for_status()
    # Sites TN souvent sans charset déclaré → éviter le latin-1 par défaut de requests
    if (r.encoding or "").lower() in ("", "iso-8859-1"):
        r.encoding = r.apparent_encoding or "utf-8"
    return r
