# Challenges and solutions

## Phase 5: L1 Network & Secure Access

- **Start-profile:** `FW01` (1024 MB RAM, 2 vCPUs) + `CL-LX01` (1536 MB RAM, 2 vCPUs) = **2.5 GB total VM RAM**.
- **Snapshots (max 2 per VM):** Keep `FW01_P05_01_clean-install` and `CL-LX01_P05_01_clean-install`; delete the old `FW01_P05_02_known-good` before creating a new one.
- **Secrets & hygiene:** Store passwords, SNMP keys, and `config.xml` backups outside the repo (`C:\NexusLab\secrets\`, `C:\NexusLab\backups\`). Keep lab traffic isolated.

---

## 1. Cannot open <https://192.168.56.2>

- Symptom: Browser cannot reach pfSense GUI at `https://192.168.56.2`. `ERR_CONNECTION_TIMED_OUT` — `ping: Request timed out.`
- Checked:
  1. Console LAN IP: `192.168.56.2/24` on `em1`
  2. Host-only net: host IP `192.168.56.1`, DHCP `disabled`
- Root cause: Adapter 2 bound to wrong host-only network
- Fix: Bound Adapter 2 to the `192.168.56.0/24` host-only network. Verified: pfSense GUI loads over HTTPS and `ping 192.168.56.2` replies.

## 2. DNS test failed

- Symptom: `dig @10.20.30.1 ubuntu.com` returned `;; connection timed out;
- Checked:
  1. DNS Resolver listening on: `All`
  2. `T1` (TCP/UDP 53) on `CLIENTS` above `F99`
  3. Netplan nameserver: `10.20.30.1`
  4. `dig @10.20.30.1 ubuntu.com +tcp`: `;; connection timed out;
- Root cause: DNS Resolver not listening on `CLIENTS`
- Fix: Set DNS Resolver to listen on `All` interfaces and applied changes.

## 3. Port 22 test failed on CL-LX01

- Symptom: `Test-NetConnection 10.20.40.10 -Port 22` failed with `TcpTestSucceeded : False`.
- Checked & ruled out:
  1. `systemctl status ssh`: `diasbled`
  2. `sudo ufw status`: `inactive`
  3. `F15` & `P_ADMIN` (`22, 443, 3389, 5985:5986`): configured above `F99`
  4. pfSense firewall log: blocked under `F99`
- Root cause: `F15` or `P_ADMIN` misconfigured below `F99`
- Fix: Moved `F15` above `F99` and applied changes. `sudo systemctl enable --now ssh` Verified: Port `22` returns `True`, port `8080` returns `False`.

## 4. Disabling F16 did not break the VPN tunnel

- Symptom: Disabling `F16` + Apply left the tunnel up (`ping 10.20.10.1` succeeds).
- Checked & ruled out:
  1. `F16` disabled & applied on `WAN`
  2. Firewall log for UDP 51820: no blocks until state reset
  3. `Diagnostics > States`: existing UDP `51820` state present

  Ruled out: Unapplied rule edit

- Root cause: pfSense is stateful; existing states keep passing traffic after disabling the creation rule.
- Fix: Reset states (`Diagnostics > States > Reset States`), confirmed block, re-enabled `F16`, and verified a new handshake. Downtime: `3 min`
- Lesson: Reset states after rule changes meant to cut access before testing.
