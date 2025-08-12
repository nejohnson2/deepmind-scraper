#!/usr/bin/env python3
"""
DeepMind Job Scraper
Scrapes job postings from DeepMind careers page and extracts titles and descriptions
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DeepMindJobScraper:
    def __init__(self, use_selenium=True):
        """Initialize the scraper"""
        self.base_url = "https://deepmind.google/about/careers/?location=new-york-city-new-york-us#open-roles"
        self.use_selenium = use_selenium
        self.jobs = []
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        if use_selenium:
            self.setup_selenium()
    
    def setup_selenium(self):
        """Setup Selenium WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            logger.info("Selenium WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Selenium: {e}")
            self.use_selenium = False
    
    def scrape_with_requests(self):
        """Scrape using requests and BeautifulSoup"""
        try:
            logger.info("Scraping with requests...")
            response = self.session.get(self.base_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for job listings in various possible formats
            job_elements = self.find_job_elements(soup)
            
            if not job_elements:
                logger.warning("No job elements found with requests method")
                return []
            
            return self.extract_job_info(job_elements, soup)
            
        except requests.RequestException as e:
            logger.error(f"Request failed: {e}")
            return []
    
    def scrape_with_selenium(self):
        """Scrape using Selenium for dynamic content"""
        try:
            logger.info("Scraping with Selenium...")
            self.driver.get(self.base_url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Try to find and click "Show more" or similar buttons
            try:
                show_more_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Show') or contains(text(), 'Load') or contains(text(), 'More')]")
                for button in show_more_buttons:
                    if button.is_displayed():
                        button.click()
                        time.sleep(2)
            except Exception as e:
                logger.info(f"No 'Show more' buttons found or clicked: {e}")
            
            # Wait for job listings to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source and parse
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            job_elements = self.find_job_elements(soup)
            
            if not job_elements:
                logger.warning("No job elements found with Selenium method")
                return []
            
            return self.extract_job_info(job_elements, soup)
            
        except Exception as e:
            logger.error(f"Selenium scraping failed: {e}")
            return []
    
    def find_job_elements(self, soup):
        """Find job listing elements using various selectors"""
        job_selectors = [
            # Common job listing selectors
            'div[data-job-id]',
            'div[class*="job"]',
            'div[class*="position"]',
            'div[class*="role"]',
            'div[class*="opening"]',
            'div[class*="career"]',
            'li[class*="job"]',
            'li[class*="position"]',
            'article[class*="job"]',
            'div[class*="listing"]',
            # Link-based selectors
            'a[href*="job"]',
            'a[href*="position"]',
            'a[href*="career"]',
            'a[href*="role"]',
            # Generic content selectors
            'div[class*="card"]',
            'div[class*="item"]'
        ]
        
        for selector in job_selectors:
            elements = soup.select(selector)
            if elements:
                logger.info(f"Found {len(elements)} elements with selector: {selector}")
                return elements
        
        # If no specific job elements found, look for links that might lead to job pages
        links = soup.find_all('a', href=True)
        job_links = [link for link in links if any(keyword in link.get('href', '').lower() 
                    for keyword in ['job', 'position', 'career', 'role', 'opening'])]
        
        if job_links:
            logger.info(f"Found {len(job_links)} potential job links")
            return job_links
        
        return []
    
    def extract_job_info(self, elements, soup):
        """Extract job information from elements"""
        jobs = []
        
        for element in elements:
            try:
                job_data = {}
                
                # Extract title
                title = self.extract_title(element)
                if not title:
                    continue
                
                job_data['title'] = title
                
                # Extract description
                description = self.extract_description(element)
                job_data['description'] = description
                
                # Extract link if available
                link = self.extract_link(element)
                job_data['link'] = link
                
                # If we have a link, try to get full job description
                if link:
                    full_description = self.get_full_job_description(link)
                    if full_description:
                        job_data['full_description'] = full_description
                    else:
                        job_data['full_description'] = "No full description available"
                
                jobs.append(job_data)
                logger.info(f"Extracted job: {title}")
                
            except Exception as e:
                logger.error(f"Error extracting job info: {e}")
                continue
        
        return jobs
    
    def extract_title(self, element):
        """Extract job title from element"""
        title_selectors = [
            'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
            '.title', '.job-title', '.position-title', '.role-title',
            '[class*="title"]', '[class*="heading"]',
            'strong', 'b'
        ]
        
        for selector in title_selectors:
            title_elem = element.select_one(selector)
            if title_elem and title_elem.get_text(strip=True):
                return title_elem.get_text(strip=True)
        
        # If element is a link, use link text
        if element.name == 'a':
            return element.get_text(strip=True)
        
        # Fallback to element text
        text = element.get_text(strip=True)
        if len(text) < 200:  # Likely a title if short
            return text
        
        return None
    
    def extract_description(self, element):
        """Extract job description from element"""
        description_selectors = [
            '.description', '.job-description', '.summary', '.details',
            'p', '.content', '[class*="description"]', '[class*="summary"]'
        ]
        
        for selector in description_selectors:
            desc_elem = element.select_one(selector)
            if desc_elem:
                return desc_elem.get_text(strip=True)
        
        # Fallback to element text if longer than title
        text = element.get_text(strip=True)
        if len(text) > 100:
            return text[:500] + "..." if len(text) > 500 else text
        
        return "No description available"
    
    def extract_link(self, element):
        """Extract job link from element"""
        if element.name == 'a' and element.get('href'):
            return urljoin(self.base_url, element.get('href'))
        
        link_elem = element.find('a', href=True)
        if link_elem:
            return urljoin(self.base_url, link_elem.get('href'))
        
        return None
    
    def get_full_job_description(self, link):
        """Get full job description from job detail page"""
        try:
            response = self.session.get(link)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for job description content
            description_selectors = [
                '.job-description', '.description', '.content',
                '[class*="description"]', '[class*="content"]',
                'main', 'article', '.job-detail'
            ]
            
            for selector in description_selectors:
                desc_elem = soup.select_one(selector)
                if desc_elem:
                    return desc_elem.get_text(strip=True)
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching job description from {link}: {e}")
            return None
    
    def scrape_jobs(self):
        """Main method to scrape jobs"""
        logger.info("Starting job scraping...")
        
        # Try Selenium first if available
        if self.use_selenium:
            jobs = self.scrape_with_selenium()
            if jobs:
                self.jobs = jobs
                return jobs
        
        # Fallback to requests
        jobs = self.scrape_with_requests()
        self.jobs = jobs
        return jobs
    
    def save_jobs(self, filename='deepmind_jobs.json'):
        """Save jobs to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.jobs, f, indent=2, ensure_ascii=False)
            logger.info(f"Jobs saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving jobs: {e}")
    
    def print_jobs(self):
        """Print jobs to console"""
        if not self.jobs:
            print("No jobs found")
            return
        
        print(f"\n=== Found {len(self.jobs)} DeepMind Job Postings ===\n")
        
        for i, job in enumerate(self.jobs, 1):
            print(f"Job {i}:")
            print(f"Title: {job['title']}")
            print(f"Description: {job['description']}")
            if job.get('link'):
                print(f"Link: {job['link']}")
            if job.get('full_description'):
                print(f"Full Description: {job['full_description'][:300]}...")
            print("-" * 80)
    
    def cleanup(self):
        """Clean up resources"""
        if self.use_selenium and hasattr(self, 'driver'):
            self.driver.quit()

def main():
    """Main function"""
    scraper = DeepMindJobScraper(use_selenium=True)
    
    try:
        # Scrape jobs
        jobs = scraper.scrape_jobs()
        
        # Print results
        scraper.print_jobs()
        
        # Save to file
        scraper.save_jobs()
        
        # Alternative: Check Google Careers for DeepMind positions
        if not jobs:
            print("\nNo jobs found on DeepMind careers page.")
            print("Note: DeepMind positions may be listed on Google Careers.")
            print("Try searching: https://careers.google.com/jobs/results/?q=deepmind")
    
    finally:
        scraper.cleanup()

if __name__ == "__main__":
    main()