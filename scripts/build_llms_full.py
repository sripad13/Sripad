#!/usr/bin/env python3
"""Write llms-full.txt: the text of every page in sitemap.xml, as Markdown.

Run from the repo root after changing any page:  python3 scripts/build_llms_full.py
Standard library only.
"""
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://work.falsewinger.com/"
SKIP = {"script", "style", "svg", "form", "nav", "noscript", "button", "dialog"}
VOID = {"img", "br", "input", "meta", "link", "hr", "source", "wbr"}
BLOCK = {"p", "div", "section", "article", "ul", "ol", "header", "h1", "h2", "h3", "h4", "li"}


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.stack, self.main = [], [], False

    def hidden(self):
        return any(h for _, h in self.stack)

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.main = True
        if tag in VOID:
            return
        a = dict(attrs)
        self.stack.append((tag, tag in SKIP or a.get("aria-hidden") == "true"))
        if self.main and not self.hidden():
            if tag in BLOCK:
                self.out.append("\n\n")
            if tag in ("h1", "h2", "h3", "h4"):
                self.out.append("#" * (int(tag[1]) + 1) + " ")
            elif tag == "li":
                self.out.append("- ")
            elif tag in ("span", "b", "a"):
                self.out.append(" ")

    def handle_endtag(self, tag):
        if tag == "main":
            self.main = False
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                if self.main and not self.hidden() and tag in BLOCK:
                    self.out.append("\n\n")
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.main and not self.hidden():
            self.out.append(re.sub(r"\s+", " ", data))


def markdown(page):
    t = Text()
    t.feed(re.sub(r"<footer.*?</footer>", "", page.read_text(encoding="utf-8"), flags=re.S))
    text = re.sub(r"[ \t]+", " ", "".join(t.out))
    text = re.sub(r" ([.,;:?!])", r"\1", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text())
parts = ["# Sripad Kilikar: full site text\n\n> Every page of work.falsewinger.com as plain Markdown. Short index: " + SITE + "llms.txt"]
for url in urls:
    path = url[len(SITE):]
    page = ROOT / path / "index.html" if path == "" or path.endswith("/") else ROOT / (path + ".html")
    parts.append(f"---\n\nSource: {url}\n\n{markdown(page)}")
(ROOT / "llms-full.txt").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
print(f"llms-full.txt: {len(urls)} pages")
