"""
Proxy Rotator - Rotate proxies for anonymous requests.
"""
import requests
from itertools import cycle
from typing import List, Optional

class ProxyRotator:
    def __init__(self, proxies: List[str]):
        self.proxies = proxies
        self.cycle = cycle(proxies)

    def get(self):
        p = next(self.cycle)
        return {"http": p, "https": p}

    def test(self, proxy: str) -> bool:
        try:
            return requests.get("http://httpbin.org/ip", proxies={"http":proxy,"https":proxy}, timeout=5).status_code == 200
        except: return False

    def test_all(self) -> List[str]:
        working = [p for p in self.proxies if self.test(p)]
        self.proxies = working
        self.cycle = cycle(working) if working else cycle([])
        print(f"Working: {len(working)}/{len(self.proxies) if self.proxies else 0}")
        return working

    def request(self, url: str, method: str = "GET", **kwargs) -> Optional[requests.Response]:
        for _ in range(len(self.proxies) * 2):
            try: return requests.request(method, url, proxies=self.get(), timeout=10, **kwargs)
            except: continue
        return None

if __name__ == "__main__":
    r = ProxyRotator(["http://proxy1:8080", "http://proxy2:8080"])
    resp = r.request("http://httpbin.org/ip")
    if resp: print(resp.json())
