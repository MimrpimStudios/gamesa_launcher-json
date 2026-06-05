import argparse
import json
import os
import shutil
import sys
import tempfile
from platformdirs import user_data_dir

import downloader as download
import internet

app_name = "GamesaLauncher"
app_author = "MimrpimStudios"

# Github url pro api releases
github_url = "https://api.github.com/repos/mimrpimstudios/gamesa/releases"
# platforma
platform = sys.platform
# Temp a Data složky
temp = os.path.join(tempfile.gettempdir(), app_author, app_name)
data_dir = user_data_dir(app_name, app_author)

# Vytvoření složek (a předejetí errorům)
os.makedirs(temp, exist_ok=True)
os.makedirs(data_dir, exist_ok=True)

releases_file = os.path.join(data_dir, "releases.json")

# Slovníky, které budeme plnit
release_verze = {}
prerelease_verze = {}

# Na začátku vypíšeme základní info jako čisté JSON řádky
print(f'{{"Platform": "{platform}"}}')
print(f'{{"Temp directory": "{temp.replace("\\", "/")}"}}')
print(f'{{"Data directory": "{data_dir.replace("\\", "/")}"}}')

# Vyčištění temp při startu
shutil.rmtree(temp, ignore_errors=True)
os.makedirs(temp, exist_ok=True)



def load_db():
    if not os.path.exists(releases_file):
        print(
            '{"Error code": 2, "message": "releases.json not found. Please run the update function to download the latest release data."}'
        )
        sys.exit(2)

    with open(releases_file, "r") as f:
        releases_list = json.load(f)

    # Vyčištění slovníků před novým naplněním
    release_verze.clear()
    prerelease_verze.clear()

    # Naplnění obou slovníků a kontrola VŠECH assets v releasu
    for release in releases_list:
        verze = release["tag_name"]

        # Každá verze začíná s prázdnými odkazy (None)
        odkazy_pro_verzi = {"windows": None, "linux": None}

        # Projdeme všechny soubory v assets
        for asset in release["assets"]:
            jmeno_souboru = asset["name"].lower()
            url_souboru = asset["browser_download_url"]

            # Pokud název obsahuje 'linux', uložíme ho do linuxu
            if "linux" in jmeno_souboru:
                odkazy_pro_verzi["linux"] = url_souboru
            else:
                # Pokud v názvu 'linux' není, považujeme to automaticky za Windows verzi
                odkazy_pro_verzi["windows"] = url_souboru

        # Roztřídění do hlavních slovníků podle stavu prerelease
        if release["prerelease"]:
            prerelease_verze[verze] = odkazy_pro_verzi
        else:
            release_verze[verze] = odkazy_pro_verzi

    print(
        f'{{"Versions": {len(release_verze) + len(prerelease_verze)}, "Stable": {len(release_verze)}, "Prerelease": {len(prerelease_verze)}}}'
    )


def search_version_link(version, prerelease=False):
    # Vybereme správnou databázi (stabilní nebo prerelease)
    databaze = prerelease_verze if prerelease else release_verze
    odkazy = databaze.get(version)

    if not odkazy:
        return None  # Verze v databázi vůbec neexistuje

    # Výběr odkazu striktně podle aktuálního operačního systému
    if platform == "win32":
        return odkazy["windows"]
    elif platform in ["linux", "linux2"]:
        return odkazy["linux"]
    else:
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Launcher hry Gamesa. Umožňuje stahovat verze a spouštět hru s parametry."
    )
    # Hlavní akce
    parser.add_argument(
        "akce", choices=["update", "find"], help="Akce, kterou má launcher provést"
    )

    # Volitelné parametry pro vyhledávání
    parser.add_argument(
        "-v",
        "--verze",
        type=str,
        help="Specifická verze hry, kterou chceš vyhledat (např. 1.0-t2.7-pre5)",
    )
    parser.add_argument(
        "-p",
        "--prerelease",
        action="store_true",
        help="Označí, že hledaná verze je prerelease",
    )

    args = parser.parse_args()

    # --- LOGIKA AKCÍ ---
    if args.akce == "update":
        internet.update(github_url=github_url, releases_file=releases_file)
        load_db()

    elif args.akce == "find":
        load_db()

        # Špatné použití příkazu (nezadaná verze) -> standardní Linux Exit Code 2
        if not args.verze:
            print(
                '{"Error code": 2, "message": "Chyba: Pro akci \'find\' musíš zadat verzi pomocí parametru -v nebo --verze."}'
            )
            sys.exit(2)

        # Kontrola, zda verze vůbec existuje v databázi (bez ohledu na OS)
        databaze = prerelease_verze if args.prerelease else release_verze
        if args.verze not in databaze:
            print(
                f'{{"Error code": 4, "message": "Verze {args.verze} (prerelease={args.prerelease}) vůbec neexistuje v databázi."}}'
            )
            sys.exit(4)

        # Vyhledání odkazu pro náš konkrétní OS
        odkaz = search_version_link(args.verze, prerelease=args.prerelease)

        if odkaz:
            print(f'{{"Download link": "{odkaz}"}}')
        else:
            # Verze existuje, ale balíček pro náš OS chybí -> Error a Exit 3
            print(
                f"""{{"Error code": 3, "message": "Verze {args.verze} existuje, ale nemá soubor ke stažení pro platformu '{platform}'."}}"""
            )
            sys.exit(3)

if __name__ == "__main__":
    main()

shutil.rmtree(temp, ignore_errors=True)
os.makedirs(temp, exist_ok=True)
