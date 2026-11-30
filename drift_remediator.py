import argparse
import yaml
from netmiko import ConnectHandler
from colorama import Fore, init

init(autoreset=True)


def parse_intended_commands(filepath):
    commands = []
    with open(filepath, "r", encoding="utf-8-sig") as f:
        for line in f:
            stripped = line.rstrip()
            if stripped and not stripped.startswith("!"):
                commands.append(stripped)
    return commands


def get_running_config(conn):
    output = conn.send_command("vtysh -c 'show running-config'")
    return [line.rstrip() for line in output.splitlines()]


def detect_drift(intended_lines, running_lines):
    running_set = set(running_lines)
    return [cmd for cmd in intended_lines if cmd not in running_set]


def apply_remediation(conn, intended_filepath):
    with open(intended_filepath, "r", encoding="utf-8-sig") as f:
        lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("!")]

    vtysh_cmds = ['vtysh -c "configure terminal"']
    for cmd in lines:
        vtysh_cmds.append(f'-c "{cmd}"')
    vtysh_cmds.append('-c "end" -c "write memory"')

    out = conn.send_command(" ".join(vtysh_cmds))
    return out


def main():
    parser = argparse.ArgumentParser(description="NetDevOps Config Drift Detection & Remediation Engine")
    parser.add_argument("--remediate", action="store_true", help="Tespit edilen driftleri otomatik duzelt")
    args = parser.parse_args()

    with open("inventory.yaml", "r", encoding="utf-8-sig") as f:
        inventory = yaml.safe_load(f)["devices"]

    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}  NETDEVOPS COMPLIANCE & DRIFT ENGINE")
    print(f"{Fore.CYAN}{'='*60}\n")

    for dev in inventory:
        name = dev["name"]
        print(f"{Fore.WHITE}[*] {name} ({dev['host']}:{dev['port']}) baglaniliyor...")

        conn_params = {
            "device_type": dev["device_type"],
            "host": dev["host"],
            "port": dev["port"],
            "username": dev["username"],
            "password": dev["password"],
        }

        try:
            with ConnectHandler(**conn_params) as conn:
                intended = parse_intended_commands(dev["intended_config"])
                running = get_running_config(conn)
                missing_cmds = detect_drift(intended, running)

                if not missing_cmds:
                    print(f"    {Fore.GREEN}[COMPLIANT] {name} altin standart ile %100 uyumlu.\n")
                else:
                    print(f"    {Fore.RED}[DRIFT DETECTED] {name} uzerinde {len(missing_cmds)} eksik/sapmis konfigurasyon bulundu:")
                    for m in missing_cmds:
                        print(f"      {Fore.YELLOW}-> Eksik: {m}")

                    if args.remediate:
                        print(f"    {Fore.CYAN}[REMEDIATING] {name} uzerine standart konfigurasyon basiliyor...")
                        cmd_out = apply_remediation(conn, dev["intended_config"])
                        updated_running = get_running_config(conn)
                        remaining = detect_drift(intended, updated_running)
                        if not remaining:
                            print(f"    {Fore.GREEN}[FIXED] {name} basariyla duzeltildi ve kaydedildi!\n")
                        else:
                            print(f"    {Fore.RED}[ERROR] Bazi komutlar uygulanamadi: {remaining}")
                            if cmd_out.strip():
                                print(f"    {Fore.YELLOW}[DEBUG] Cihaz yaniti: {cmd_out}\n")
                    else:
                        print(f"    {Fore.MAGENTA}[INFO] Otomatik duzeltmek icin '--remediate' parametresiyle calistirin.\n")

        except Exception as e:
            print(f"    {Fore.RED}[CONNECTION ERROR] {name}: {e}\n")


if __name__ == "__main__":
    main()
