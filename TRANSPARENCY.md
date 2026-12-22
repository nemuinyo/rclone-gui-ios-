# Transparence — « 0 appel maison » (Glass Engine)

Tsubame Cloud (fork non officiel, gratuit et déverrouillé) ne téléphone à
aucun serveur de l’éditeur du fork. Cette page explique comment le vérifier.
Version publique : [`docs/transparency.html`](docs/transparency.html).

## Ce que l’app contacte (et rien d’autre)

| Destination | Pourquoi | Catégorie |
|---|---|---|
| Vos remotes cloud (S3, Drive, B2, SFTP…) | Cœur de l’app, via rclone, TLS | vos remotes |
| Endpoints OAuth des fournisseurs (`accounts.google.com`, `login.microsoftonline.com`…) | Ajout d’un remote — PKCE, session web éphémère, **sans broker** (`OAuthBrokerService.swift`) | fournisseurs |
| Apple (`apps.apple.com`, iCloud KVS, services système) | Fonctions système ; le fork n’exige aucun achat ni abonnement | Apple |
| `127.0.0.1` | Pont rclone loopback (`RcloneStreamingService`) — ne quitte pas l’appareil | sur l’appareil |

**Absents :** aucun SDK analytics/crash/pub, pas de push distant (aucun
`registerForRemoteNotifications`, pas d’APNs/device token), pas de serveur
dorsal, pas de serveur de licence ni de vérification d’abonnement. Le fork
désactive le paywall (`ForkConfig.freeUnlocked`) et ne contacte aucun domaine
de l’éditeur pour fonctionner.

## Moniteur in-app

`Rclone GUI/Core/GlassEngine.swift` :
- `GlassEngine` (pur, `nonisolated`) : allowlist dérivée de
  `BackendOverrides.oauthConfigs`, `classify(host:)` (fail-closed → `.home`),
  denylists, `verdict()`.
- `GlassEngineMonitor` (`@MainActor`, `ObservableObject`) : bus passif,
  `record(host:purpose:)` non bloquant appelé depuis les call-sites (OAuth
  token/authorize, pont loopback).

Écran : Réglages → **Transparence** (`Rclone GUI/Views/Settings/GlassEngineView.swift`).

## Vérifier soi-même

**Au proxy** — routez l’app via mitmproxy/Charles/Proxyman : on ne voit que
remotes + OAuth fournisseurs + Apple + loopback. Aucun serveur de licence,
analytics ou domaine de l’éditeur du fork.

**Garde source (rapide, en CI sur chaque commit) :**

```bash
./scripts/verify-no-phone-home.sh
```

**Build reproductible du framework natif rclone :**

```bash
./scripts/build-rclone.sh          # rclone v1.74.3 + gomobile épinglés, -trimpath, -buildid=
./scripts/verify-reproducible.sh   # compare aux empreintes commitées + garde source
```

Manifeste : `Frameworks/RcloneKit.xcframework.sha256`. Régénération mainteneur :
`./scripts/verify-reproducible.sh --record` après un build propre.

Toolchain de référence : Xcode 27.0 (`.xcode-version`), Go 1.26, rclone v1.74.3.

> Honnêteté : librclone (Go) fait son réseau vers *vos* remotes hors du moniteur
> URLSession. On le **déclare** depuis `config/dump` plutôt que de le simuler ; il
> reste vérifiable au proxy.

## Périmètre du fork

Tsubame Cloud reprend le moteur de transparence du projet amont
[`VitalysRDT/rclone-gui-ios`](https://github.com/VitalysRDT/rclone-gui-ios)
et en retire les mécanismes de licence/abonnement. Les identifiants de bundle,
l’App Group, le Keychain et la configuration StoreKit sont propres au fork
(voir `fork/brand.json` et [NOTICE.md](NOTICE.md)).
