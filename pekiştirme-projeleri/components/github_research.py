import asyncio
import base64
import json
import re
from collections import Counter

import httpx

from lfx.custom.custom_component.component import Component
from lfx.io import MessageTextInput, Output
from lfx.schema.message import Message


class GitHubResearch(Component):
    display_name = "GitHub Araştırması"
    description = "GitHub'da aday repo arar ve README kanıtlarını toplar."
    icon = "github"
    name = "GitHubResearch"
    inputs = [
        MessageTextInput(name="idea", display_name="Proje Fikri", required=True),
        MessageTextInput(name="queries", display_name="Arama Sorguları", required=True),
    ]
    outputs = [
        Output(name="evidence", display_name="GitHub Kanıtları", method="research"),
    ]

    async def research(self) -> Message:
        queries = []
        for line in self.queries.splitlines():
            query = re.sub(r"^\s*(?:[-*]|\d+[.)])\s*", "", line).strip()
            if 3 <= len(query) <= 120 and query not in queries:
                queries.append(query)
        queries = queries[:3]
        counts = Counter()
        candidates = {}
        errors = []
        sources = []
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "Langflow-Proje-Pusulasi"}

        async with httpx.AsyncClient(
            base_url="https://api.github.com", headers=headers, timeout=12
        ) as client:
            for query in queries:
                try:
                    result = await client.get(
                        "/search/repositories", params={"q": query, "per_page": 5}
                    )
                    result.raise_for_status()
                except (httpx.RequestError, httpx.HTTPStatusError) as error:
                    status = error.response.status_code if isinstance(error, httpx.HTTPStatusError) else "bağlantı"
                    errors.append({"sorgu": query, "hata": status})
                    continue
                for repo in result.json().get("items", []):
                    name = repo.get("full_name", "")
                    if repo.get("archived") or not re.fullmatch(r"[\w.-]+/[\w.-]+", name):
                        continue
                    counts[name] += 1
                    candidates[name] = repo

            async def read_repo(name):
                repo = candidates[name]
                source = {
                    "repo": name,
                    "url": f"https://github.com/{name}",
                    "aciklama": repo.get("description"),
                    "dil": repo.get("language"),
                    "yildiz": repo.get("stargazers_count"),
                }
                try:
                    readme = await client.get(f"/repos/{name}/readme")
                    readme.raise_for_status()
                    data = readme.json()
                    if data.get("encoding") == "base64":
                        source["readme"] = base64.b64decode(data["content"]).decode(
                            "utf-8", errors="replace"
                        )[:5500]
                        source["readme_url"] = data.get("html_url")
                except (httpx.RequestError, httpx.HTTPStatusError, ValueError, KeyError):
                    source["readme"] = None
                return source

            sources = await asyncio.gather(*(read_repo(name) for name, _ in counts.most_common(6)))

        self.status = f"{len(sources)} aday, {len(errors)} başarısız arama"
        return Message(text=json.dumps({
            "fikir": self.idea,
            "sorgular": queries,
            "adaylar": sources,
            "arama_hatalari": errors,
        }, ensure_ascii=False))
