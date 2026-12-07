import requests
from bs4 import BeautifulSoup
import re


def getSiteConnections(url: str) -> list[str]:
    headers = {
        "User-Agent": "Scraper/1.0 (contact: askevandsoaremark@gmail.com)"
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

    except requests.HTTPError as error:
        print(error.response)
        return [str(error.response.status_code)]

    except requests.RequestException:
        return []

    soup = BeautifulSoup(response.text, "html.parser")

    links = []

    for link in soup.find_all('a', href=re.compile("^https://")):
        links.append(link.get("href"))

    return links


if __name__ == "__main__":
    connections = getSiteConnections("https://en.wikipedia.org/wiki/Philosophy")

    for url in connections:
        print(url)

    connections = getSiteConnections("https://en.wikipedia.org/wiki/total_mega_fake_side_der_ikke_eksisterer")

    for url in connections:
        print(url)
