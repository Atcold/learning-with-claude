# Networking

How my machines reach each other. First topic: the tailnet, and how `tailscale status` and `tailscale ping` show whether traffic between two machines goes across the LAN, straight across the Internet, or through a relay. Second: the Kasa smart plug, a LAN device spoken to directly with `nc` and `kasa`. Section 7: a Thunderbolt cable between two Macs, with fixed addresses, names in `/etc/hosts`, and a `pf` exception so Screen Sharing goes over the cable.

- `lesson.tex`: the lesson.
- `thunderbolt.slides`: section 7 as slides for the terminal, `slides thunderbolt.slides`.
