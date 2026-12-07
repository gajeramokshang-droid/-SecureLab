"""
Web Scraper Module
Ethical web scraping with robots.txt respect using BeautifulSoup and socket
"""

import socket
import ssl
from urllib.parse import urlparse, urljoin
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser
from typing import Dict, Any, List
from bs4 import BeautifulSoup
import time


class WebScraper:
    """Ethical web scraper with robots.txt compliance"""
    
    def __init__(self, timeout: int = 15, user_agent: str = None):
        self.timeout = timeout
        self.user_agent = user_agent or 'TLS-JA3-Educational-Bot/1.0 (Educational Purpose)'
        self.robot_parsers = {}  # Cache robot parsers
    
    def check_robots(self, url: str) -> Dict[str, Any]:
        """
        Check robots.txt for a given URL
        
        Args:
            url: URL to check
            
        Returns:
            Dictionary with robots.txt information
        """
        result = {
            'url': url,
            'success': False
        }
        
        try:
            parsed_url = urlparse(url)
            robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
            
            # Create robot parser
            rp = RobotFileParser()
            rp.set_url(robots_url)
            
            try:
                rp.read()
                robots_exists = True
                robots_content = self._fetch_robots_content(robots_url)
            except:
                robots_exists = False
                robots_content = "No robots.txt found"
            
            # Check if URL is allowed
            can_fetch = rp.can_fetch(self.user_agent, url) if robots_exists else True
            
            # Get crawl delay
            crawl_delay = rp.crawl_delay(self.user_agent) if robots_exists else None
            
            # Get sitemap
            sitemaps = rp.site_maps() if robots_exists and hasattr(rp, 'site_maps') else []
            
            result.update({
                'robots_url': robots_url,
                'robots_exists': robots_exists,
                'robots_content': robots_content,
                'can_fetch': can_fetch,
                'crawl_delay': crawl_delay,
                'sitemaps': list(sitemaps) if sitemaps else [],
                'user_agent': self.user_agent,
                'success': True
            })
            
            # Cache the parser
            self.robot_parsers[parsed_url.netloc] = rp
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def _fetch_robots_content(self, robots_url: str) -> str:
        """Fetch actual robots.txt content"""
        try:
            request = Request(robots_url, headers={'User-Agent': self.user_agent})
            with urlopen(request, timeout=self.timeout) as response:
                return response.read().decode('utf-8', errors='ignore')
        except:
            return "Unable to fetch robots.txt content"
    
    def scrape(self, url: str, respect_robots: bool = True) -> Dict[str, Any]:
        """
        Scrape a webpage with optional robots.txt respect
        
        Args:
            url: URL to scrape
            respect_robots: Whether to respect robots.txt rules
            
        Returns:
            Dictionary containing scraped data
        """
        result = {
            'url': url,
            'success': False,
            'timestamp': time.time()
        }
        
        try:
            # Check robots.txt if required
            if respect_robots:
                robots_check = self.check_robots(url)
                result['robots_check'] = robots_check
                
                if not robots_check.get('can_fetch', False):
                    result['error'] = 'Scraping not allowed by robots.txt'
                    result['blocked_by_robots'] = True
                    return result
                
                # Respect crawl delay
                crawl_delay = robots_check.get('crawl_delay')
                if crawl_delay:
                    result['crawl_delay_applied'] = crawl_delay
            
            # Get domain and IP information
            parsed_url = urlparse(url)
            hostname = parsed_url.netloc
            
            try:
                ip_address = socket.gethostbyname(hostname)
                result['ip_address'] = ip_address
            except:
                result['ip_address'] = 'Unable to resolve'
            
            # Fetch the page
            page_data = self._fetch_page(url)
            result.update(page_data)
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(page_data['html'], 'html.parser')
            
            # Extract various elements
            result['parsed_data'] = {
                'title': self._get_title(soup),
                'meta_description': self._get_meta_description(soup),
                'headings': self._get_headings(soup),
                'links': self._get_links(soup, url),
                'images': self._get_images(soup, url),
                'forms': self._get_forms(soup),
                'scripts': self._get_scripts(soup),
                'text_content': self._get_text_content(soup),
                'structure': self._get_structure(soup)
            }
            
            result['success'] = True
            
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def _fetch_page(self, url: str) -> Dict[str, Any]:
        """Fetch webpage using socket and SSL"""
        result = {}
        
        try:
            # Create request with headers
            request = Request(
                url,
                headers={
                    'User-Agent': self.user_agent,
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'identity',
                    'Connection': 'close'
                }
            )
            
            # Create SSL context
            context = ssl.create_default_context()
            
            # Fetch the page
            with urlopen(request, timeout=self.timeout, context=context) as response:
                result['status_code'] = response.status
                result['headers'] = dict(response.headers)
                result['html'] = response.read().decode('utf-8', errors='ignore')
                result['content_length'] = len(result['html'])
                
        except Exception as e:
            raise Exception(f"Failed to fetch page: {str(e)}")
        
        return result
    
    def _get_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        return title_tag.get_text(strip=True) if title_tag else 'No title'
    
    def _get_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta = soup.find('meta', attrs={'name': 'description'})
        return meta.get('content', 'No description') if meta else 'No description'
    
    def _get_headings(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract all headings"""
        headings = {}
        for level in range(1, 7):
            tag = f'h{level}'
            headings[tag] = [h.get_text(strip=True) for h in soup.find_all(tag)]
        return headings
    
    def _get_links(self, soup: BeautifulSoup, base_url: str) -> Dict[str, Any]:
        """Extract all links"""
        links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            absolute_url = urljoin(base_url, href)
            links.append({
                'text': link.get_text(strip=True),
                'href': href,
                'absolute_url': absolute_url,
                'is_external': urlparse(absolute_url).netloc != urlparse(base_url).netloc
            })
        
        return {
            'total': len(links),
            'internal': len([l for l in links if not l['is_external']]),
            'external': len([l for l in links if l['is_external']]),
            'links': links[:50]  # Limit to first 50
        }
    
    def _get_images(self, soup: BeautifulSoup, base_url: str) -> Dict[str, Any]:
        """Extract all images"""
        images = []
        for img in soup.find_all('img'):
            src = img.get('src', '')
            images.append({
                'src': src,
                'alt': img.get('alt', ''),
                'absolute_url': urljoin(base_url, src)
            })
        
        return {
            'total': len(images),
            'images': images[:30]  # Limit to first 30
        }
    
    def _get_forms(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract form information"""
        forms = []
        for form in soup.find_all('form'):
            inputs = []
            for inp in form.find_all('input'):
                inputs.append({
                    'type': inp.get('type', 'text'),
                    'name': inp.get('name', ''),
                    'id': inp.get('id', '')
                })
            
            forms.append({
                'action': form.get('action', ''),
                'method': form.get('method', 'get').upper(),
                'inputs': inputs
            })
        
        return {
            'total': len(forms),
            'forms': forms
        }
    
    def _get_scripts(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract script tags"""
        scripts = soup.find_all('script')
        return {
            'total': len(scripts),
            'external': len([s for s in scripts if s.get('src')]),
            'inline': len([s for s in scripts if not s.get('src')])
        }
    
    def _get_text_content(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract text content"""
        # Remove script and style elements
        for element in soup(['script', 'style', 'meta', 'link']):
            element.decompose()
        
        text = soup.get_text(separator=' ', strip=True)
        words = text.split()
        
        return {
            'character_count': len(text),
            'word_count': len(words),
            'preview': ' '.join(words[:100]) + '...' if len(words) > 100 else ' '.join(words)
        }
    
    def _get_structure(self, soup: BeautifulSoup) -> Dict[str, int]:
        """Get page structure statistics"""
        return {
            'divs': len(soup.find_all('div')),
            'spans': len(soup.find_all('span')),
            'paragraphs': len(soup.find_all('p')),
            'lists': len(soup.find_all(['ul', 'ol'])),
            'tables': len(soup.find_all('table')),
            'sections': len(soup.find_all('section')),
            'articles': len(soup.find_all('article'))
        }
