import socket
import urllib.request
import downloader as download
import sys

class ping:
    def cloudflare_dns(timeout=1):
        try:
            # Používáme čistou IP adresu, takže se NEČEKÁ na DNS překlad
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(
                ("1.1.1.1", 53)
            )
            return True
        except socket.error:
            return False


    def google_dns(timeout=1):
        try:
            # Používáme čistou IP adresu, takže se NEČEKÁ na DNS překlad
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(
                ("8.8.8.8", 53)
            )
            return True
        except socket.error:
            return False



    def ping_github(timeout=2):
        # Pokud ani neškrtneme o internet, rovnou vrátíme False a nesekáme se na DNS
        if not ping.cloudflare_dns():
            if not ping.google_dns():
                return False

        try:
            req = urllib.request.Request("https://api.github.com", method="HEAD")
            with urllib.request.urlopen(req, timeout=timeout):
                return True
        except Exception:
            return False


    def ping_google_web(timeout=2):
        # Znovu záchranná brzda
        if not ping.cloudflare_dns():
            if not ping.google_dns():
                return False

        try:
            req = urllib.request.Request("https://google.com", method="HEAD")
            with urllib.request.urlopen(req, timeout=timeout):
                return True
        except Exception:
            return False


if __name__ == "__main__":
    # Test
    if ping.cloudflare_dns():
        print("Cloudflare DNS is reachable.")
    else:
        print("Cloudflare DNS is not reachable.")
    if ping.google_dns():
        print("Google DNS is reachable.")
    else:        
        print("Google DNS is not reachable.")
    if ping.ping_github():
        print("Spojení s GitHub API je v pořádku.")
    else:
        print("GitHub je nedostupný nebo jsi bez internetu.")

    if ping.ping_google_web():
        print("Spojení s Google Web je v pořádku.")
    else:
        print("Google Web je nedostupný nebo jsi bez internetu.")

def update(github_url: str, releases_file: str):
    if ping.ping_github():
        download.file(github_url, releases_file, True)
    else:
        # Pokud nefunguje internet, vrátíme Error 69 v JSONu i v sys.exit
        print(
            '{"Error code": 69, "message": "No internet connection. Cannot update releases.json."}'
        )
        sys.exit(69)
