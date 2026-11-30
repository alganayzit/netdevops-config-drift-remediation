import yaml
from netmiko import ConnectHandler
from colorama import Fore, init

init(autoreset=True)


def inject_drift():
    with open("inventory.yaml", "r", encoding="utf-8-sig") as f:
        devices = {d["name"]: d for d in yaml.safe_load(f)["devices"]}

    print(f"\n{Fore.YELLOW}[!] Simulating unauthorized manual changes (Config Drift)...\n")

    # Senaryo 1: R2-MUC uzerinde OSPF loopback anonsunun yanlislikla silinmesi
    r2 = devices["R2-MUC"]
    with ConnectHandler(
        device_type=r2["device_type"],
        host=r2["host"],
        port=r2["port"],
        username=r2["username"],
        password=r2["password"],
    ) as conn:
        conn.send_command('vtysh -c "configure terminal" -c "router ospf" -c "no network 10.255.255.2/32 area 0.0.0.0" -c "end"')
        print(f"{Fore.RED}[-] R2-MUC: 'network 10.255.255.2/32 area 0.0.0.0' komutu silindi.")

    # Senaryo 2: R3-BER uzerinde passive-interface ayarinin kaldirilmasi
    r3 = devices["R3-BER"]
    with ConnectHandler(
        device_type=r3["device_type"],
        host=r3["host"],
        port=r3["port"],
        username=r3["username"],
        password=r3["password"],
    ) as conn:
        conn.send_command('vtysh -c "configure terminal" -c "interface lo" -c "no ip ospf passive" -c "end"')
        print(f"{Fore.RED}[-] R3-BER: 'ip ospf passive' ayari kaldirildi.\n")

    print(f"{Fore.CYAN}[*] Sim?lasyon tamamlandi. Simdi 'python drift_remediator.py' calistirarak tespiti izleyin.\n")


if __name__ == "__main__":
    inject_drift()
