from typing import Type
import requests
from urllib.parse import quote
import re
from pydantic import BaseModel, Field
from tools.base_tool import BaseTool


class WebSearchInput(BaseModel):
    query: str = Field(description="The search query to look up on the web")


class WebSearchTool(BaseTool):
    name: str = "web_search"
    description: str = "Search the web for current information. Use this when you need up-to-date information or facts not covered in the knowledge base."
    args_schema: Type[BaseModel] = WebSearchInput

    def execute(self, query: str) -> str:
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }

            results = []

            # 尝试用 Bing 网页搜索
            try:
                bing_url = f"https://www.bing.com/search?q={quote(query)}&count=5"
                resp = requests.get(bing_url, headers=headers, timeout=10)
                if resp.status_code == 200:
                    # 提取搜索结果（简化版）
                    snippets = re.findall(r'<p[^>]*>([^<]+)</p>', resp.text)
                    for s in snippets[:5]:
                        s = s.strip()
                        if len(s) > 20:
                            results.append(s)
            except Exception:
                pass

            if results:
                return "\n\n".join(results[:5])

            # 备用：尝试用 DuckDuckGo lite
            try:
                ddg_url = f"https://lite.duckduckgo.com/lite/?q={quote(query)}"
                resp = requests.get(ddg_url, headers=headers, timeout=10)
                if resp.status_code == 200:
                    snippets = re.findall(r'class="result-snippet"[^>]*>([^<]+)', resp.text)
                    for s in snippets[:5]:
                        results.append(s.strip())
            except Exception:
                pass

            if results:
                return "\n\n".join(results[:5])

            return f"Web search returned no results for: {query}"
        except Exception as e:
            return f"Web search failed: {str(e)}"
