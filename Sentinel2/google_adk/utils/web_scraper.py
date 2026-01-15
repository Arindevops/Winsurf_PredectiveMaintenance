"""
Web Content Extraction Utilities
"""

import asyncio
import aiohttp
import re
from typing import Dict, List, Optional, Any
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

class WebContentExtractor:
    """Extract structured content from web pages"""
    
    def __init__(self):
        self.session = None
        self.user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/91.0.4472.124 Safari/537.36"
        )
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            headers={'User-Agent': self.user_agent},
            timeout=aiohttp.ClientTimeout(total=30)
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def extract_content(self, url: str) -> Dict[str, Any]:
        """Extract structured content from a URL"""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    content = await response.text()
                    return self._parse_content(content, url)
                else:
                    return {"error": f"HTTP {response.status}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def batch_extract(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Extract content from multiple URLs"""
        tasks = [self.extract_content(url) for url in urls]
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    def _parse_content(self, html: str, url: str) -> Dict[str, Any]:
        """Parse HTML content and extract structured data"""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Extract basic metadata
        title = self._extract_title(soup)
        meta_description = self._extract_meta_description(soup)
        
        # Extract main content
        main_content = self._extract_main_content(soup)
        
        # Extract structured data
        structured_data = {
            "url": url,
            "title": title,
            "meta_description": meta_description,
            "main_content": main_content,
            "text_content": self._extract_text_content(soup),
            "headings": self._extract_headings(soup),
            "links": self._extract_links(soup, url),
            "images": self._extract_images(soup, url),
            "tables": self._extract_tables(soup),
            "word_count": len(main_content.split()) if main_content else 0,
            "extracted_at": str(asyncio.get_event_loop().time())
        }
        
        return structured_data
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text().strip()
        
        # Try h1 tag
        h1_tag = soup.find('h1')
        if h1_tag:
            return h1_tag.get_text().strip()
        
        return "No title found"
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()
        
        # Try og:description
        og_desc = soup.find('meta', attrs={'property': 'og:description'})
        if og_desc:
            return og_desc.get('content', '').strip()
        
        return ""
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from page"""
        # Try common content containers
        content_selectors = [
            'main', 'article', '.content', '.main-content',
            '.post-content', '.entry-content', '#content'
        ]
        
        for selector in content_selectors:
            content = soup.select_one(selector)
            if content:
                return self._clean_text(content.get_text())
        
        # Fallback to body
        body = soup.find('body')
        if body:
            return self._clean_text(body.get_text())
        
        return ""
    
    def _extract_text_content(self, soup: BeautifulSoup) -> str:
        """Extract all text content"""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        return self._clean_text(soup.get_text())
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract all headings"""
        headings = []
        
        for level in range(1, 7):
            for heading in soup.find_all(f'h{level}'):
                headings.append({
                    "level": level,
                    "text": self._clean_text(heading.get_text())
                })
        
        return headings
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract all links"""
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            absolute_url = urljoin(base_url, href)
            
            links.append({
                "url": absolute_url,
                "text": self._clean_text(link.get_text()),
                "title": link.get('title', '')
            })
        
        return links[:50]  # Limit to first 50 links
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract all images"""
        images = []
        
        for img in soup.find_all('img'):
            src = img.get('src', '')
            if src:
                absolute_url = urljoin(base_url, src)
                
                images.append({
                    "url": absolute_url,
                    "alt": img.get('alt', ''),
                    "title": img.get('title', '')
                })
        
        return images[:20]  # Limit to first 20 images
    
    def _extract_tables(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract all tables"""
        tables = []
        
        for table in soup.find_all('table'):
            rows = []
            
            for tr in table.find_all('tr'):
                cells = []
                
                # Handle both th and td cells
                for cell in tr.find_all(['th', 'td']):
                    cell_text = self._clean_text(cell.get_text())
                    cells.append(cell_text)
                
                if cells:  # Only add non-empty rows
                    rows.append(cells)
            
            if rows:  # Only add non-empty tables
                tables.append({
                    "rows": rows,
                    "row_count": len(rows)
                })
        
        return tables
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-]', '', text)
        
        return text.strip()
    
    def extract_equipment_info(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Extract equipment-specific information from content"""
        text = content.get('text_content', '').lower()
        
        equipment_info = {
            "specifications_found": False,
            "reliability_mentioned": False,
            "complaints_found": False,
            "reviews_found": False,
            "technical_details": {}
        }
        
        # Look for specifications
        spec_patterns = {
            'failure_rate': r'failure rate[:\s]*([0-9\.]+)',
            'mtbf': r'mtbf[:\s]*([0-9,]+)',
            'lifespan': r'lifespan[:\s]*([0-9]+)\s*(years?|days?)',
            'warranty': r'warranty[:\s]*([0-9]+)\s*(years?|months?)',
            'reliability': r'reliability[:\s]*([0-9\.]+)'
        }
        
        for spec, pattern in spec_patterns.items():
            match = re.search(pattern, text)
            if match:
                equipment_info["technical_details"][spec] = match.group(1)
                equipment_info["specifications_found"] = True
        
        # Look for sentiment indicators
        if any(word in text for word in ['reliable', 'durable', 'quality']):
            equipment_info["reliability_mentioned"] = True
        
        if any(word in text for word in ['complaint', 'issue', 'problem', 'failure']):
            equipment_info["complaints_found"] = True
        
        if any(word in text for word in ['review', 'rating', 'score', 'recommend']):
            equipment_info["reviews_found"] = True
        
        return equipment_info
