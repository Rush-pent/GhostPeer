
<div align="center">

![GhostPeer Banner](assets/banner.png)

# GhostPeer

</div>



# GhostPeer

**Private conversations. Temporary sessions. No chat history.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

---

## Overview

GhostPeer is a lightweight peer-to-peer messaging application written in Python, designed for private and temporary text conversations between two users.

The project focuses on encrypted communication, ephemeral sessions, decentralized networking, and privacy-conscious software design.

No accounts. No central messaging server. No persistent chat history.

## Features

- Direct peer-to-peer communication
- End-to-end encryption design
- Temporary communication sessions
- Session-specific cryptographic keys
- In-memory message handling
- No account registration
- No centralized user database
- Two participants per session
- Linux and Windows support as a design goal
- Open-source architecture

## Security Architecture

GhostPeer is designed around the following cryptographic technologies:

| Technology | Purpose |
|------------|---------|
| X25519 | Ephemeral key exchange |
| HKDF | Cryptographic key derivation |
| AES | Message encryption |
| Secure randomness | Session key generation |
| RAM-only sessions | Temporary data handling |

Cryptographic keys are intended to be generated for each session and discarded when the session terminates.

## How It Works

```text
+----------------+                       +----------------+
|     Peer 1     |                       |     Peer 2     |
|                |                       |                |
|  Session Key   |<--- Key Exchange ---->|  Session Key   |
|                |                       |                |
|   Encryption   |<-- Encrypted Data --->|   Encryption   |
|                |                       |                |
|  RAM Storage   |                       |  RAM Storage   |
+----------------+                       +----------------+

              No Central Messaging Server
```

## Project Structure

```text
GhostPeer/
├── assets/
├── ghostpeer/
├── main.py
├── .gitignore
├── LICENSE
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Rush-pent/GhostPeer.git
```

Enter the project directory:

```bash
cd GhostPeer
```

Install the required Python dependencies before running the application.

## Usage

### Linux

```bash
python3 main.py
```

### Windows

```powershell
py main.py
```

## Network Requirements

GhostPeer is designed for direct communication between two peers.

Connections across different networks may require appropriate network configuration.

- Internet connectivity
- Peer network reachability
- Firewall configuration
- Port forwarding where necessary

NAT and CGNAT may prevent direct connections.

## Privacy and Limitations

GhostPeer is designed not to intentionally store conversation history or session keys on disk.

However:

- Peer IP addresses may be visible.
- Network providers may observe connection metadata.
- Operating systems may retain temporary data.
- Compromised devices can expose conversation contents.
- Peer identities must be verified through a trusted channel.
- Absolute anonymity cannot be guaranteed.

## Disclaimer

GhostPeer is an educational cybersecurity and secure software development project.

The application has not undergone an independent security audit and should not be relied upon for high-risk communications without further review.

## Project Status

![Status](https://img.shields.io/badge/Status-In_Development-orange?style=for-the-badge)

GhostPeer focuses on the following development areas:

- Secure networking
- Applied cryptography
- Peer-to-peer communication
- Privacy-conscious software design
- Session management

## Contributing

Contributions, bug reports, security improvements, and constructive feedback are welcome.

## License

This project is distributed under the [MIT License](LICENSE).

## Author

**Rush-pent**

[![GitHub](https://img.shields.io/badge/GitHub-Rush--pent-181717?style=for-the-badge&logo=github)](https://github.com/Rush-pent)

---

<div align="center">

### GHOSTPEER

**CHAT WITHOUT A TRACE**

*Privacy by design, not by guarantee.*

</div>
