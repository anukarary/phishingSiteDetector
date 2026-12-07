
from urllib.parse import urlsplit

import ipaddress
import tldextract

extractor = tldextract.TLDExtract(
    suffix_list_urls=(),
    include_psl_private_domains=True
)


def extract_url_features(url):

    url = url.strip()

    if "://" not in url:
        url = "https://" + url

    parsed = urlsplit(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Invalid URL scheme")

    domain = parsed.hostname

    if not domain:
        raise ValueError("Invalid URL")

    extracted = extractor(domain)

    url_length = len(url)

    # Check IP address

    try:
        ipaddress.ip_address(domain)
        is_ip = 1

    except ValueError:
        is_ip = 0

    # Count letters and digits

    letters = sum(
        char.isalpha() for char in url
    )

    digits = sum(
        char.isdigit() for char in url
    )

    # Count subdomains

    subdomain_count = len([
        part for part in
        extracted.subdomain.split(".")
        if part
    ])

    if is_ip:
        subdomain_count = 0

    features = {
        "URLLength": url_length,

        "DomainLength": len(domain),

        "IsDomainIP": is_ip,

        "TLDLength": len(extracted.suffix),

        "NoOfSubDomain": subdomain_count,

        "IsHTTPS": int(
            parsed.scheme == "https"
        ),

        "NoOfLettersInURL": letters,

        "LetterRatioInURL": round(
            letters / url_length, 3
        ),

        "NoOfDegitsInURL": digits,

        "DegitRatioInURL": round(
            digits / url_length, 3
        ),

        "NoOfEqualsInURL": url.count("="),

        "NoOfQMarkInURL": url.count("?"),

        "NoOfAmpersandInURL": url.count("&")
    }

    return features


if __name__ == "__main__":

    url = input("Enter URL: ")

    features = extract_url_features(url)

    print("\nURL FEATURES\n")

    for name, value in features.items():
        print(f"{name}: {value}")

    print("\nTotal URL features:", len(features))
