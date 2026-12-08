from gzip import compress
import re


def gzip_response(headers, body):
    encodings = ",".join(headers.get_all("Accept-Encoding", []))
    gzip_quality = re.search(
        r"(?:^|,)\s*gzip\s*(?:;\s*q\s*=\s*(0(?:\.\d{0,3})?|1(?:\.0{0,3})?))?\s*(?=,|$)",
        encodings, re.IGNORECASE,
    )
    use_gzip = len(body) >= 1024 and gzip_quality and float(gzip_quality[1] or 1) > 0
    if use_gzip:
        body = compress(body, compresslevel=1, mtime=0)
    return body, bool(use_gzip)
