# Running the official server

Everything here is in [`server/`](../server). None of it ships to players: `.packwizignore` leaves it out of the pack.

**State:** written and checked outside the game (the datapack parses, the backup script was run against a stand-in console). It has never run on a real server.

## Machine

| Stage | Machine | Memory for the server |
|---|---|---|
| Testing with friends, up to about 5 players | Any Linux box or managed host that runs your own jar and scripts | 8-10 GB |
| Public, up to about 15 | A dedicated server with a fast 8-core CPU, 64 GB and NVMe disks | 16 GB |
| Bigger | The same class, with player and chunk-loading limits, measured first | 16-24 GB |

These sizes are estimates for a heavy tech pack, not measurements. The game's main thread is the limit, so pick a fast core over many cores.

## First install (Ubuntu or Debian)

```bash
sudo apt install openjdk-21-jre-headless git curl python3 ufw
sudo useradd -r -m -d /opt/alekseyspack alekseyspack
sudo -u alekseyspack git clone https://github.com/aldid511/Alekseyspack-Tech /opt/alekseyspack/repo
cd /opt/alekseyspack/repo
sudo -u alekseyspack server/setup.sh
# Read the EULA it points to; if you agree:
echo eula=true | sudo -u alekseyspack tee /opt/alekseyspack/server/eula.txt
sudo ufw allow OpenSSH && sudo ufw allow 25565/tcp && sudo ufw enable
sudo cp server/systemd/* /etc/systemd/system/ && sudo systemctl daemon-reload
sudo systemctl enable --now alekseyspack alekseyspack-backup.timer
journalctl -u alekseyspack -f
```

Never open port 25575 (the remote console).

## Settings

- `server/server.env`: which pack version runs (`PACK_REF`), memory, folders, how many backups.
- `server.properties` in the server folder: written once from `server/server.properties.example`.
- The whitelist starts on. Add players with `python3 server/rcon.py /opt/alekseyspack/server "whitelist add NAME"`.

## Updating

1. Set `PACK_REF` to the new tag or commit.
2. Warn players, back up with `server/backup.sh`, then `python3 server/rcon.py /opt/alekseyspack/server stop`. The service starts it again, updated.
3. Players need the same version. For a test group, give them the bootstrap URL from [LAUNCHING.md](LAUNCHING.md) with the same ref in place of `main`.

A new cosmetics datapack is installed by the same restart. `git pull` the clone first.

## Backups

Every 3 hours, the newest 28 kept (about three and a half days). They sit on the same disk, so copy them elsewhere too (for example `rclone` to any cloud storage). To restore: stop the service, move `world` aside, unpack the archive in the server folder, start.

## Before opening to strangers

- **Two teams.** Check that two new players each get their own island through the hub gates, and that neither can reach or break the other's once claimed.
- **Claims and chunk loading.** Set FTB Chunks' claim and force-load limits per team. Loaded factories are what will slow the server.
- **Shared places.** The Nether, the End and its dragon are shared by every team.
- **Disk growth.** A prestige leaves the old island behind, and RFTools worlds are never cleaned up. Watch free space.
- **Operators.** Give as few as possible. The quest commands need operator level, so ordinary players can't run them.
- **World resets.** Bought cosmetics are tags saved with each player. Keep `world/playerdata` or re-grant from the store's payment history.
