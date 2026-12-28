import unittest
from unittest.mock import patch

from scraper.scraper import scrape_careers_page


class AshbyTests(unittest.TestCase):
    @patch('scraper.scraper.requests.get')
    def test_board_preserves_case_and_skips_unlisted_and_duplicate_jobs(self, get):
        job = dict(isListed=True, title='Engineer', location='EMEA',
                   jobUrl='https://jobs.ashbyhq.com/Example.io/a',
                   descriptionPlain='Build systems')
        get.return_value.json.return_value = {'jobs': [
            job, job, dict(job, isListed=False, jobUrl='hidden'), {}]}
        jobs = scrape_careers_page('https://jobs.ashbyhq.com/Example.io/?source=x', 'Example')
        get.assert_called_once_with(
            'https://api.ashbyhq.com/posting-api/job-board/Example.io', timeout=10)
        self.assertEqual(jobs, [dict(title='Engineer', company='Example', location='EMEA',
                                    description='Build systems', url=job['jobUrl'])])

    @patch('scraper.scraper.requests.get')
    def test_regular_html_still_uses_links(self, get):
        get.return_value.text = '<a href="/jobs/1">Software Engineer</a>'
        jobs = scrape_careers_page('https://example.org/careers', 'Example')
        self.assertEqual(jobs, [dict(title='Software Engineer', company='Example',
                                    url='https://example.org/jobs/1')])
